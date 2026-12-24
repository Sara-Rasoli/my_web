"""Validate decision-support functions against the original project data."""
from data_loader import load_data, filter_data
from decision_support import find_candidates, compare_listings, fuel_comparison, selection_insights, SORT_OPTIONS

data = load_data()
f = filter_data(data, {"country": ["Germany"], "fuel_type": ["Electric"]}, (5000, 50000))
assert len(f) == 570
for order in SORT_OPTIONS:
    candidates = find_candidates(f, 50000, order)
    assert len(candidates) == 570
    assert candidates.price.le(50000).all()
    ids = candidates.id.head(3).tolist()
    compared = compare_listings(candidates, ids)
    assert compared["Listing ID"].tolist() == ids
assert find_candidates(f, 0).empty
assert len(find_candidates(data, 50000)) == 69056
fuel = fuel_comparison(data).set_index("Fuel type")
assert fuel.loc["Petrol", "Listings"] == 50341
assert fuel.loc["Electric", "Listings"] == 7167
assert round(fuel.loc["Electric", "Share of known fuel (%)"], 2) == 6.29
assert fuel_comparison(f).set_index("Fuel type").loc["Electric", "Share of known fuel (%)"] == 100
assert selection_insights(f) and not selection_insights(f.iloc[:0])
print("All decision-support checks passed.")
