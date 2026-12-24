"""Local browser interface for AutoInsight, backed by the shared Python analysis."""
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.offline import get_plotlyjs
from data_loader import load_data, filter_data, calculate_kpis
from decision_support import find_candidates, display_listings, compare_listings, fuel_comparison, selection_insights, SORT_OPTIONS
from visualizations import summarize, price_bands, brands, gaps, models, cohorts, fuels, countries, FUEL_COLORS, TEAL, BLUE

WEB = Path(__file__).resolve().parent / "web"
CATEGORIES = {"country":"Country", "make":"Brand", "model":"Model", "fuel_type":"Fuel type",
              "transmission":"Transmission", "vehicle_type":"Vehicle type", "condition":"Condition"}
DATA = None
def source():
    global DATA
    if DATA is None: DATA = load_data()
    return DATA

def records(frame):
    return json.loads(frame.to_json(orient="records", force_ascii=False))

def options():
    d=source()
    return {"categories":{col:sorted(d[col].fillna("Unknown").astype(str).unique()) for col in CATEGORIES},
            "models": {str(k): sorted(g.model.fillna("Unknown").astype(str).unique()) for k,g in d.groupby("make")},
            "min":int(d.price.min()),"max":int(d.price.max()),"total":len(d)}

def selected(payload):
    d=source()
    selection={k:v for k,v in payload.get("selections",{}).items() if k in CATEGORIES and isinstance(v,list)}
    lo=float(payload.get("min", d.price.min()))
    hi=float(payload.get("max", d.price.max()))
    if lo < 0 or hi < lo: raise ValueError("Enter a valid asking-price range.")
    km=payload.get("mileage")
    if km is not None: km=float(km)
    return filter_data(d,selection,(lo,hi),km)

def chart(fig, height=345, title=None):
    # Chart headings are rendered in HTML cards to avoid clipped Plotly titles.
    label=title or (fig.layout.title.text or "Chart").replace("<b>","").replace("</b>","")
    fig.update_layout(title=None, height=height, paper_bgcolor="#fff", plot_bgcolor="#fff",
      font=dict(family="Arial, sans-serif",size=12,color="#34455A"),
      margin=dict(l=60,r=28,t=18,b=70), hoverlabel=dict(bgcolor="#172D40",font_color="#fff"),
      legend=dict(orientation="h",x=0,y=-.23,font=dict(size=11)))
    fig.update_xaxes(automargin=True,zeroline=False,gridcolor="#E7EDF3")
    fig.update_yaxes(automargin=True,zeroline=False,gridcolor="#E7EDF3")
    if fig.layout.updatemenus: fig.update_layout(margin=dict(t=60), height=height+48)
    return {"title":label,"figure":json.loads(fig.to_json())}

def view(payload):
    f=selected(payload)
    page=payload.get("page","overview")
    k=calculate_kpis(f)
    response={"kpis":{name: (None if pd.isna(v) else float(v)) for name,v in k.items()},
              "total":len(source()),"charts":[],"insights":selection_insights(f),"rows":[]}
    if f.empty: return response
    s=summarize(f); out=response["charts"]
    def add(fig,height=345,title=None):
        out.append(chart(fig,height,title))
    if page=="overview":
        add(price_bands(s),350)
        add(brands(s),350)
        known=f[f.fuel.notna()].fuel_type.value_counts().rename_axis("Fuel").reset_index(name="Listings")
        if not known.empty:
            fig=px.pie(known,names="Fuel",values="Listings",hole=.68,color="Fuel",color_discrete_map=FUEL_COLORS)
            fig.update_traces(textinfo="percent",textposition="inside")
            add(fig,310,"Powertrain mix · known fuel")
        c=f[f.country.ne("Unknown")].country.value_counts().rename_axis("Country").reset_index(name="Listings")
        if not c.empty:
            add(px.bar(c.sort_values("Listings"),x="Listings",y="Country",orientation="h",color_discrete_sequence=[BLUE]),310,"Listings by country")
        response["rows"]=records(display_listings(f.head(100)))
    elif page=="brands":
        add(gaps(s),390)
        if not s["models"].empty: add(models(s),420)
        response["rows"]=records(s["makes"])
    elif page=="prices":
        if not s["years"].empty: add(cohorts(s),390)
        sample=f.dropna(subset=["mileage"])
        if not sample.empty:
            sample=sample.sample(min(len(sample),6000),random_state=42)
            add(px.scatter(sample,x="mileage",y="price",color="fuel_type",color_discrete_map=FUEL_COLORS,
                log_y=True,opacity=.55,labels={"mileage":"Mileage (km)","price":"Asking price (EUR, log scale)","fuel_type":"Fuel"}),400,
                f"Mileage and asking price · {len(sample):,} listings")
        t=f.transmission.fillna("Unknown").value_counts().rename_axis("Transmission").reset_index(name="Listings")
        add(px.bar(t,x="Transmission",y="Listings",color_discrete_sequence=[TEAL]),330,"Transmission distribution")
    elif page=="fuel":
        cmp=fuel_comparison(f)
        fig=px.bar(cmp,x="Fuel type",y="Share of known fuel (%)",color="Fuel type",color_discrete_map=FUEL_COLORS,text="Share of known fuel (%)")
        fig.update_layout(showlegend=False);fig.update_traces(texttemplate="%{text:.2f}%",textposition="outside",cliponaxis=False)
        fig.update_yaxes(range=[0,max(10,cmp["Share of known fuel (%)"].max()*1.20)])
        add(fig,330,"Petrol vs electric · inventory share")
        if not s["fuel"].empty:add(fuels(s),330)
        known=f[f.fuel.notna()]
        if not known.empty:
            med=known.groupby("fuel_type").price.agg(median="median",listings="size").reset_index()
            add(px.bar(med,x="fuel_type",y="median",color="fuel_type",color_discrete_map=FUEL_COLORS,hover_data=["listings"],
              labels={"fuel_type":"Fuel type","median":"Median price (EUR)"}).update_layout(showlegend=False),340,"Median asking price by fuel")
            add(px.box(known,x="fuel_type",y="price",color="fuel_type",color_discrete_map=FUEL_COLORS,log_y=True,points=False,
              labels={"fuel_type":"Fuel type","price":"Asking price (EUR, log scale)"}).update_layout(showlegend=False),340,"Price distribution by fuel")
        response["rows"]=records(cmp)
    elif page=="countries":
        if not s["country"].empty: add(countries(s),360)
        known=f[f.country.ne("Unknown")]
        if not known.empty:
            med=known.groupby("country").price.agg(median="median",listings="size").reset_index()
            add(px.bar(med.sort_values("median"),x="median",y="country",orientation="h",hover_data=["listings"],color_discrete_sequence=[BLUE],
              labels={"median":"Median price (EUR)","country":"Country"}),360,"Median asking price by country")
            cf=known[known.fuel.notna()].groupby(["country","fuel_type"]).size().reset_index(name="Listings")
            if not cf.empty:
                cf["Share (%)"]=100*cf.Listings/cf.groupby("country").Listings.transform("sum")
                add(px.bar(cf,x="country",y="Share (%)",color="fuel_type",color_discrete_map=FUEL_COLORS,barmode="stack",hover_data=["Listings"],
                  labels={"country":"Country","fuel_type":"Fuel"}),380,"Fuel mix within each country")
            response["rows"]=records(med)
    elif page=="finder":
        budget=max(0,float(payload.get("budget",50000)));order=payload.get("order","Lowest asking price")
        if order not in SORT_OPTIONS:raise ValueError("Invalid sort order.")
        c=find_candidates(f,budget,order); preview=c.head(200)
        response["budget"]={"count":len(c),"median":None if c.empty else float(c.price.median()),
            "mileage":None if c.mileage.dropna().empty else float(c.mileage.median())}
        fig=go.Figure(go.Bar(x=[len(c),len(f)-len(c)],y=["Within budget","Above budget"],orientation="h",
          marker_color=[TEAL,"#BCC8D7"],text=[f"{len(c):,}",f"{len(f)-len(c):,}"],textposition="outside",cliponaxis=False))
        fig.update_xaxes(range=[0,max(1,len(f)*1.25)],title="Listings");fig.update_yaxes(autorange="reversed")
        add(fig,235,"Budget coverage")
        response["rows"]=records(display_listings(preview))
        ids=payload.get("compare",[])
        ids=preview[preview.id.astype(str).isin([str(i) for i in ids])].id.tolist()[:3]
        if len(ids)>=2:
            cars=compare_listings(preview,ids)
            response["comparison"]=records(cars)
            cars=cars.copy();cars["Vehicle"]=[f"Vehicle {i+1}" for i in range(len(cars))]
            add(px.bar(cars,x="Vehicle",y="Asking price (€)",color_discrete_sequence=[TEAL],text="Asking price (€)",
              hover_data=["Brand","Model"]).update_traces(texttemplate="€%{text:,.0f}",textposition="outside",cliponaxis=False)
              .update_yaxes(range=[0,cars["Asking price (€)"].max()*1.25]),290,"Selected vehicle asking prices")
    elif page=="method":
        q=pd.DataFrame({"Field":["Fuel","Country","Mileage","Recorded year"],"Unavailable":[f.fuel.isna().sum(),f.country_code.isna().sum(),f.mileage.isna().sum(),f.reg_year.isna().sum()]})
        q["Available"]=len(f)-q.Unavailable
        m=q.melt(id_vars="Field",var_name="Status",value_name="Listings");m["Share (%)"]=m.Listings/len(f)*100
        add(px.bar(m,y="Field",x="Share (%)",color="Status",barmode="stack",color_discrete_map={"Available":TEAL,"Unavailable":"#BCC8D7"},hover_data=["Listings"]),320,"Completeness of selected data")
        response["rows"]=records(q)
    return response

class Handler(BaseHTTPRequestHandler):
    def send(self,body,typ,status=200,headers=None):
        self.send_response(status);self.send_header("Content-Type",typ);self.send_header("Content-Length",str(len(body)))
        self.send_header("X-Content-Type-Options","nosniff")
        for k,v in (headers or {}).items():self.send_header(k,v)
        self.end_headers();self.wfile.write(body)
    def json(self,obj,status=200):
        self.send(json.dumps(obj,allow_nan=False,ensure_ascii=False).encode(),"application/json; charset=utf-8",status)
    def do_GET(self):
        try:
            if self.path=="/health": self.json({"status":"ok"});return
            if self.path=="/api/options": self.json(options());return
            if self.path=="/plotly.js": self.send(get_plotlyjs().encode(),"application/javascript");return
            routes={"/":"index.html","/style.css":"style.css","/app.js":"app.js"}
            if self.path not in routes:self.send(b"Not found","text/plain",404);return
            filename=routes[self.path];types={"html":"text/html","css":"text/css","js":"application/javascript"}
            self.send((WEB/filename).read_bytes(),types[filename.split(".")[-1]]+"; charset=utf-8")
        except Exception as e:self.json({"error":str(e)},500)
    def do_POST(self):
        try:
            length=int(self.headers.get("Content-Length","0"))
            if length>100000:raise ValueError("Request too large.")
            payload=json.loads(self.rfile.read(length))
            if self.path=="/api/view":self.json(view(payload));return
            if self.path=="/api/export":
                f=selected(payload)
                if payload.get("page")=="finder": f=find_candidates(f,float(payload.get("budget",50000)),payload.get("order","Lowest asking price"))
                self.send(display_listings(f).to_csv(index=False).encode("utf-8-sig"),"text/csv",headers={"Content-Disposition":"attachment; filename=vehicle_listings.csv"});return
            self.send(b"Not found","text/plain",404)
        except Exception as e:self.json({"error":str(e)},400)

if __name__=="__main__":
    import argparse, os, webbrowser
    cloud = bool(os.environ.get("PORT"))
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8502")))
    parser.add_argument("--host", default="0.0.0.0" if cloud else "127.0.0.1")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    source()
    addr = f"http://{args.host}:{args.port}"
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"AutoInsight · {addr}", flush=True)
    if not args.no_browser and not cloud:
        webbrowser.open(f"http://127.0.0.1:{args.port}")
    try:server.serve_forever()
    except KeyboardInterrupt:server.server_close()
