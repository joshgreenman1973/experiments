# Methodology: Fifty places to look for life

Data as of Dec. 24, 2026.

## Definition of the ranking

This is a survey of published research plus a scoring system built for it. A score says how strong a planet's case is on the evidence available. It is not the probability that anything lives there.

## Sources

- NASA Exoplanet Archive, Planetary Systems Composite Parameters table (`pscomppars`), pulled Dec. 24, 2026: 6,488 confirmed planets. https://exoplanetarchive.ipac.caltech.edu/
- Bohl et al., "Probing the Limits of Habitability: A Catalog of Rocky Exoplanets in the Habitable Zone" (Cornell University), Table 1. https://arxiv.org/abs/2501.14054
- Habitable Worlds Catalog, University of Puerto Rico at Arecibo. https://phl.upr.edu/hwc
- Papers on individual planets, linked in each profile and listed on the Method page.
- Constellations: official boundaries (Roman 1987).

## Selection

1. Size. Width at most 2 Earths if the planet crosses its star and its width is measured. Otherwise, mass (or minimum mass) at most 5 Earths. 1,827 planets pass.
2. Light. Stellar flux between Kopparapu et al.'s "early Mars" limit divided by 1.15 and "recent Venus" limit times 1.15, for the star's temperature (held at 2,600 K for cooler stars). https://arxiv.org/abs/1404.5292. The published flux is used if there is one. Otherwise flux is calculated as luminosity divided by orbital distance squared. 57 planets pass.

## Scoring

Total = 25 x starlight + 25 x rock + 20 x air + 15 x measurement + 15 x reach, each part from 0 to 1, times any cut for doubt.

- Starlight: 1 between the "maximum greenhouse" and "runaway greenhouse" limits; falling in a straight line to 0.4 at the "early Mars" or "recent Venus" limit; falling to 0 at the 15% margin.
- Rock, width and mass both measured: compare width with M^(1/3.7) in Earth units (Zeng et al., https://arxiv.org/abs/1512.08827). 1 if at most 5% wider, 0 if 20% wider or more, straight line between.
- Rock, width only: probability that the width is under 1.6 Earths (Rogers, https://arxiv.org/abs/1407.4457), using the published uncertainty or 5%, whichever is larger.
- Rock, minimum mass only: the square root of 1 - (M/5)^2, which is the probability that the true mass is under 5 Earths for a random orbital tilt.
- Rock, true mass known but width unknown: probability that the mass is under 5 Earths, using the published uncertainty or 10%, whichever is larger.
- Air: dose X = S x L^-0.6 / (M/R)^2, with every quantity relative to Earth or the Sun (after Zahnle and Catling, https://arxiv.org/abs/1702.03386). Score = 1 - log(X) / log(X of TRAPPIST-1 c), limited to the range 0 to 1. TRAPPIST-1 c is 140.2. Reference values: Earth 1, Venus 2.6, Mars 10.6, LTT 1445 A b 23.2, GJ 3929 b 101, TRAPPIST-1 b 246.6. Unmeasured masses and widths are estimated from each other with the rocky relation above.
- Measurement: 1 if width and mass are both measured, otherwise 0.6.
- Reach: 1 - log(d / 4.24) / log(1000 / 4.24), with d in light-years, limited to the range 0 to 1.
- Doubt: x 0.75 for planets flagged as controversial in NASA's table or not found by a later search that included new data (GJ 667 C e, GJ 667 C f, GJ 682 b, Kepler-186 f, Kepler-452 b, Tau Ceti f). x 0.9 for GJ 251 c, which its discoverers call a candidate.

The weights and the two cuts are judgments. The page lets readers change the weights. The "stricter air test" preset sets the air score's zero at LTT 1445 A b (23.2) instead of TRAPPIST-1 c.

## Calculated descriptions

- Apparent width of a sun, relative to ours from Earth: sqrt(S) x (5772 / T)^2.
- Color of a sun: a black body at the star's temperature, converted to screen color.
- Neighboring planets: width divided by the gap between the two orbits, assuming circular orbits.
- Permanent day side ("probably"): orbit inside 0.46 astronomical units x (stellar mass)^(1/3), from Kasting et al. 1993 as described in Barnes 2017, https://arxiv.org/abs/1708.02981.

## Corrections to source data

NASA's table lists distances for three stars that don't match the parallaxes in the same table. The parallax distances are used: Gliese 725 B (3.5231 parsecs), GJ 273 (3.80) and Kepler-1512 (315.28).

For five planets the published flux differs by more than 25% from the flux implied by the star's listed brightness (published / implied, Earth = 1): Kepler-1229 b 0.52 / 0.32, Kepler-1649 c 0.75 / 1.23, Kepler-296 f 0.62 / 0.48, Kepler-296 e 1.41 / 1.09, Kepler-1512 b 1.60 / 1.08. The published figure is used.

## Limits

- The habitable zone assumes surface water under Earth-like air. Life under ice or in deep atmospheres is outside the test.
- No planet here has a measured ocean, magnetic field or surface, so none of those is scored.
- Pass et al. 2025 (https://arxiv.org/abs/2504.01182) found that planets of mid-to-late red dwarfs received two to three times more radiation than standard formulas assume. The air score doesn't include that.
- Planets around small stars are easier to find, which is part of why 42 of the 50 orbit red dwarfs.

## Files

- `ranking.csv`: scores for all 57 planets.
- `build/pool.py`, `build/score.py`: selection and scoring.
- `build/derive.py`: calculated descriptions.
- `build/profiles.txt`: the text of the 50 profiles, with sources.
- `build/build.py`, `build/page.html`, `build/method.html`, `build/app.js`: the page.
