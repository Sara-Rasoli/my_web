"""Run from the project root with python dashboard/test_data.py."""
from data_loader import load_data, filter_data, calculate_kpis
d=load_data()
k=calculate_kpis(d)
assert k["listings"]==114050
assert k["brands"]==25 and k["countries"]==8
assert k["median_price"]==39880
assert round(k["average_price"],2)==57179.33
f=filter_data(d,{"country":["Germany"],"fuel_type":["Electric"]},(5000,50000))
assert len(f)==570
assert f["make"].nunique()==13
assert f.price.median()==36524.5
assert f.mileage.median()==24303
assert calculate_kpis(f)["ev_share"]==100
assert filter_data(d,{"country":["Not present"]}).empty
print("All baseline and filter checks passed.")
