"""AutoInsight — interactive dashboard integration starter."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from data_loader import DATA_PATH, load_data, filter_data, calculate_kpis
from decision_support import SORT_OPTIONS, find_candidates, display_listings, compare_listings, fuel_comparison, selection_insights
from visualizations import summarize, price_bands, brands, gaps, models, cohorts, fuels, countries, config, style_chart, FUEL_COLORS, TEAL, BLUE, INK

st.set_page_config(page_title="AutoInsight", page_icon="🚘", layout="wide")
st.markdown("""
<style>
    .block-container {padding-top: 2.4rem; padding-bottom: 3rem; max-width: 1600px;}
    .dashboard-heading {background: #183247; color: white; padding: 1.45rem 1.85rem;
        border-radius: 14px; margin: 0 0 1.1rem 0; border-left: 6px solid #31C3B1;}
    .dashboard-heading h1 {color: #fff; font-size: 2.25rem; line-height: 1.15; padding: 0; margin: 0 0 .45rem;}
    .dashboard-heading p {color: #DCE9EF; font-size: .96rem; margin: 0; line-height: 1.5;}
    [data-testid="stMetric"] {background: white; border: 1px solid #DFE6EC;
        padding: .85rem 1rem; border-radius: 12px; border-top: 3px solid #007C78;}
    [data-testid="stMetricLabel"] {color: #536779;}
    [data-testid="stMetricValue"] {font-size: clamp(1.15rem, 2vw, 1.9rem);}
    [data-testid="stSidebar"] {border-right: 1px solid #DFE6EC;}
    [data-testid="stTabs"] button {font-weight: 600;}
    [data-testid="stTabs"] button[aria-selected="true"] {color: #007C78;}
    [data-testid="stPlotlyChart"] {background: #fff; border-radius: 12px;}
    @media (max-width: 680px) {.dashboard-heading {padding: 1rem;} .dashboard-heading h1 {font-size: 1.8rem;}}
</style>
<div class="dashboard-heading"><h1>AutoInsight</h1>
<p>European vehicle listings · November 2025 · advertised asking prices in EUR</p></div>
""", unsafe_allow_html=True)

@st.cache_data
def cached_data(path, file_mtime):
    return load_data(path)

if not DATA_PATH.exists():
    st.error("Place cleaned_car_sales.csv in data/cleaned/ and reload.")
    st.stop()
try:
    d = cached_data(DATA_PATH, DATA_PATH.stat().st_mtime_ns)
except Exception as exc:
    st.error(f"Unable to load the validated data: {exc}")
    st.stop()

def options(col, frame=d):
    return sorted(frame[col].fillna("Unknown").astype(str).unique())

with st.sidebar:
    st.header("Explore listings")
    st.caption("Use the filters to update all dashboard sections.")
    if st.button("Reset filters", width="stretch"):
        for k in ("country","make","model","fuel_type","transmission","vehicle_type","condition","min_price","max_price","limit_mileage","mileage_limit","buyer_budget","buyer_sort","comparison_ids"):
            st.session_state.pop(k, None)
        st.rerun()
    selected = {}
    for col,label in [("country","Country"),("make","Brand")]:
        selected[col] = st.multiselect(label, options(col), key=col)
    model_source = d[d.make.isin(selected["make"])] if selected["make"] else d
    selected["model"] = st.multiselect("Model", options("model", model_source), key="model")
    for col,label in [("fuel_type","Fuel type"),("transmission","Transmission"),("vehicle_type","Vehicle type"),("condition","Condition")]:
        selected[col] = st.multiselect(label, options(col), key=col)
    lo = st.number_input("Minimum price (€)", min_value=0, value=int(d.price.min()), step=500, key="min_price")
    hi = st.number_input("Maximum price (€)", min_value=0, value=int(d.price.max()), step=500, key="max_price")
    limit_km = st.checkbox("Set maximum mileage",key="limit_mileage")
    km = st.number_input("Maximum mileage (km)",min_value=0,value=150000,step=10000,key="mileage_limit") if limit_km else None
    st.caption("No selection means all categories; unknown mileage is excluded only when a mileage limit is set.")

if lo > hi:
    st.warning("Minimum price must not exceed maximum price.")
    st.stop()
f = filter_data(d, selected, (lo,hi), km)
if f.empty:
    st.info("No matching listings. Adjust or reset filters.")
    st.stop()

def money(x):
    return f"€{x:,.2f}" if pd.notna(x) else "N/A"
def integer(x):
    return f"{x:,.0f}" if pd.notna(x) else "N/A"
k = calculate_kpis(f)
cols = st.columns(4)
cols[0].metric("Matching listings", integer(k["listings"]))
cols[1].metric("Median asking price", money(k["median_price"]))
cols[2].metric("Brands", integer(k["brands"]))
cols[3].metric("Electric share (known fuel)",f'{k["ev_share"]:.2f}%' if pd.notna(k["ev_share"]) else "N/A")
cols = st.columns(3)
cols[0].metric("Average asking price",money(k["average_price"]))
cols[1].metric("Median mileage",integer(k["median_mileage"])+" km" if pd.notna(k["median_mileage"]) else "N/A")
cols[2].metric("Countries",integer(k["countries"]))
st.caption(f"{len(f):,} of {len(d):,} listings shown. Counts represent listings, not purchases.")
summary = summarize(f)
def show(fig, common_style=False):
    if common_style:
        style_chart(fig)
    with st.container(border=True):
        st.plotly_chart(fig, width="stretch", config=config, theme=None)
def chart_if(table, builder, message):
    if table.empty:
        st.info(message)
    else:
        show(builder(summary))
overview, brand_tab, price_tab, fuel_tab, country_tab, buyer_tab, about = st.tabs(
    ["Market overview","Brands & models","Price & specifications","Fuel types","Countries","Car finder & comparison","Data & method"])
with overview:
    st.subheader("Market overview")
    st.caption("Explore the distribution of asking prices and the most frequently listed brands.")
    a,b = st.columns(2)
    with a: show(price_bands(summary))
    with b: show(brands(summary))
    st.subheader("Insights for your selection")
    for message in selection_insights(f):
        st.write("• " + message)
    st.subheader("Vehicle inventory")
    st.dataframe(f[["make","model","price","fuel_type","mileage","country","condition"]].head(1000),hide_index=True,width="stretch")
    st.download_button("Export filtered listing summary (CSV)", f[["make","model","price","fuel_type","mileage","country","condition"]].to_csv(index=False).encode("utf-8"),"filtered_listings.csv","text/csv")
with brand_tab:
    st.subheader("Brand and model comparisons")
    st.caption("Explore listing volume, typical asking prices and vehicle age.")
    chart_if(summary["makes"],gaps,"No brand prices available.")
    chart_if(summary["models"],models,"No known model groups available.")
with price_tab:
    st.subheader("Price and vehicle characteristics")
    chart_if(summary["years"],cohorts,"No registration cohorts with at least 50 listings in 2012–2025.")
    st.caption("Registration cohorts are different vehicles in one snapshot, not historical sales or measured depreciation.")
    s=f.dropna(subset=["mileage"])
    if not s.empty:
        plot_sample=s.sample(min(6000,len(s)),random_state=42)
        show(px.scatter(plot_sample,x="mileage",y="price",color="fuel_type",log_y=True,color_discrete_map=FUEL_COLORS,opacity=0.55,
                        labels={"mileage":"Mileage (km)","price":"Asking price (EUR, log scale)","fuel_type":"Fuel type"},
                        title=f"Mileage and asking price · {len(plot_sample):,} sampled listings",template="plotly_white"),common_style=True)
    else: st.info("Mileage unavailable for the selection.")
    t=f.groupby("transmission",dropna=False).size().reset_index(name="Listings")
    show(px.bar(t,x="transmission",y="Listings",title="Transmission distribution",template="plotly_white",color_discrete_sequence=[TEAL]),common_style=True)
with fuel_tab:
    st.subheader("Petrol vs electric")
    st.caption("Shares use all known-fuel listings in the current selection as the denominator, including other fuels. Missing prices/mileage summaries are shown as unavailable.")
    comparison = fuel_comparison(f)
    compare_plot = comparison.dropna(subset=["Share of known fuel (%)"])
    if not compare_plot.empty:
        fig = px.bar(compare_plot, x="Fuel type", y="Share of known fuel (%)",
                     color="Fuel type", color_discrete_map=FUEL_COLORS,
                     text="Share of known fuel (%)", hover_data=["Listings"],
                     title="Petrol and electric inventory share", template="plotly_white")
        fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False, height=350)
        fig.update_yaxes(range=[0, max(10, compare_plot["Share of known fuel (%)"].max()*1.18)], ticksuffix="%")
        show(fig, common_style=True)
    st.dataframe(comparison, hide_index=True, width="stretch",
                 column_config={
                     "Share of known fuel (%)": st.column_config.NumberColumn(format="%.2f%%"),
                     "Median asking price (€)": st.column_config.NumberColumn(format="€%.2f"),
                     "Median mileage (km)": st.column_config.NumberColumn(format="%.0f"),
                 })
    st.caption("Listing availability and asking prices cannot establish consumer preferences, purchase rates, or running costs.")
    chart_if(summary["fuel"],fuels,"No known fuel types available.")
    known=f[f.fuel_type.ne("Unknown")]
    if not known.empty:
        fp=known.groupby("fuel_type").price.agg(median="median",listings="size").reset_index()
        show(px.bar(fp,x="fuel_type",y="median",color="fuel_type",color_discrete_map=FUEL_COLORS,hover_data=["listings"],title="Median asking price by fuel type",
                    labels={"fuel_type":"Fuel type","median":"Median asking price (EUR)"},template="plotly_white").update_layout(showlegend=False),common_style=True)
        show(px.box(known,x="fuel_type",y="price",color="fuel_type",color_discrete_map=FUEL_COLORS,log_y=True,points=False,
                    title="Price distributions by fuel type (log scale)",labels={"fuel_type":"Fuel type","price":"Asking price (EUR)"},template="plotly_white").update_layout(showlegend=False),common_style=True)
        st.dataframe(fp,hide_index=True)
    else: st.info("No known powertrain groups in this selection.")
with country_tab:
    st.subheader("European market comparison")
    st.caption("Compare geographical coverage, asking prices and the fuel mix within each country.")
    chart_if(summary["country"],countries,"No known countries available.")
    cg=f[f.country.ne("Unknown")]
    if not cg.empty:
        cp=cg.groupby("country").price.agg(median="median",listings="size").reset_index()
        show(px.bar(cp,x="country",y="median",hover_data=["listings"],title="Median asking price by country",
                    labels={"median":"Median asking price (EUR)"},template="plotly_white", color_discrete_sequence=[BLUE]),common_style=True)
        cf=cg[cg.fuel_type.ne("Unknown")].groupby(["country","fuel_type"]).size().reset_index(name="listings")
        if not cf.empty:
            cf["share"]=100*cf.listings/cf.groupby("country").listings.transform("sum")
            show(px.bar(cf,x="country",y="share",color="fuel_type",color_discrete_map=FUEL_COLORS,barmode="stack",hover_data=["listings"],
                        title="Fuel mix within each country (known fuel only)",labels={"share":"Within-country share (%)","fuel_type":"Fuel type"},template="plotly_white"),common_style=True)
with buyer_tab:
    st.subheader("Find vehicles within your budget")
    st.caption("Uses the sidebar filters and your maximum asking price. This is a historical listing shortlist, not a live inventory or affordability assessment.")
    a, b = st.columns(2)
    budget = a.number_input("Your maximum budget (€)", min_value=0, value=50000, step=500, key="buyer_budget")
    order = b.selectbox("Sort shortlist by", list(SORT_OPTIONS), key="buyer_sort")
    candidates = find_candidates(f, budget, order)
    a, b, c = st.columns(3)
    a.metric("Within budget", integer(len(candidates)))
    b.metric("Median asking price", money(candidates.price.median()))
    c.metric("Median mileage", integer(candidates.mileage.median()) + " km" if candidates.mileage.notna().any() else "N/A")
    budget_fig = go.Figure(go.Bar(
        x=[len(candidates), len(f)-len(candidates)], y=["Within budget", "Above budget"],
        orientation="h", marker_color=[TEAL, "#B8C7D5"],
        text=[f"{len(candidates):,}", f"{len(f)-len(candidates):,}"], textposition="outside",
        cliponaxis=False, hovertemplate="%{y}: %{x:,} listings<extra></extra>"))
    budget_fig.update_layout(title="Budget coverage of the selected inventory", height=300,
                             xaxis_title="Listings", yaxis_title=None,
                             yaxis=dict(autorange="reversed"), xaxis=dict(range=[0, max(1, len(f)*1.22)]))
    show(budget_fig, common_style=True)
    if candidates.empty:
        st.info("No listings meet your budget and sidebar filters. Try a different selection.")
    else:
        st.caption(f"Showing the first {min(200, len(candidates)):,} of {len(candidates):,} matching listings, ordered by {order.lower()}. Download the full shortlist below.")
        preview = candidates.head(200)
        st.dataframe(display_listings(preview), hide_index=True, width="stretch")
        st.download_button("Download budget shortlist (CSV)", display_listings(candidates).to_csv(index=False).encode("utf-8"), "budget_shortlist.csv", "text/csv")
        st.subheader("Compare up to three vehicles")
        opts = preview.id.tolist()
        previous = st.session_state.get("comparison_ids", [])
        if any(i not in opts for i in previous):
            st.session_state["comparison_ids"] = [i for i in previous if i in opts]
        labels = {row.id: f"{row.make} {row.model if pd.notna(row.model) else 'Unknown model'} · €{row.price:,.0f} · {row.country} · ID {row.id}" for row in preview.itertuples()}
        chosen = st.multiselect("Choose 2–3 listings from the displayed shortlist", opts, format_func=lambda i: labels[i], max_selections=3, key="comparison_ids")
        if len(chosen) >= 2:
            selected_cars = compare_listings(preview, chosen)
            side_by_side = selected_cars.set_index("Listing ID").T
            side_by_side.columns = [f"Vehicle {i+1}" for i in range(len(chosen))]
            side_by_side = side_by_side.apply(lambda col: col.map(lambda v: "Unknown" if pd.isna(v) else str(v)))
            # Keep the original listing identifiers visible for traceability.
            side_by_side.loc["Listing ID"] = [str(i) for i in chosen]
            st.dataframe(side_by_side, width="stretch")
            chart_cars = selected_cars.copy()
            chart_cars["Vehicle"] = [f"Vehicle {i+1}" for i in range(len(chart_cars))]
            chart_cars["Model label"] = chart_cars["Brand"].astype(str) + " " + chart_cars["Model"].fillna("Unknown").astype(str)
            fig = px.bar(chart_cars, x="Vehicle", y="Asking price (€)", text="Asking price (€)",
                         hover_data=["Model label"], title="Selected vehicle asking prices",
                         color_discrete_sequence=[TEAL], template="plotly_white")
            fig.update_traces(texttemplate="€%{text:,.0f}", textposition="outside", cliponaxis=False)
            fig.update_yaxes(range=[0, chart_cars["Asking price (€)"].max()*1.22])
            fig.update_layout(height=360)
            show(fig, common_style=True)
            delta = selected_cars["Asking price (€)"].max() - selected_cars["Asking price (€)"].min()
            st.write(f"Asking-price difference between the most and least expensive selected vehicles: **€{delta:,.2f}**.")
            st.caption("A lower price, mileage or newer year does not independently establish vehicle quality. Inspect and verify listings before making a purchase.")
        else:
            st.info("Select at least two listings to see a side-by-side comparison.")
with about:
    st.subheader("Dataset and methodology")
    st.markdown("**Dataset:** AutoScout24 Car Listings Dataset (2025), Muhammed Çelik. [Zenodo record and DOI](https://doi.org/10.5281/zenodo.17643343).")
    st.write("Unit of observation: one retained vehicle listing; EUR advertised prices. Includes passenger cars and transporters unless filtered.")
    st.write("Member 1 validated prices, duplicate IDs, missing values and potential duplicates; original price values retained. Member 2's summary tables provide validation benchmarks. Member 3 supplied seven reusable chart functions. This dashboard recalculates statistics on filtered records.")
    st.write("Missing or unknown values are excluded from relevant denominators, not replaced by invented values. Registration year falls back to production year; 2026 entries are excluded from the 2012–2025 cohort chart.")
    st.write("Decision support: the budget finder applies an inclusive asking-price limit to the currently filtered listings. It sorts by price, mileage or recorded year without inventing a quality score. Up to three of the displayed candidates can be compared using unique IDs.")
    st.write("Limitations: a single marketplace snapshot with uneven brand and country coverage; advertised prices are not transaction prices. No buyer intentions, income or confirmed sales. Associations are descriptive and do not establish causation.")
    quality = pd.DataFrame({"Attribute":["Fuel","Country","Mileage","Recorded year"],
                            "Unavailable":[int(f.fuel.isna().sum()), int(f.country_code.isna().sum()),
                                           int(f.mileage.isna().sum()), int(f.reg_year.isna().sum())]})
    quality["Available"] = len(f)-quality["Unavailable"]
    quality_plot = quality.melt(id_vars="Attribute", value_vars=["Available","Unavailable"],
                                var_name="Status", value_name="Listings")
    quality_plot["Share (%)"] = quality_plot["Listings"] / len(f) * 100
    qfig = px.bar(quality_plot, y="Attribute", x="Share (%)", color="Status", barmode="stack",
                  color_discrete_map={"Available":TEAL,"Unavailable":"#B8C7D5"}, hover_data=["Listings"],
                  title="Data completeness in the current selection", template="plotly_white")
    qfig.update_layout(height=360)
    qfig.update_xaxes(range=[0,100], ticksuffix="%")
    show(qfig, common_style=True)
    st.write(f"Selected unknown fuel: {f.fuel.isna().sum():,}; unknown country: {f.country_code.isna().sum():,}; missing mileage: {f.mileage.isna().sum():,}.")
