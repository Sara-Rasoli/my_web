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

## Decision support — additional local tests
| Task | Expected result | Actual result (record locally) | Pass/fail |
|---|---|---|---|
| Set budget to €50,000 with sidebar reset | 69,056 candidates | | |
| Germany, Electric, €5,000–€50,000; budget €50,000 | 570 candidates | | |
| Sort by lowest mileage | Known mileage ascending; unknown at end | | |
| Compare 2 or 3 vehicles | Distinct listing IDs, attributes and price gap | | |
| Change budget to €0 | No matches message | | |
| Export shortlist | All candidate rows, no extra index, unique IDs | | |
| Petrol vs electric, no filters | Petrol 50,341; Electric 7,167; known-fuel share for EV 6.29% | | |

Automated development checks: original baseline and Germany filters passed.
Streamlit AppTest rendered all seven tabs, returned 69,056 budget candidates
with the unfiltered dataset, returned 570 with the Germany EV test, successfully
showed a price difference for two selected vehicles, handled a zero budget,
and restored the baseline after reset. Human interaction, usability, visual
layout and downloaded CSV should still be verified on your computer.

For usability evaluation, ask volunteers to find two vehicles within a
specified budget and compare their prices, fuel, mileage and year. Record
task completion, time, errors and feedback. Do not invent feedback.
