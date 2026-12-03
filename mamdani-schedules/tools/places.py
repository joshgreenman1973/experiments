#!/usr/bin/env python3
"""Where each calendar entry took place, read from its details line.

place_of(title, details) returns (kind, place_text):
  cityhall  City Hall (any room)
  gracie    Gracie Mansion
  out       somewhere else with a named place or address (place_text is that text)
  video     a Teams or Zoom meeting with no physical place
  phone     a call with no physical place
  none      no place given

geocode.py turns each distinct place_text into coordinates and a borough, and
saves them in places.json, which build.py reads.
"""
import re

# Details segments that are not places: the meeting software, the mayor's own name
# (often cut off at the edge of the box) and stray fragments.
NOT_PLACE = re.compile(
    r'^(microsoft\s*t?e?a?m?s?\w*( meeting)?\w*:?|micro\w*|zoom|mayor( zohran)?( m\w*)?|mayor z\w*|m|i|'
    r'pol 87 \(2\)\(b\)|link below|gov will call you directly|fdm to dial in.*|bisgaard-church, elle|'
    r'meet @ mayor’s office and walk outside)$', re.I)

CITY_HALL_ROOMS = ['mayor’s office', 'governor’s room', 'governors room', 'blue room', 'cow', 'elle’s office',
                   'fdm’s office', 'fdm office', 'fdm’s', 'cos office', 'city hall rotunda', 'rotunda', 'city hall garden',
                   'city hall', 'new york city hall']
CITY_HALL = re.compile(r'\bcity hall\b|\bcity h$|^(mayor’s office|governor’?s room|blue room|cow|elle’s office|fdm’?s? office|'
                       r'cos office|rotunda|city hall garden)\b', re.I)
GRACIE = re.compile(r'gracie|181 east end ave', re.I)


def _not_place(s):
    low = s.lower().rstrip(':')
    if len(low) >= 2 and any(w.startswith(low) for w in ('microsoft teams meeting', 'mayor zohran mamdani')):
        return True   # cut off at the box edge
    return bool(NOT_PLACE.match(s))


def place_text(details):
    d = (details or '').replace("'", '’')
    segs = [s.strip() for s in d.split(';')]
    return '; '.join(s for s in segs if s and not _not_place(s))


def is_city_hall_fragment(t):
    """A room name cut off at the edge of the box, e.g. "Governor’s Roo"."""
    t = t.lower()
    return len(t) >= 5 and any(r.startswith(t) for r in CITY_HALL_ROOMS)


def place_of(title, details):
    p = place_text(details)
    if p:
        if GRACIE.search(p):
            return 'gracie', ''
        if CITY_HALL.search(p) or is_city_hall_fragment(p):
            return 'cityhall', ''
        return 'out', p
    t = title or ''
    d = details or ''
    if re.search(r'\[(teams|zoom)\]', t, re.I) or re.search(r'microsoft te|^micro|zoom', d, re.I):
        return 'video', ''
    if re.search(r'\[(weekly )?call\]|\bcall\b|\bcalls\b', t, re.I):
        return 'phone', ''
    return 'none', ''
