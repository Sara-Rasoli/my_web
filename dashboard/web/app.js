"use strict";
const $ = id => document.getElementById(id);
const pages={
 overview:["Market overview","Explore vehicle availability, asking prices and the composition of the market."],
 brands:["Brands & models","Compare leading manufacturers and model-level price, age and listing volume."],
 prices:["Price & specifications","Explore registration cohorts, mileage and transmission."],
 fuel:["Fuel types","Compare petrol, diesel, hybrid and electric vehicle availability and asking prices."],
 countries:["Countries","Explore geographical coverage, asking prices and powertrain composition."],
 finder:["Car finder & comparison","Find vehicles within your budget, then select up to three listings to compare."],
 method:["Data & method","Review the dataset, missing values and interpretation limits."]
};
const categories={country:"Country",make:"Brand",model:"Model",fuel_type:"Fuel type",transmission:"Transmission",vehicle_type:"Vehicle type",condition:"Condition"};
let meta, page="overview", filters={}, current=null, chosen=new Set(), requestID=0;
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n;};
const fmt=n=>n==null?"—":Number(n).toLocaleString("en-IE",{maximumFractionDigits:0});
const money=n=>n==null?"—":Number(n).toLocaleString("en-IE",{style:"currency",currency:"EUR",maximumFractionDigits:0});
const pct=n=>n==null?"—":Number(n).toFixed(2)+"%";
function status(text,err=false){$("status").hidden=!text;$("status").textContent=text;$("status").className=err?"error":"";}
function multi(key,values,target){
  let wrap=el("div","filter-field"), label=el("span",null,categories[key]);wrap.append(label);
  const details=el("details","multi");const summary=el("summary",null,"All "+(key==="country"?"countries":key==="make"?"brands":key==="model"?"models":"options")); details.append(summary);
  const menu=el("div","dropdown"),search=el("input");search.type="search";search.placeholder="Search…";search.setAttribute("aria-label","Search "+categories[key]);menu.append(search);
  const choices=el("div");menu.append(choices);details.append(menu);wrap.append(details);target.append(wrap);
  const render=()=>{choices.replaceChildren();const term=search.value.toLowerCase();
    for(const val of values.filter(v=>String(v).toLowerCase().includes(term))){
      const row=el("label"),cb=el("input");cb.type="checkbox";cb.value=val;cb.checked=(filters[key]||[]).includes(val);
      cb.addEventListener("change",()=>{let a=new Set(filters[key]||[]);cb.checked?a.add(val):a.delete(val);filters[key]=[...a];updateLabel();if(key==="make")rebuildModels();});
      row.append(cb,document.createTextNode(val));choices.append(row);
    }};
  const updateLabel=()=>{const a=filters[key]||[];summary.textContent=a.length===0?"All options":a.length===1?a[0]:a.length+" selected";};
  search.addEventListener("input",render);details.addEventListener("toggle",()=>{if(details.open){document.querySelectorAll(".multi[open]").forEach(x=>{if(x!==details)x.open=false;});render();}});
  updateLabel();render();return wrap;
}
function rebuildModels(){
  const old=$("model-filter");if(!old)return;
  const vals=filters.make?.length?[...new Set(filters.make.flatMap(k=>meta.models[k]||[]))].sort():meta.categories.model;
  filters.model=(filters.model||[]).filter(v=>vals.includes(v));
  const temp=el("div");const w=multi("model",vals,temp);w.id="model-filter";old.replaceWith(w);
}
function numeric(key,label,value,target){
  const w=el("label","filter-field",label),i=el("input");i.type="number";i.id=key;i.min=0;i.step=500;i.value=value;w.append(i);target.append(w);
}
function initFilters(){
  filters={};const target=$("filter-fields"),advanced=$("advanced-fields");target.replaceChildren();advanced.replaceChildren();
  multi("country",meta.categories.country,target);multi("make",meta.categories.make,target);multi("fuel_type",meta.categories.fuel_type,target);
  multi("model",meta.categories.model,target).id="model-filter";
  numeric("min","Min. price (€)",meta.min,target);numeric("max","Max. price (€)",meta.max,target);
  for(const k of ["transmission","vehicle_type","condition"])multi(k,meta.categories[k],advanced);
  numeric("mileage","Max. mileage (km)","",advanced);$("mileage").placeholder="No limit";
}
function payload(){return {page,selections:filters,min:Number($("min").value),max:Number($("max").value),mileage:$("mileage").value===""?null:Number($("mileage").value),budget:Number($("budget").value),order:$("sort").value,compare:[...chosen]};}
function metric(label,value,note,icon){const card=el("div","metric"),head=el("div","metric-label",label);head.append(el("span","metric-icon",icon));card.append(head,el("div","value",value),el("div","note",note));return card;}
function renderMetrics(k,total){
  const metrics=$("metrics");metrics.replaceChildren(
    metric("Matching listings",fmt(k.listings),fmt(total)+" listings in dataset","▦"),
    metric("Median asking price",money(k.median_price),"Typical advertised price","€"),
    metric("Brands & countries",fmt(k.brands)+" / "+fmt(k.countries),"Distinct known categories","◎"),
    metric("Electric share",pct(k.ev_share),"Of known-fuel listings","◉"),
    metric("Average asking price",money(k.average_price),"Arithmetic mean","€"),
    metric("Median mileage",k.median_mileage==null?"—":fmt(k.median_mileage)+" km","Known mileage only","↗")
  );}
function renderCharts(charts){
  const root=$("charts");for(const old of root.querySelectorAll(".plot"))Plotly.purge(old);root.replaceChildren();
  for(const [i,c] of charts.entries()){
    const card=el("article","chart-card"+((page==="brands"||page==="prices"&&i===1||page==="countries"&&i===2||page==="method")?" wide":"")),plot=el("div","plot");
    card.append(el("h2",null,c.title),plot);root.append(card);
    Plotly.newPlot(plot,c.figure.data,c.figure.layout,{responsive:true,displaylogo:false,scrollZoom:false});
  }
}
function cellValue(key,value){
  if(value==null)return "—";if(key==="Listing ID")return String(value);
  if(typeof value==="number"){if(/share|%/i.test(key))return value.toFixed(2)+"%";if(/price|median|mean/i.test(key)&&!/mileage|km/i.test(key))return money(value);return fmt(value);}
  return String(value);
}
const labels={make:"Brand",median:"Median asking price",mean:"Mean asking price",n:"Listings",age:"Median age (years)",km:"Median mileage (km)",country:"Country",listings:"Listings"};
function renderTable(rows,title,note){
  $("table-panel").hidden=!rows.length;$("table-title").textContent=title;$("table-note").textContent=note;
  const head=$("table-head"),body=$("table-body");head.replaceChildren();body.replaceChildren();if(!rows.length)return;
  const keys=Object.keys(rows[0]);const tr=el("tr");if(page==="finder")tr.append(el("th",null,"Compare"));for(const k of keys)tr.append(el("th",null,labels[k]||k));head.append(tr);
  for(const row of rows){const tr=el("tr");if(page==="finder"){
      const td=el("td"),input=el("input","select-check");input.type="checkbox";const id=String(row["Listing ID"]);input.checked=chosen.has(id);input.setAttribute("aria-label","Compare "+row.Brand+" "+row.Model+" "+id);
      input.addEventListener("change",()=>{if(input.checked&&chosen.size>=3){input.checked=false;status("You can compare up to three vehicles.");return;}input.checked?chosen.add(id):chosen.delete(id);renderComparison(rows);});
      td.append(input);tr.append(td);
    }
    for(const k of keys){const td=el("td",typeof row[k]==="number"?"numeric":null,cellValue(k,row[k]));tr.append(td);}body.append(tr);
  }
}
function renderComparison(rows){
  const selected=rows.filter(x=>chosen.has(String(x["Listing ID"])));
  $("comparison").hidden=page!=="finder"||selected.length===0;$("view-comparison").hidden=page!=="finder"||selected.length===0;$("view-comparison").textContent="Compare "+selected.length+" selected";$("comparison-count").textContent=selected.length+" of 3 selected";const root=$("comparison-content");root.replaceChildren();
  if(!selected.length)return;
  const cards=el("div","comparison-cards");
  for(const row of selected){const c=el("div","vehicle-card");c.append(el("h3",null,[row.Brand,row.Model].filter(Boolean).join(" ")),el("strong",null,money(row["Asking price (€)"])),el("p",null,[row["Fuel type"],row.Condition,row.Country].filter(Boolean).join(" · ")),el("p",null,fmt(row["Mileage (km)"])+" km · "+(row["Registration/production year"]||"Unknown year")));cards.append(c);}root.append(cards);
  if(selected.length<2){root.append(el("p","muted","Select at least one more vehicle in the table."));return;}
  const wrap=el("div","table-wrap"),table=el("table"),head=el("thead"),row=el("tr");row.append(el("th",null,"Attribute"));selected.forEach((_,i)=>row.append(el("th",null,"Vehicle "+(i+1))));head.append(row);table.append(head);
  const body=el("tbody");for(const key of Object.keys(selected[0])){const tr=el("tr");tr.append(el("th",null,key));for(const v of selected)tr.append(el("td",null,cellValue(key,v[key])));body.append(tr);}table.append(body);wrap.append(table);root.append(wrap);
  const prices=selected.map(v=>v["Asking price (€)"]);root.append(el("p",null,"Asking-price difference: "+money(Math.max(...prices)-Math.min(...prices))));
  const graph=el("div","plot");root.append(graph);Plotly.newPlot(graph,[{type:"bar",x:selected.map((_,i)=>"Vehicle "+(i+1)),y:prices,marker:{color:["#007C78","#3569A7","#B87527"]},text:prices.map(money),textposition:"outside",cliponaxis:false}],{height:250,margin:{t:15,l:65,r:25,b:45},yaxis:{title:"Asking price (EUR)",range:[0,Math.max(...prices)*1.25],gridcolor:"#E0E7EE"},paper_bgcolor:"white",plot_bgcolor:"white",font:{family:"Arial",color:"#34455A"}},{responsive:true,displaylogo:false});
}
async function refresh(){
  const id=++requestID;status("Updating dashboard…");$("apply").disabled=true;try{
    const resp=await fetch("/api/view",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload())});
    const data=await resp.json();if(id!==requestID)return;if(!resp.ok)throw new Error(data.error||"Unable to load data");
    current=data;renderMetrics(data.kpis,data.total);renderCharts(data.charts);
    $("scope").textContent=fmt(data.kpis.listings)+" of "+fmt(data.total)+" listings · advertised prices in EUR";
    $("insights").hidden=page!=="overview"||!data.insights.length;$("insight-list").replaceChildren(...data.insights.map(x=>el("li",null,x)));
    $("finder-controls").hidden=page!=="finder";$("methods").hidden=page!=="method";
    if(page==="finder"){const b=data.budget||{count:0,median:null,mileage:null};$("budget-metrics").replaceChildren(metric("Within budget",fmt(b.count),"Matches all active filters","✓"),metric("Median asking price",money(b.median),"Shortlist median","€"),metric("Median mileage",b.mileage==null?"—":fmt(b.mileage)+" km","Known mileage","↗"));const valid=new Set(data.rows.map(x=>String(x["Listing ID"])));chosen=new Set([...chosen].filter(x=>valid.has(x)));}
    const titles={overview:"Vehicle inventory",brands:"Leading brand statistics",fuel:"Petrol and electric comparison",countries:"Country statistics",finder:"Budget shortlist",method:"Data completeness"};
    renderTable(data.rows,titles[page]||"Details",page==="finder"?"First "+fmt(data.rows.length)+" matching listings. Select up to three to compare.":page==="overview"?"First 100 matching listings. Export the full selection using the button above.":"Statistics calculated from the current selection.");
    renderComparison(data.rows);status(data.kpis.listings===0?"No listings match. Adjust or reset your filters.":"");
  }catch(e){if(id===requestID)status(e.message,true);}finally{if(id===requestID)$("apply").disabled=false;}
}
function nav(p){page=p;chosen.clear();$("page-title").textContent=pages[p][0];$("crumb").textContent=pages[p][0];$("page-desc").textContent=pages[p][1];document.querySelectorAll("#nav button").forEach(b=>{const active=b.dataset.page===p;b.classList.toggle("active",active);b.setAttribute("aria-current",active?"page":"false");});$("finder-controls").hidden=p!=="finder";$("methods").hidden=p!=="method";refresh();}
$("nav").addEventListener("click",e=>{const b=e.target.closest("button[data-page]");if(b&&meta)nav(b.dataset.page);});
$("apply").addEventListener("click",()=>{document.querySelectorAll(".multi[open]").forEach(x=>x.open=false);chosen.clear();refresh();});
$("reset").addEventListener("click",()=>{if(!meta)return;chosen.clear();initFilters();$("budget").value=50000;$("sort").selectedIndex=0;refresh();});
$("view-comparison").addEventListener("click",()=> $("comparison").scrollIntoView({behavior:"smooth",block:"start"}));
$("find").addEventListener("click",()=>{chosen.clear();refresh();});
$("export").addEventListener("click",async()=>{try{const r=await fetch("/api/export",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload())});if(!r.ok)throw new Error((await r.json()).error);const blob=await r.blob(),url=URL.createObjectURL(blob),a=el("a");a.href=url;a.download=page==="finder"?"budget_shortlist.csv":"filtered_listings.csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),3000);}catch(e){status(e.message,true);}});
document.addEventListener("click",e=>{if(!e.target.closest(".multi"))document.querySelectorAll(".multi[open]").forEach(x=>x.open=false);});
(async()=>{try{const r=await fetch("/api/options");meta=await r.json();if(!r.ok)throw new Error(meta.error);initFilters();nav("overview");}catch(e){status("Unable to load the dataset: "+e.message,true);}})();
