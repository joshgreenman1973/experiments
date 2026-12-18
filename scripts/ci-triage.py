#!/usr/bin/env python3
"""Find GitHub Actions workflows that are broken right now, and say why.

This is the eyes of the auto-repair loop. It answers one question per
workflow: is the LATEST run failing? A workflow that failed on Tuesday and
succeeded on Wednesday is healthy and is not reported.

Getting the error right matters more than finding the failure. `gh run view
--log-failed` tails post-job cleanup, so the real message is buried. This
walks the jobs API to the exact step that failed, then reads the log around
its ##[error] marker, with runner boilerplate stripped out.

Findings are classified so the repair agent knows what it is looking at:

  transient  GitHub's own infrastructure wobbled -- Pages deploy queue, a
             cancelled runner, an action download 503. Re-run it; changing
             code would be wrong.
  guard      A deliberate fail-loud check tripped (a scraper refusing to ship
             empty or unsummarized data). The pipeline is working as designed
             and is asking for content, not a code fix.
  upstream   A data source moved, changed shape or started refusing us.
  auth       A secret expired or a token lost a scope. Josh has to fix this
             himself -- Claude is not permitted to enter credentials.
  real       The job's own code or config broke.

Writes JSON to stdout, a human-readable summary to stderr.

Usage:
  python3 scripts/ci-triage.py                      # both accounts
  python3 scripts/ci-triage.py --account vitalcity-nyc
  python3 scripts/ci-triage.py --quiet              # JSON only
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import signal
import subprocess
import threading
import sys
import time
import datetime

ACCOUNTS = ["joshgreenman1973", "vitalcity-nyc"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Progress is reported to stderr as repos finish. A scan that stalls used to be
# indistinguishable from a scan that was merely slow; the heartbeat makes the
# stalling repo nameable after the fact.
_PROGRESS = {"done": 0, "total": 0, "t0": 0.0, "lock": threading.Lock()}


def _tick(nwo):
    with _PROGRESS["lock"]:
        _PROGRESS["done"] += 1
        n, tot = _PROGRESS["done"], _PROGRESS["total"]
    if n % 10 == 0 or n == tot:
        el = time.time() - _PROGRESS["t0"]
        rate = n / el if el else 0
        eta = (tot - n) / rate if rate else 0
        print(f"ci-triage: {n}/{tot} repos  {el/60:.1f}m elapsed  "
              f"~{eta/60:.1f}m left  (last: {nwo})", file=sys.stderr, flush=True)
NOW = datetime.datetime.now(datetime.timezone.utc)

# Runner noise that crowds out the actual error. Dropped before classifying.
#
# The Node deprecation lines are here for a second reason beyond readability.
# The runner writes them from a different stream than the step output, so they
# land in the log in a racing order -- "Successfully set up CPython" can come
# before or after them from one run to the next. failure_text feeds signature(),
# and signature() hashes the text, so a pure reordering of noise changes the
# hash of an otherwise identical failure. That silently resets the escalation
# cooldown and re-pings Josh about something he was already told about. Stripping
# digits does not help; only dropping the lines does.
NOISE = re.compile(
    r"^\s*(pythonLocation|PKG_CONFIG_PATH|Python[0-9_]*_ROOT_DIR|LD_LIBRARY_PATH|"
    r"AGENT_TOOLSDIRECTORY|shell:|env:|##\[endgroup\]|\[command\]/usr/bin/git|"
    r"Temporarily overriding HOME|Adding repository directory|git version|"
    r"\(node:[0-9]+\) \[DEP[0-9]+\]|\(Use `node --trace-deprecation|"
    r"Node [0-9]+ is being deprecated|##\[warning\]Node\.js [0-9]+ is deprecated)")

# Ordered: infrastructure first, then intent, then blame.
TRANSIENT = [
    (r"Timeout reached, aborting", "Pages deploy queue timed out"),
    (r"deployment_queued", "Pages deploy queue backed up"),
    (r"Deployment failed, try again later", "Pages deploy failed, retryable"),
    (r"Failed to resolve action download info", "GitHub could not serve an action"),
    (r"Failed to download archive '[^']*codeload\.github\.com", "GitHub could not serve an action"),
    (r"Failed to download action[^\n]*429 \(Too Many Requests\)",
     "GitHub throttled the action download"),
    (r"not acquired by Runner", "GitHub never assigned a runner"),
    (r"Service Unavailable|502 Bad Gateway|503 |504 Gateway", "GitHub or an upstream returned 5xx"),
    (r"The (job|operation) was canceled", "run cancelled, probably superseded"),
    (r"__JOB_CANCELLED__", "the job was cancelled before it ran"),
    (r"canceling since a higher priority waiting request", "superseded by a newer run"),
    (r"The runner has received a shutdown signal", "runner shut down mid-job"),
    (r"unable to access 'https://github\.com", "transient git network error"),
    (r"Connection reset by peer|Temporary failure in name resolution", "network blip"),
    (r"fatal: the remote end hung up|RPC failed", "git transport failed"),
]

# Tight patterns only. A bare "401" matches line numbers and byte counts.
AUTH = [
    (r"Bad credentials|401 Unauthorized|HTTP 401|Error 401", "credentials rejected"),
    (r"Authentication failed|authentication required", "authentication failed"),
    (r"[Ii]ncorrect API key|[Ii]nvalid API key|invalid_api_key", "an API key is wrong"),
    (r"API rate limit exceeded|rate limit exceeded", "rate limited"),
    (r"Resource not accessible by integration", "workflow token lacks a permission"),
    (r"without `workflow` scope", "token lacks the workflow scope"),
    (r"Input required and not supplied", "a required secret or input is missing"),
    (r"KeyError: '[A-Z][A-Z0-9_]*(KEY|TOKEN|SECRET|PASSWORD)'", "a required secret is missing"),
    (r"403 Forbidden|HTTP 403", "access forbidden"),
    (r"out of .{0,20}credits|insufficient[_ ]quota|billing|payment required",
     "a paid API ran out of credit -- needs Josh"),
]

# Fail-loud guards: the job deliberately refused to ship bad or thin data.
GUARD = [
    (r"^FAIL:", "a fail-loud data guard tripped"),
    (r"(refus|abort)\w*[^\n]{0,40}(empty|zero rows|no rows|no records)", "refused to ship empty data"),
    (r"sys\.exit\(1\)[^\n]*guard", "a guard exited non-zero"),
    (r"not yet summarized|awaiting summary|missing summar", "content is waiting to be written"),
    # A change-cap abort: the job worked out what it would do, decided it was
    # too much to do unsupervised and changed nothing. Same family as the
    # empty-data refusal above, and it was landing in "real" -- which reads
    # like a bug to fix rather than a decision waiting on a human.
    (r"ABORTED\b[^\n]{0,60}nothing was changed", "a change-cap guard held; nothing moved"),
    (r"proposes [\d,]+ changes \(cap [\d,]+\)", "a change-cap guard held; nothing moved"),
]

UPSTREAM = [
    (r"JSONDecodeError|Expecting value: line 1", "a data source returned non-JSON"),
    (r"requests\.exceptions\.\w*(Timeout|Connection)", "a data source timed out or refused"),
    (r"HTTPError|urllib\.error|requests\.exceptions\.", "an HTTP call to a data source failed"),
    (r"404 Client Error|HTTP 404|404 Not Found", "a data source URL 404'd"),
    (r"KeyError: '[a-z][a-z0-9_]*'", "a data source changed its field names"),
    (r"No such file or directory[^\n]*\.(csv|json|geojson|xlsx|zip)",
     "an expected data file was missing"),
    (r"EmptyDataError|No columns to parse", "a data source returned an empty file"),
]


LEGACY_PAGES_PATH = "dynamic/pages/pages-build-deployment"


_tokens = {}
_tokens_lock = threading.Lock()


def owner_env(args):
    """Environment that runs a gh command as the account owning its repo.

    gh answers as whichever account is active, and the active account changes
    under us. Each account sees only its own private repos, so a scan as
    vitalcity-nyc silently dropped 18 private joshgreenman1973 repos (Dec 18
    2026), and scans the other way round never saw 12 of Vital City's. The
    token applies to one command; the active account never changes."""
    if not args or args[0] != "gh":
        return None
    owner = next((a for a in ACCOUNTS for x in args
                  if x == a or x.startswith((a + "/", f"repos/{a}/"))), None)
    if not owner:
        return None
    with _tokens_lock:
        if owner not in _tokens:
            p = subprocess.run(["gh", "auth", "token", "--user", owner],
                               capture_output=True, text=True, timeout=30)
            if p.returncode or not p.stdout.strip():
                sys.exit(f"ci-triage: gh is not signed in as {owner} "
                         "-- refusing to report a partial scan as complete")
            _tokens[owner] = p.stdout.strip()
    return dict(os.environ, GH_TOKEN=_tokens[owner])


class LookupFailed(Exception):
    """GitHub never answered, so this repo's health is unknown, not clean."""


def must_gh_json(args):
    """gh_json for calls where no answer must not read as 'nothing broken'."""
    for attempt in range(3):
        data = gh_json(args, timeout=30)
        if data is not None:
            return data
        time.sleep(3 * (attempt + 1))
    raise LookupFailed(" ".join(args))


def sh(args, timeout=120):
    # subprocess.run(timeout=) kills only the direct child, then waits for the
    # pipes to close; if gh left a grandchild holding stdout, that wait never
    # ends (a `gh repo list` hung a whole scan for 39 min on Oct 9 2026). Run
    # each command in its own session and kill the whole group on timeout.
    try:
        p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, start_new_session=True,
                             env=owner_env(args))
    except Exception:
        return ""
    try:
        out, _ = p.communicate(timeout=timeout)
        return out if p.returncode == 0 else ""
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except Exception:
            pass
        try:
            p.communicate(timeout=5)
        except Exception:
            pass
        return ""
    except Exception:
        return ""


def gh_json(args, timeout=120):
    out = sh(["gh"] + args, timeout=timeout)
    try:
        return json.loads(out) if out.strip() else None
    except json.JSONDecodeError:
        return None


def origin_url(path):
    """Read origin's URL straight out of .git/config. Spawning one `git remote
    get-url` per clone cost ~350s on a cold FS cache across ~180 repos; a file
    read costs nothing. Falls back to git for the shapes a plain read misses
    (a .git gitdir pointer, an include.path indirection, a conditional url)."""
    cfg = os.path.join(path, ".git", "config")
    try:
        with open(cfg, "r", errors="replace") as fh:
            text = fh.read()
    except OSError:
        text = ""
    if text and "include" not in text:
        section = None
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("[") and line.endswith("]"):
                section = line[1:-1].strip()
                continue
            if section == 'remote "origin"':
                k, _, v = line.partition("=")
                if k.strip() == "url" and v.strip():
                    return v.strip()
    return sh(["git", "-C", path, "remote", "get-url", "origin"], timeout=15).strip()


def local_clones():
    """Map 'owner/repo' -> local directory. Folder names do not reliably match
    repo names here, so trust the git remote, never the directory name."""
    m = {}
    # ROOT is itself a clone (joshgreenman1973/experiments), and a finding there
    # was reaching the queue with local_path null because the walk below only
    # looks inside it.
    if os.path.isdir(os.path.join(ROOT, ".git")):
        url = origin_url(ROOT)
        if url:
            m[re.sub(r"\.git$", "", re.sub(r".*github\.com[:/]", "", url))] = ROOT
    for entry in os.scandir(ROOT):
        if not entry.is_dir() or entry.name.startswith("."):
            continue
        candidates = [entry.path]
        try:
            candidates += [d.path for d in os.scandir(entry.path)
                           if d.is_dir() and not d.name.startswith(".")]
        except OSError:
            pass
        for path in candidates:
            if not os.path.isdir(os.path.join(path, ".git")):
                continue
            url = origin_url(path)
            if url:
                nwo = re.sub(r"\.git$", "", re.sub(r".*github\.com[:/]", "", url))
                m.setdefault(nwo, path)
    return m


def repos_for(account):
    # GitHub's API stalls at random on this listing (Oct 9 2026: the same call
    # took 0.9s, then hung past two minutes). Retry with a short timeout, and
    # never return an empty account silently -- a scan that quietly drops
    # ~150 repos looks exactly like a clean bill of health.
    for attempt in range(4):
        data = gh_json(["repo", "list", account, "--limit", "300",
                        "--json", "nameWithOwner"], timeout=60)
        if data:
            return [r["nameWithOwner"] for r in data]
        time.sleep(5 * (attempt + 1))
    sys.exit(f"ci-triage: could not list repos for {account} after 4 tries "
             "-- refusing to report a partial scan as complete")


def latest_run_per_workflow(nwo):
    """Only the newest run of each workflow matters -- an old failure that was
    later fixed is not a live problem."""
    data = must_gh_json(["api", f"repos/{nwo}/actions/runs?per_page=60"])
    page = data.get("workflow_runs", [])
    seen, out = set(), []
    for run in page:
        wf = run.get("workflow_id")
        if wf in seen:
            continue
        seen.add(wf)
        out.append(run)
    # A full page means the window may have cut off. In a busy repo a
    # frequent job (Collect Bus Data, Pages deploys) fills all 60 slots and a
    # daily job's failure falls out of view: Bus Tracker Route Ridership was
    # failing on Oct 18 2026 while the scan reported zero broken workflows.
    # Ask each active workflow not yet seen for its own latest run.
    if len(page) >= 60:
        wfs = must_gh_json(["api", f"repos/{nwo}/actions/workflows?per_page=100"])
        for w in wfs.get("workflows", []):
            if w.get("id") in seen or w.get("state") != "active":
                continue
            r = must_gh_json(["api", f"repos/{nwo}/actions/workflows/{w['id']}/runs?per_page=1"])
            runs = r.get("workflow_runs", [])
            if runs:
                seen.add(w["id"])
                out.append(runs[0])
    return out


def disabled_workflow_ids(nwo):
    """Workflow ids that are switched off, so their last failure is not live.

    A disabled workflow keeps its final failing run forever. Without this, an
    intentionally-parked job (block-pulse, waiting on API credit) resurfaces in
    every scan and burns a repair slot on something that cannot run.
    """
    # A timed-out lookup returns None, which would read as "nothing disabled"
    # and let a parked workflow back into the queue. Try again before trusting it.
    for _ in range(3):
        data = gh_json(["api", f"repos/{nwo}/actions/workflows?per_page=100"], timeout=90)
        if data:
            break
        time.sleep(5)
    return {w["id"] for w in (data or {}).get("workflows", [])
            if w.get("state") != "active"}


def legacy_pages_retired(nwo):
    """True when the repo builds Pages from a workflow, retiring the legacy builder.

    Switching Pages to build_type 'workflow' parks the branch-source builder
    (dynamic/pages/pages-build-deployment) for good: GitHub never runs it
    again, so its last run keeps whatever conclusion it had at the cutover --
    usually a failure, because the cutover is what interrupted it. That frozen
    status is history, not a live alarm, and it cannot even be re-run (GitHub
    refuses retries after a month), so every scan reports it and every repair
    run spends its rerun on a call that can only fail. Deploy health in this
    configuration lives in the repo's own Actions workflow, which this scan
    already covers.

    Turning Pages off altogether parks it the same way (nyc-building-age, Oct
    28 2026: the site moved to Vercel and the last legacy deploy 404'd). That
    is read from the repo's explicit has_pages=false, not from the pages
    endpoint's 404, so an API hiccup can never hide a live failure.
    """
    repo = gh_json(["api", f"repos/{nwo}"], timeout=60)
    if repo and repo.get("has_pages") is False:
        return True
    data = gh_json(["api", f"repos/{nwo}/pages"], timeout=60)
    return (data or {}).get("build_type") == "workflow"


def failed_step(nwo, run_id):
    """The job and step that actually failed, via the jobs API.

    A run can be marked failure while its only job says 'cancelled' with no
    steps -- that is a concurrency guard or a superseded run, and there is no
    log to read. Signal it so classify() calls it transient instead of
    inventing a code bug."""
    data = gh_json(["api", f"repos/{nwo}/actions/runs/{run_id}/jobs"], timeout=90)
    jobs = (data or {}).get("jobs", [])
    for job in jobs:
        if job.get("conclusion") not in ("failure", "timed_out"):
            continue
        step = next((s for s in job.get("steps", [])
                     if s.get("conclusion") in ("failure", "timed_out")), None)
        return job.get("id"), job.get("name"), (step or {}).get("name")
    if jobs and all(j.get("conclusion") == "cancelled" for j in jobs):
        return "cancelled", jobs[0].get("name"), None
    return None, None, None


def failure_text(nwo, job_id, before=40, after=4):
    """The log around the last ##[error], boilerplate stripped. This is the
    text a human would actually read to understand the failure."""
    raw = sh(["gh", "api", f"repos/{nwo}/actions/jobs/{job_id}/logs"], timeout=120)
    if not raw:
        return ""
    lines = [re.sub(r"^[0-9]{4}-[0-9-]*T[0-9:.]+Z\s?", "", ln) for ln in raw.splitlines()]
    lines = [ln for ln in lines if ln.strip() and not NOISE.match(ln)]
    idx = max((i for i, ln in enumerate(lines) if "##[error]" in ln), default=len(lines) - 1)
    return "\n".join(lines[max(0, idx - before): idx + after])[-3000:]


def annotation_text(nwo, run_id):
    """Failure annotations for every job in a run.

    A run whose jobs all show 'cancelled' or 'success' has no failing step and
    no downloadable log -- GitHub's own dynamic Pages workflow fails this way
    when it cannot get a runner. The only statement of the cause lives in the
    check-run annotations. Without this, such a run classifies as 'real' on no
    evidence at all and burns repair attempts hunting a bug that is not there.
    """
    data = gh_json(["api", f"repos/{nwo}/actions/runs/{run_id}/jobs"], timeout=90)
    out = []
    for job in (data or {}).get("jobs", []):
        notes = gh_json(["api", f"repos/{nwo}/check-runs/{job['id']}/annotations"],
                        timeout=60) or []
        out += [n.get("message", "") for n in notes
                if n.get("annotation_level") in ("failure", "warning")]
    return "\n".join(out)[-3000:]


# A sanity-check refusal is a decision, not a hiccup, even when the same log
# also shows a network error the job retried and survived. Checked ahead of
# TRANSIENT so a recovered "Connection reset" earlier in the log cannot turn a
# validation failure into a re-run (sidewalk-sheds burned three re-runs on a
# 70%-zombie sanity check this way, Nov 16 2026). Keep these phrases specific:
# a guard that tripped *because* a fetch failed ("FAILED: 1 fetch(es)
# errored") should still read as transient and is deliberately not listed.
STRONG_GUARD = [
    (r"VALIDATION FAILED|Refusing to publish|failed sanity checks",
     "a data sanity check refused to publish"),
]


def classify(text):
    for rules, kind in ((STRONG_GUARD, "guard"), (TRANSIENT, "transient"), (AUTH, "auth"),
                        (GUARD, "guard"), (UPSTREAM, "upstream")):
        for rx, why in rules:
            if re.search(rx, text, re.I | re.M):
                return kind, why
    m = re.search(r"^([A-Za-z_.]*(?:Error|Exception))\b:?(.*)$", text, re.M)
    if m:
        return "real", f"{m.group(1)}{m.group(2)[:70].rstrip()}".strip()
    return "real", "the job exited non-zero"


def inspect(nwo):
    findings = []
    runs = [r for r in latest_run_per_workflow(nwo)
            if r.get("conclusion") in ("failure", "startup_failure", "timed_out")]
    if not runs:
        return findings
    # Only worth an extra API call once we know this repo has something failing.
    off = disabled_workflow_ids(nwo)
    retired_pages = any(r.get("path") == LEGACY_PAGES_PATH for r in runs) \
        and legacy_pages_retired(nwo)
    for run in runs:
        if run.get("workflow_id") in off:
            continue
        if run.get("path") == LEGACY_PAGES_PATH and retired_pages:
            continue
        job_id, job_name, step_name = failed_step(nwo, run["id"])
        if job_id == "cancelled":
            text, job_id = "__JOB_CANCELLED__", None
        else:
            text = failure_text(nwo, job_id) if job_id else ""
        if not text:
            text = sh(["gh", "run", "view", str(run["id"]), "-R", nwo,
                       "--log-failed"], timeout=120)[-3000:]
        if not text:
            text = annotation_text(nwo, run["id"])
        kind, why = classify(text)
        age_h = round((NOW - datetime.datetime.fromisoformat(
            run["created_at"].replace("Z", "+00:00"))).total_seconds() / 3600, 1)
        findings.append({
            "repo": nwo,
            "account": nwo.split("/")[0],
            "workflow": run.get("name"),
            "workflow_path": run.get("path"),
            "run_id": run["id"],
            "run_url": run.get("html_url"),
            "job_name": job_name,
            "failed_step": step_name,
            "head_sha": (run.get("head_sha") or "")[:8],
            "branch": run.get("head_branch"),
            "event": run.get("event"),
            "age_hours": age_h,
            "kind": kind,
            "why": why,
            "error": text,
        })
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--account", action="append", help="limit to one account (repeatable)")
    ap.add_argument("--quiet", action="store_true", help="JSON only, nothing on stderr")
    args = ap.parse_args()

    accounts = args.account or ACCOUNTS
    repos = []
    for a in accounts:
        repos += repos_for(a)
    if not repos:
        print("ci-triage: could not list any repositories -- is gh authenticated?",
              file=sys.stderr)
        sys.exit(2)

    clones = local_clones()
    findings, unread = [], []
    _PROGRESS["total"] = len(repos)
    _PROGRESS["t0"] = time.time()

    def inspect_ticked(nwo):
        try:
            return inspect(nwo)
        except LookupFailed as e:
            unread.append({"repo": nwo, "lookup": str(e)})
            return []
        finally:
            _tick(nwo)

    with cf.ThreadPoolExecutor(12) as ex:
        for res in ex.map(inspect_ticked, repos):
            findings += res
    for f in findings:
        f["local_path"] = clones.get(f["repo"])

    rank = {"real": 0, "guard": 1, "upstream": 2, "auth": 3, "transient": 4}
    findings.sort(key=lambda f: (rank.get(f["kind"], 9), -f["age_hours"]))

    print(json.dumps({
        "generated_at": NOW.isoformat(),
        "repos_scanned": len(repos),
        "accounts": accounts,
        "unread": unread,
        "findings": findings,
    }, indent=2))

    for u in unread:
        print(f"ci-triage: UNREAD {u['repo']} -- health unknown, GitHub gave no "
              f"answer to: {u['lookup']}", file=sys.stderr)

    if not args.quiet:
        counts = {}
        for f in findings:
            counts[f["kind"]] = counts.get(f["kind"], 0) + 1
        print(f"\nscanned {len(repos)} repos across {', '.join(accounts)}", file=sys.stderr)
        print(f"broken workflows: {len(findings)}  " +
              "  ".join(f"{k}={v}" for k, v in sorted(counts.items())), file=sys.stderr)
        for f in findings:
            print(f"  [{f['kind']:<9}] {f['repo']} / {f['workflow']}"
                  f"  ({f['age_hours']}h) -- {f['why']}", file=sys.stderr)


if __name__ == "__main__":
    main()
