"""Descriptive decision support for the already-filtered AutoInsight listings."""
import pandas as pd

DISPLAY_COLUMNS = {
    "id": "Listing ID", "make": "Brand", "model": "Model",
    "price": "Asking price (€)", "fuel_type": "Fuel type",
    "mileage": "Mileage (km)", "reg_year": "Registration/production year",
    "country": "Country", "transmission": "Transmission",
    "condition": "Condition",
}

SORT_OPTIONS = {
    "Lowest asking price": (["price", "id"], [True, True]),
    "Lowest mileage": (["mileage", "price", "id"], [True, True, True]),
    "Newest recorded year": (["reg_year", "price", "id"], [False, True, True]),
}

def find_candidates(frame, budget, order="Lowest asking price"):
    """Inclusive asking-price cap; retain missing mileage/year at the end."""
    cols, ascending = SORT_OPTIONS[order]
    return frame.loc[frame.price.le(budget)].sort_values(
        cols, ascending=ascending, na_position="last"
    )

def display_listings(frame):
    return frame[list(DISPLAY_COLUMNS)].rename(columns=DISPLAY_COLUMNS)

def compare_listings(frame, ids):
    """Unique listing IDs avoid merging vehicles that share a model name."""
    if len(ids) != len(set(ids)):
        raise ValueError("Choose different listing IDs.")
    return display_listings(frame.set_index("id", drop=False).loc[list(ids)])

def fuel_comparison(frame):
    known = frame.loc[frame.fuel.notna()]
    total = len(known)
    rows = []
    for fuel in ("Petrol", "Electric"):
        group = known.loc[known.fuel_type.eq(fuel)]
        rows.append({
            "Fuel type": fuel,
            "Listings": len(group),
            "Share of known fuel (%)": 100 * len(group) / total if total else float("nan"),
            "Median asking price (€)": group.price.median() if len(group) else float("nan"),
            "Median mileage (km)": group.mileage.median() if len(group) else float("nan"),
        })
    return pd.DataFrame(rows)

def selection_insights(frame):
    if frame.empty:
        return []
    makes = frame.make.dropna().value_counts()
    messages = [
        f"The median asking price is €{frame.price.median():,.2f} across {len(frame):,} matching listings."
    ]
    if not makes.empty:
        leaders = ", ".join(map(str, makes[makes.eq(makes.iloc[0])].index))
        messages.append(f"Leading listed brand(s): {leaders} — {makes.iloc[0]:,} listings each ({makes.iloc[0]/len(frame):.1%} of the selection).")
    known = frame.loc[frame.fuel.notna()]
    if len(known):
        counts = known.fuel_type.value_counts()
        leaders = ", ".join(map(str, counts[counts.eq(counts.iloc[0])].index))
        messages.append(f"Most listed fuel group(s): {leaders} — {counts.iloc[0]:,} each ({counts.iloc[0]/len(known):.1%} of {len(known):,} known-fuel listings).")
    else:
        messages.append("Fuel information is unavailable for this selection.")
    return messages
