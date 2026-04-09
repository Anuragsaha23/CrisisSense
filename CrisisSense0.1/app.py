import streamlit as st
import folium
from streamlit_folium import st_folium

from logic import (
    load_data,
    filter_data,
    compute_metrics,
    compute_city_comparison,
    compute_panic_score,
    CITY_COORDS,
    CITY_LIST,
)

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="CrisisSense | AI Crisis Monitor",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CSS ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
    background-color: #0a0c0f;
    color: #e2e8f0;
}
section[data-testid="stSidebar"] {
    background-color: #0f1318;
    border-right: 1px solid #1e2530;
}
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] p {
    font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase;
    color: #64748b; font-weight: 600;
}
section[data-testid="stSidebar"] .stSelectbox > div > div {
    background-color: #141920; border: 1px solid #1e2d3d;
    border-radius: 4px; color: #e2e8f0; font-size: 13px;
}
.header-bar {
    display: flex; align-items: center; justify-content: space-between;
    border-bottom: 1px solid #1e2530; padding-bottom: 14px; margin-bottom: 24px;
}
.header-brand { display: flex; align-items: baseline; gap: 10px; }
.header-logo  { font-size: 22px; font-weight: 700; color: #f1f5f9; letter-spacing: -0.5px; }
.header-dot   {
    width: 8px; height: 8px; background: #ef4444; border-radius: 50%;
    display: inline-block; margin-right: 6px; animation: blink 1.4s infinite;
}
@keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0.2; } }
.header-sub  { font-size: 11px; letter-spacing: 0.1em; text-transform: uppercase; color: #475569; font-weight: 500; }
.header-time { font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #475569; letter-spacing: 0.05em; }
.ticker-wrap {
    background-color: #0f1318; border: 1px solid #1e2530; border-radius: 4px;
    padding: 7px 14px; margin-bottom: 28px; overflow: hidden;
}
.ticker-inner { display: flex; gap: 32px; animation: scroll-ticker 30s linear infinite; white-space: nowrap; }
@keyframes scroll-ticker { from { transform: translateX(0); } to { transform: translateX(-50%); } }
.ticker-item { font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #94a3b8; letter-spacing: 0.04em; }
.ticker-item .tag-red    { color: #ef4444; font-weight: 600; }
.ticker-item .tag-yellow { color: #f59e0b; font-weight: 600; }
.ticker-item .tag-green  { color: #22c55e; font-weight: 600; }
.section-label {
    font-size: 10px; letter-spacing: 0.12em; text-transform: uppercase;
    color: #475569; font-weight: 600; margin-bottom: 12px;
    display: flex; align-items: center; gap: 8px;
}
.section-label::after { content: ''; flex: 1; height: 1px; background: #1e2530; }
.metric-card {
    background: #0f1318; border: 1px solid #1e2530; border-radius: 6px;
    padding: 18px 20px; position: relative; overflow: hidden;
}
.metric-card::before { content: ''; position: absolute; top: 0; left: 0; width: 3px; height: 100%; }
.metric-card.red::before    { background: #ef4444; }
.metric-card.yellow::before { background: #f59e0b; }
.metric-card.green::before  { background: #22c55e; }
.metric-card.blue::before   { background: #3b82f6; }
.metric-label { font-size: 10px; letter-spacing: 0.1em; text-transform: uppercase; color: #475569; font-weight: 600; margin-bottom: 8px; }
.metric-value { font-family: 'IBM Plex Mono', monospace; font-size: 28px; font-weight: 500; color: #f1f5f9; line-height: 1; }
.metric-value.red    { color: #ef4444; }
.metric-value.yellow { color: #f59e0b; }
.metric-value.green  { color: #22c55e; }
.metric-sub { font-size: 11px; color: #475569; margin-top: 6px; font-family: 'IBM Plex Mono', monospace; }
.status-badge {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 5px 12px; border-radius: 3px; font-size: 11px;
    font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase;
}
.status-badge.stable   { background: rgba(34,197,94,0.1);  color: #22c55e; border: 1px solid rgba(34,197,94,0.25); }
.status-badge.watch    { background: rgba(245,158,11,0.1); color: #f59e0b; border: 1px solid rgba(245,158,11,0.25); }
.status-badge.critical { background: rgba(239,68,68,0.1);  color: #ef4444; border: 1px solid rgba(239,68,68,0.25); }
.alert-box {
    background: #0f1318; border: 1px solid #1e2530;
    border-left: 3px solid #ef4444; border-radius: 4px; padding: 14px 18px;
}
.alert-box-label { font-size: 10px; letter-spacing: 0.1em; text-transform: uppercase; color: #ef4444; font-weight: 600; margin-bottom: 6px; }
.alert-box-text  { font-size: 13px; color: #cbd5e1; line-height: 1.5; }
.feed-item {
    border-bottom: 1px solid #1e2530; padding: 10px 0;
    font-size: 12px; color: #94a3b8; line-height: 1.5; display: flex; gap: 10px;
}
.feed-item::before { content: '▸'; color: #334155; flex-shrink: 0; }
.gauge-wrap  { margin-top: 8px; }
.gauge-track { background: #1e2530; border-radius: 2px; height: 4px; width: 100%; overflow: hidden; }
.gauge-fill  { height: 100%; border-radius: 2px; transition: width 0.6s ease; }
.gauge-fill.red    { background: #ef4444; }
.gauge-fill.yellow { background: #f59e0b; }
.gauge-fill.green  { background: #22c55e; }
.gauge-fill.blue   { background: #3b82f6; }
.gauge-labels {
    display: flex; justify-content: space-between; margin-top: 4px;
    font-family: 'IBM Plex Mono', monospace; font-size: 9px; color: #334155;
}
[data-testid="stDataFrame"] { border: 1px solid #1e2530 !important; border-radius: 6px; }
.stProgress > div > div > div > div { background: linear-gradient(90deg, #3b82f6, #6366f1); }
h1, h2, h3 { font-weight: 600; color: #f1f5f9; }
hr { border-color: #1e2530; }
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
panic_df, price_df = load_data()

# ---------------- HEADER ----------------
st.markdown("""
<div class="header-bar">
  <div class="header-brand">
    <span class="header-dot"></span>
    <span class="header-logo">CrisisSense</span>
    <span class="header-sub">AI Monitoring System</span>
  </div>
  <span class="header-time">LIVE · INDIA REGION · AUTO-REFRESH</span>
</div>
""", unsafe_allow_html=True)

# ---------------- TICKER ----------------
st.markdown("""
<div class="ticker-wrap">
  <div class="ticker-inner">
    <span class="ticker-item"><span class="tag-red">ALERT</span> Fuel prices rising · Delhi NCR</span>
    <span class="ticker-item"><span class="tag-yellow">WATCH</span> Panic buying detected · Mumbai</span>
    <span class="ticker-item"><span class="tag-green">STABLE</span> Supply normal · Kolkata</span>
    <span class="ticker-item"><span class="tag-yellow">WATCH</span> Demand spike · Cooking Oil · Jaipur</span>
    <span class="ticker-item"><span class="tag-red">ALERT</span> Fuel prices rising · Delhi NCR</span>
    <span class="ticker-item"><span class="tag-yellow">WATCH</span> Panic buying detected · Mumbai</span>
    <span class="ticker-item"><span class="tag-green">STABLE</span> Supply normal · Kolkata</span>
    <span class="ticker-item"><span class="tag-yellow">WATCH</span> Demand spike · Cooking Oil · Jaipur</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("""
    <div style="padding:8px 0 20px;border-bottom:1px solid #1e2530;margin-bottom:20px;">
        <div style="font-family:'IBM Plex Mono',monospace;font-size:13px;color:#f1f5f9;font-weight:600;">
            CRISIS<span style="color:#ef4444;">SENSE</span>
        </div>
        <div style="font-size:10px;color:#334155;letter-spacing:0.08em;text-transform:uppercase;margin-top:4px;">
            Control Panel
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<p style="font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:#475569;font-weight:600;margin-bottom:4px;">Commodity</p>', unsafe_allow_html=True)
    commodity = st.selectbox("", ["All", "Rice", "Fuel", "Cooking Oil", "Vegetables"], label_visibility="collapsed")

    st.markdown('<p style="font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:#475569;font-weight:600;margin-bottom:4px;margin-top:16px;">City</p>', unsafe_allow_html=True)
    city = st.selectbox("", CITY_LIST, label_visibility="collapsed")

    st.markdown("""
    <div style="margin-top:32px;border-top:1px solid #1e2530;padding-top:20px;">
        <div style="font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:#334155;font-weight:600;margin-bottom:10px;">Legend</div>
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
            <div style="width:8px;height:8px;background:#22c55e;border-radius:50%;"></div>
            <span style="font-size:11px;color:#64748b;">Stable · Index &lt;30</span>
        </div>
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
            <div style="width:8px;height:8px;background:#f59e0b;border-radius:50%;"></div>
            <span style="font-size:11px;color:#64748b;">Watch · Index 30–60</span>
        </div>
        <div style="display:flex;align-items:center;gap:8px;">
            <div style="width:8px;height:8px;background:#ef4444;border-radius:50%;"></div>
            <span style="font-size:11px;color:#64748b;">Critical · Index &gt;60</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ---------------- COMPUTE ----------------
filtered_panic, filtered_price = filter_data(panic_df, price_df, city, commodity)
m = compute_metrics(filtered_panic, filtered_price)

# ============================================================
# SECTION 1 — KEY METRICS
# ============================================================
st.markdown('<div class="section-label">Key Indicators</div>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    pi_color = "red" if m["panic_index"] >= 60 else "yellow" if m["panic_index"] >= 30 else "green"
    st.markdown(f"""
    <div class="metric-card {pi_color}">
        <div class="metric-label">Panic Index</div>
        <div class="metric-value {pi_color}">{m["panic_index"]}</div>
        <div class="gauge-wrap">
            <div class="gauge-track"><div class="gauge-fill {pi_color}" style="width:{m["panic_index"]}%"></div></div>
            <div class="gauge-labels"><span>0</span><span>50</span><span>100</span></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card blue">
        <div class="metric-label">Confidence</div>
        <div class="metric-value">{m["confidence"]}<span style="font-size:16px;color:#475569">%</span></div>
        <div class="gauge-wrap">
            <div class="gauge-track"><div class="gauge-fill blue" style="width:{m["confidence"]}%"></div></div>
            <div class="gauge-labels"><span>0</span><span>50</span><span>100</span></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card {m["pt_color"]}">
        <div class="metric-label">Panic Analysis</div>
        <div class="metric-value" style="font-size:15px;padding-top:6px;line-height:1.3;">{m["panic_type"]}</div>
        <div class="metric-sub" style="margin-top:10px;">Score · {round(m["panic_score"] * 100)}/100</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card {m["dec_color"]}">
        <div class="metric-label">Decision</div>
        <div class="metric-value {m["dec_color"]}" style="font-size:15px;padding-top:6px;line-height:1.3;">{m["decision"]}</div>
        <div class="metric-sub" style="margin-top:10px;">
            <span class="status-badge {m["status_cls"]}">{m["status_text"]}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# SECTION 2 — ALERT + PANIC vs REALITY
# ============================================================
col_left, col_right = st.columns([3, 2])

with col_left:
    st.markdown('<div class="section-label">Top Alert</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="alert-box">
        <div class="alert-box-label">⚠ Active Alert · {city}</div>
        <div class="alert-box-text">{m["top_alert"]}</div>
    </div>
    """, unsafe_allow_html=True)

with col_right:
    st.markdown('<div class="section-label">Panic vs Reality</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="metric-card {m["gap_color"]}" style="display:flex;gap:24px;align-items:center;">
        <div style="flex:1;text-align:center;">
            <div class="metric-label">Panic</div>
            <div class="metric-value red">{round(m["panic_score"] * 100)}</div>
        </div>
        <div style="color:#334155;font-size:20px;">vs</div>
        <div style="flex:1;text-align:center;">
            <div class="metric-label">Reality</div>
            <div class="metric-value green">{m["reality"]}</div>
        </div>
        <div style="flex:1;text-align:center;border-left:1px solid #1e2530;padding-left:16px;">
            <div class="metric-label">Gap</div>
            <div class="metric-value {m["gap_color"]}">{m["gap"]}</div>
            <div class="metric-sub">{m["gap_label"]}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# SECTION 3 — PRICE TREND + LIVE FEED
# ============================================================
st.markdown('<div class="section-label">Price Trend & Social Feed</div>', unsafe_allow_html=True)

col_chart, col_feed = st.columns([3, 2])

with col_chart:
    if commodity == "All":
        pivot_df = filtered_price.pivot_table(index="date", columns="commodity", values="price")
        st.line_chart(pivot_df, height=260)
    else:
        st.line_chart(filtered_price.set_index("date")["price"], height=260)

with col_feed:
    posts      = filtered_panic["headline"].sample(min(6, len(filtered_panic))).tolist()
    feed_items = "".join(f'<div class="feed-item">{post}</div>' for post in posts)
    st.markdown(f"""
    <div style="background:#0f1318;border:1px solid #1e2530;border-radius:6px;
                padding:16px;height:260px;overflow-y:auto;">
        <div style="font-size:10px;letter-spacing:.1em;text-transform:uppercase;
                    color:#475569;font-weight:600;margin-bottom:12px;">Live Social Feed</div>
        {feed_items}
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# SECTION 4 — MAP
# ============================================================
st.markdown('<div class="section-label">Crisis Heatmap · India Region</div>', unsafe_allow_html=True)

map_obj = folium.Map(location=[22.5, 80], zoom_start=5, tiles="CartoDB dark_matter")

for c, (lat, lon) in CITY_COORDS.items():
    subset  = panic_df[panic_df["location"] == c]
    score   = compute_panic_score(subset)
    p_index = int(score * 100)
    color   = "#22c55e" if p_index < 30 else "#f59e0b" if p_index < 60 else "#ef4444"

    folium.CircleMarker(
        location=[lat, lon],
        radius=5 + p_index * 0.08,
        color=color, fill=True, fill_color=color,
        fill_opacity=0.85, weight=1.5,
        popup=folium.Popup(
            f"<b style='font-family:monospace'>{c}</b><br>Panic Index: <b>{p_index}</b>",
            max_width=160
        )
    ).add_to(map_obj)

    folium.map.Marker(
        [lat + 0.6, lon],
        icon=folium.DivIcon(
            html=f'<div style="font-family:monospace;font-size:9px;color:{color};font-weight:700;white-space:nowrap;">{c}</div>',
            icon_size=(80, 12), icon_anchor=(0, 0)
        )
    ).add_to(map_obj)

st_folium(map_obj, width=None, height=460)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# SECTION 5 — CITY COMPARISON
# ============================================================
st.markdown('<div class="section-label">City Comparison</div>', unsafe_allow_html=True)

city_df  = compute_city_comparison(panic_df, price_df)
top_city = city_df.iloc[0]

col_tbl, col_bar = st.columns([2, 3])

with col_tbl:
    st.dataframe(city_df, use_container_width=True, hide_index=True, height=380)

with col_bar:
    st.bar_chart(city_df.set_index("City")[["Panic", "Reality"]], height=380)

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(f"""
<div style="background:rgba(239,68,68,0.07);border:1px solid rgba(239,68,68,0.25);
            border-left:3px solid #ef4444;border-radius:4px;padding:14px 20px;
            display:flex;align-items:center;justify-content:space-between;">
    <div>
        <div style="font-size:10px;letter-spacing:.1em;text-transform:uppercase;
                    color:#ef4444;font-weight:600;margin-bottom:4px;">Most Critical City</div>
        <div style="font-size:18px;font-weight:700;color:#f1f5f9;font-family:'IBM Plex Mono',monospace;">
            {top_city['City']}
        </div>
    </div>
    <div style="text-align:right;">
        <div style="font-family:'IBM Plex Mono',monospace;font-size:24px;color:#ef4444;font-weight:600;">
            {top_city['Panic']}<span style="font-size:13px;color:#475569;margin-left:4px;">/ 100</span>
        </div>
        <div style="font-size:11px;color:#475569;margin-top:2px;">Gap of {top_city['Gap']} · Likely exaggerated</div>
    </div>
</div>
""", unsafe_allow_html=True)