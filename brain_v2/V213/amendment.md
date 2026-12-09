# V2-13 amendment A1, recorded 9 Dec 2026, before any study data

## Calibration (`output/calib.json`; V2-12's rule and calibration lives)
Record-signal means per step: table 0.000479, filter 0.000217 (V2-12's lagging signal: 0.01726 and 0.00647). Constants
**k_T 34.80, k_F 76.91** (k_ET, k_EF as V2-12: 3.8155, 0.8220). Named now (Gemini's V2-12 warning): because the record
signal fires rarely, matching its mean to STALE's makes each payment large (e.g. a first learned record of 0.28 pays
about 10 reward units once), a one-time jackpot per colour per life. The plan's rule is followed unchanged.

## Reused code and reference arms
V2-12's code is unchanged since its runs: md5 v212.py e653f320d5fae44ecb02608629392b3b (identical on the laptop, Oracle
and Google on 8 Dec), run_main.sh b9cdcbed65fcd40977e4cdc67f58d944. STALE, ERROR and FROZEN are read from
`../V212/output` (Google). The new arms run on Google with v213.py, which imports v212.py and replaces only
`Curio.event`. File names inside V213/output keep V2-12's arm names (LP = LP-R, BOTH = BOTH-R, SHAM-LP = SHAM-R).

## Checks: `checks_v213.log`, All PASS (5/5) on the laptop.
