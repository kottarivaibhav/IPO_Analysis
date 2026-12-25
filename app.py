import streamlit as st
from data import SNAPSHOT, load_ipos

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
ipos = load_ipos()
states = ["Open", "Upcoming", "Closed", "Listed"]
counts = {s: sum(i["status"] == s for i in ipos) for s in states}
stats = "".join(f"<div><span>{s}</span><b>{n:02}</b></div>" for s,n in counts.items())
st.html(f"""
<div class="brand"><div class="logo"><i style="height:40%"></i><i style="height:70%"></i><i style="height:100%"></i></div>
IPO Analyzer<span class="tag">Sample data</span></div>
<div class="hero"><div class="eyebrow">INDIA &nbsp; / &nbsp; MAINBOARD</div>
<div class="title">IPO watchlist</div>
<div class="line"><span>Fictional companies and figures · No live feed</span>
<span>Sample snapshot &nbsp; {SNAPSHOT:%d %b %Y} · 2:00 PM IST</span></div>
<div class="stats">{stats}</div></div>""")
categories = ["QIB", "NII", "Retail", "Total"]


def multiple(value):
    return "—" if value is None else f"{value:.2f}×"


def row(i):
    return {"Company": i["name"], "Bidding window": f"{i['opening']:%d}–{i['closing']:%d %b}",
            "Price band": f"₹{i['low']:,}–{i['high']:,}", "Lot": i["lot"],
            "Min. bid": f"₹{i['high']*i['lot']:,}", "Issue (₹ cr)": i["size"],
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
            facts = {"Opens": i["opening"].strftime("%d %b %Y"), "Closes": i["closing"].strftime("%d %b %Y"),
                     "Listing date": i["listed"].strftime("%d %b %Y"), "Issue size": f"₹{i['size']:,} cr",
                     "Price band": row(i)["Price band"], "Lot size": f"{i['lot']} shares",
                     "One lot at floor": f"₹{i['low']*i['lot']:,}", "One lot at cap": row(i)["Min. bid"]}
            cells = "".join(f"<div><small>{k}</small><b>{v}</b></div>" for k,v in facts.items())
            st.html(f"""<div class="company"><div class="initial">{initials}</div>
            <div>{i['name']}<small>{i['sector']} · Mainboard · {state}</small></div></div>
            <div class="facts">{cells}</div>""")
            st.divider()
            st.markdown("**Subscription by category**")
            if all(v is None for v in i["subs"]):
                st.caption("Bidding has not opened yet.")
            else:
                peak = max(1, *(v or 0 for v in i["subs"]))
                for col, label, value in zip(st.columns(4), categories, i["subs"]):
                    col.markdown(f"{label}　**{multiple(value)}**")
                    if value is not None:
                        col.progress(value / peak)
                st.caption("Bars compare subscription multiples with the highest figure shown. Total is the overall subscription.")
st.caption("Min. bid assumes one lot at the upper price band. All figures are illustrative. Planned data provider: [IPO Guru](https://www.ipoguru.in/).")
