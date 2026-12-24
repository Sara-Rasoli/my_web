"""Load only necessary columns; preserve the validated listing values."""
from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "cleaned"
DATA_PATH = DATA_DIR / "cleaned_car_sales.csv.gz"
if not DATA_PATH.exists():
    DATA_PATH = DATA_DIR / "cleaned_car_sales.csv"
COUNTRIES = {"DE":"Germany","IT":"Italy","NL":"Netherlands","BE":"Belgium","ES":"Spain","AT":"Austria","FR":"France","LU":"Luxembourg"}
COLUMNS = ["id","price","price_currency","make","model","mileage_km_raw","registration_year",
           "production_year","vehicle_type","body_type","fuel_category","powertrain_group",
           "transmission","country_code","seller_type","is_new","is_used","is_preregistered"]
def load_data(path=DATA_PATH):
    d = pd.read_csv(path, usecols=COLUMNS, low_memory=False)
    if not d.id.is_unique or not d.price.ge(500).all() or not d.price_currency.eq("EUR").all():
        raise ValueError("Expected unique IDs and validated EUR asking prices of at least €500.")
    d["mileage"] = d.mileage_km_raw
    d["reg_year"] = d.registration_year.fillna(d.production_year)
    d["age"] = (2025 - d.reg_year).clip(lower=0)
    d["fuel"] = d.fuel_category.replace("Unknown", np.nan)
    d["country_code"] = d.country_code.replace("Unknown", np.nan)
    d["country"] = d.country_code.map(COUNTRIES).fillna("Unknown")
    d["model"] = d.model.replace("Unknown", np.nan)
    d["fuel_type"] = d.powertrain_group.replace({"Gasoline":"Petrol","Hybrid (electric + combustion)":"Hybrid"}).fillna("Unknown")
    d["condition"] = np.select([d.is_preregistered,d.is_new,d.is_used],["Pre-registered","New","Used"],default="Unknown")
    return d

def filter_data(d, selections=None, price_range=None, mileage_limit=None):
    filtered = d
    for col, vals in (selections or {}).items():
        if vals:
            filtered = filtered[filtered[col].fillna("Unknown").isin(vals)]
    if price_range is not None:
        filtered = filtered[filtered.price.between(*price_range)]
    if mileage_limit is not None:
        filtered = filtered[filtered.mileage.le(mileage_limit)]
    return filtered

def calculate_kpis(d):
    known = d.fuel.notna().sum()
    return dict(listings=len(d), brands=d.make.nunique(), countries=d.country_code.nunique(),
                average_price=d.price.mean(), median_price=d.price.median(),
                median_mileage=d.mileage.median(),
                ev_share=d.fuel_type.eq("Electric").sum()/known*100 if known else np.nan)
