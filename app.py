import streamlit as st
from data import SNAPSHOT, load_ipos
from ipo_api import load_live_data, normalize
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(page_title="IPO Analyzer · Mainboard", layout="wide")
st.html("""
<style>
.stMainBlockContainer {max-width:1190px;padding:3.4rem 4% 2rem}
.brand,.line,.company {display:flex;align-items:center;gap:12px}
.brand {font-weight:750;font-size:21px;letter-spacing:-.6px;margin-bottom:22px}
.logo,.initial {display:grid;place-items:center;border-radius:11px;width:42px;height:42px;font-weight:750}
.logo {background:#095d54;color:white;display:flex;align-items:end;justify-content:center;gap:3px;padding:11px}
.logo i {background:#c6ffae;width:4px;border-radius:2px}
.tag {margin-left:auto;color:#8a5314;background:#fff1d6;border-radius:20px;font-size:13px;padding:6px 12px;letter-spacing:0}
.hero {background:linear-gradient(110deg,#073c3c,#106658);color:white;border-radius:20px;padding:28px 32px}
.eyebrow {font-size:12px;font-weight:700;letter-spacing:1.8px;color:#bbefd4}
.title {font-size:clamp(26px,4vw,38px);font-weight:700;letter-spacing:-1.2px;margin:5px 0}
.line {flex-wrap:wrap;justify-content:space-between;font-size:14px;color:#dcf3ec}
.stats {display:grid;grid-template-columns:repeat(4,1fr);gap:15px;margin-top:22px;border-top:1px solid #ffffff40;padding-top:16px}
.stats b {display:block;font-size:25px;line-height:1.4}
.stats span {color:#c5e4db;font-size:14px}
.initial {background:#ddf4ec;color:#086052}
.company {font-size:20px;font-weight:700;letter-spacing:-.4px}
.company small {display:block;font-size:13px;font-weight:400;letter-spacing:0;opacity:.75}
.facts {display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin:18px 0 6px}
.facts small {opacity:.8;display:block;margin-bottom:5px}
.facts b {font-size:17px}
@media(max-width:660px){.stats,.facts{grid-template-columns:1fr 1fr}.hero{padding:19px}.brand{font-size:18px}}
</style>
""")
live, warning = load_live_data()
ipos = [normalize(item) for item in live["data"]] if live else load_ipos()
is_live = live is not None
if warning:
    st.warning(warning)
states = ["Open", "Upcoming", "Closed", "Listed"]
counts = {s: sum(i["status"] == s for i in ipos) for s in states}
stats = "".join(f"<div><span>{s}</span><b>{n:02}</b></div>" for s,n in counts.items())
updated = (datetime.fromisoformat(live["fetched_at"]).astimezone(ZoneInfo("Asia/Kolkata")).strftime("%d %b %Y · %I:%M %p IST") if is_live else f"{SNAPSHOT:%d %b %Y} · 2:00 PM IST")
source_label = "Live data" if is_live else "Sample data"
source_text = "IPO data by IPO Guru" if is_live else "Fictional companies and figures · No live feed"
st.html(f"""
<div class="brand"><div class="logo"><i style="height:40%"></i><i style="height:70%"></i><i style="height:100%"></i></div>
IPO Analyzer<span class="tag">{source_label}</span></div>
<div class="hero"><div class="eyebrow">INDIA &nbsp; / &nbsp; MAINBOARD</div>
<div class="title">IPO watchlist</div>
<div class="line"><span>{source_text}</span>
<span>Last loaded &nbsp; {updated}</span></div>
<div class="stats">{stats}</div></div>""")
if is_live:
    st.caption("[IPO data by IPO Guru](https://www.ipoguru.in/) · Updates on the first visit after 10:00 AM and 2:00 PM IST. Category subscription requires a higher API plan.")
categories = ["QIB", "NII", "Retail", "Total"]


def multiple(value):
    return "—" if value is None else f"{value:.2f}×"

def date_text(value):
    if value is None:
        return "TBA"
    if hasattr(value, "strftime"):
        return value.strftime("%d %b %Y")
    try:
        return datetime.fromisoformat(value).strftime("%d %b %Y")
    except (ValueError, TypeError):
        return str(value)

def rupees(value):
    return "—" if value is None else f"₹{value:,.0f}"

def investment(i, price):
    return rupees(price * i["lot"]) if price is not None and i["lot"] else "—"


def row(i):
    band = f"{rupees(i['low'])}–{rupees(i['high'])}" if i["low"] is not None and i["high"] is not None else "—"
    return {"Company": i["name"], "Bidding window": f"{date_text(i['opening'])}–{date_text(i['closing'])}",
            "Price band": band, "Lot": i["lot"],
            "Min. bid": investment(i, i["high"]), "Issue (₹ cr)": i["size"],
            **dict(zip(categories, map(multiple, i["subs"])))}


for tab, state in zip(st.tabs(states), states):
    with tab:
        group = [i for i in ipos if i["status"] == state]
        if not group:
            st.info("No issues in this category.")
            continue
        st.caption("Select a company row to see its details. Swipe horizontally for subscription figures on small screens.")
        event = st.dataframe([row(i) for i in group], hide_index=True, width="stretch",
                             on_select="rerun", selection_mode="single-row", key=state,
                             column_config={"Company": st.column_config.TextColumn(pinned=True)})
        i = group[event.selection.rows[0] if event.selection.rows else 0]
        with st.container(border=True):
            initials = "".join(w[0] for w in i["name"].split()[:2])
            facts = {"Opens": date_text(i["opening"]), "Closes": date_text(i["closing"]),
                     "Listing date": date_text(i["listed"]), "Issue size": f"{rupees(i['size'])} cr" if i["size"] is not None else "—",
                     "Price band": row(i)["Price band"], "Lot size": f"{i['lot']} shares" if i["lot"] else "—",
                     "One lot at floor": investment(i, i["low"]), "One lot at cap": row(i)["Min. bid"]}
            cells = "".join(f"<div><small>{k}</small><b>{v}</b></div>" for k,v in facts.items())
            st.html(f"""<div class="company"><div class="initial">{initials}</div>
            <div>{i['name']}<small>{i['sector']} · Mainboard · {state}</small></div></div>
            <div class="facts">{cells}</div>""")
            st.divider()
            st.markdown("**Subscription by category**")
            if all(v is None for v in i["subs"]):
                st.caption("Subscription figures are not available for this issue.")
            else:
                peak = max(1, *(v or 0 for v in i["subs"]))
                for col, label, value in zip(st.columns(4), categories, i["subs"]):
                    col.markdown(f"{label}　**{multiple(value)}**")
                    if value is not None:
                        col.progress(value / peak)
                st.caption("Bars compare subscription multiples with the highest figure shown. Total is the overall subscription.")
            if is_live and i.get("url"):
                st.markdown(f"[View issue at IPO Guru]({i['url']})")
st.caption("Min. bid assumes one lot at the upper price band. " + ("[Data by IPO Guru](https://www.ipoguru.in/)." if is_live else "All figures are illustrative."))
