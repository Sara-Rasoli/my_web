# Dashboard evaluation — complete after running locally

## Functional tests
| Test | Expected result | Actual result | Pass/fail |
|---|---|---|---|
| Unfiltered dashboard | 114,050 listings; median €39,880 | | |
| Germany + Electric + €5,000–€50,000 | 570 listings; median €36,524.50 | | |
| No matching records | Clear message, no exception | | |
| Reset filters | Full dataset restored | | |
| Switch cohort chart | Price and mileage toggle works | | |
| Country and fuel filters | All KPIs and charts recalculate | | |
| Download | CSV contains filtered listings | | |

## Usability evaluation (collect actual evidence)
Ask volunteers to find an EV within a budget, compare prices by country,
and identify a typical brand price. Record correctness, time, comments
and problems. Do not invent participant results.

## Research consistency
Use cleaned values (not raw restored invalid values) and report listing
shares, not sales or buyer preferences. Report the 2026 cohort caveat.

## Automated development checks (actual supplied CSV)
Executed using Streamlit AppTest and the data functions:
- Unfiltered: 114,050 listings; 25 brands; 8 known countries; median €39,880.
- Germany + Electric + €5,000–€50,000: 570 listings; 13 brands; median €36,524.50; median mileage 24,303 km; 100% electric.
- Both selections rendered 13 charts without Python exceptions.
- An empty price range produced a clear no-match message.
- Reset restored the full 114,050-listing selection.
These are automated execution checks, not a human usability study or visual inspection. Verify the interaction and layout on your own computer.
