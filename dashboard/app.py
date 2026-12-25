"""Zippto Night Owl dashboard (Streamlit). Data: data/clean/dashboard_orders.parquet (built by sql/05_dashboard_export.sql)."""
import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "clean")


@st.cache_data
def load():
    d = pd.read_parquet(os.path.join(DATA, "dashboard_orders.parquet"))
    users = pd.read_csv(os.path.join(DATA, "dashboard_exp_users.csv"))
    d["order_date"] = pd.to_datetime(d["order_date"])
    d["cm"] = d.net_rev - d.rider_cost - d.packaging - d.store_cost   # contribution margin per order (Rs)
    d["net_gmv"] = d.gmv + d.refund_gmv                               # refund_gmv is negative
    return d, users


df, users = load()
BAND_ORDER = ["Night (00-04)", "Day (06-22)", "Late (22-24)"]
GROUP_LABEL = {"control": "Control", "free_delivery": "Free delivery"}

# ---------------- sidebar filters ----------------
st.sidebar.header("Filters")
cities = st.sidebar.multiselect("City", sorted(df.city.unique()), default=sorted(df.city.unique()))
bands = st.sidebar.multiselect("Hour band", BAND_ORDER, default=BAND_ORDER)
w_lo, w_hi = st.sidebar.slider("Week since launch (1 = 28 Sep)", 1, 8, (1, 8))
groups = st.sidebar.multiselect("Experiment group", list(GROUP_LABEL), default=list(GROUP_LABEL),
                                format_func=GROUP_LABEL.get)
st.sidebar.caption("All figures: cleaned, delivered orders since launch (28 Sep 2026, IST). "
                   "Night = 00:00-04:00 IST. Margin = 22% x (GMV - discount) + delivery fee - rider - packaging - night store cost.")

f = df[df.city.isin(cities) & df.hour_band.isin(bands) & df.week.between(w_lo, w_hi) & df.experiment_group.isin(groups)]


def kpis(x: pd.DataFrame) -> dict:
    if len(x) == 0:
        return dict(orders=0, gmv=0.0, aov=float("nan"), cm=float("nan"), repeat=float("nan"), ontime=float("nan"))
    per_cust = x.groupby("customer_id").size()
    return dict(orders=len(x), gmv=x.gmv.sum(), aov=x.gmv.mean(), cm=x.cm.sum() / len(x),
                repeat=100 * (per_cust >= 2).mean(), ontime=100 * x.on_time.mean())


if f.empty:
    st.warning("No orders match these filters.")
    st.stop()

st.title("Zippto Night Owl: are late-night orders making or losing money?")
k = kpis(f)
c = st.columns(6)
c[0].metric("Orders", f"{k['orders']:,}")
c[1].metric("GMV (Rs)", f"{k['gmv']/1e6:,.2f} M")
c[2].metric("AOV (Rs)", f"{k['aov']:,.2f}")
c[3].metric("Margin / order (Rs)", f"{k['cm']:,.2f}")
c[4].metric("Repeat rate", f"{k['repeat']:.1f}%")
c[5].metric("On-time", f"{k['ontime']:.1f}%")
st.caption("Repeat rate = share of customers in the current selection with 2+ orders in it "
           "(with only the Night band selected this is the night repeat rate, Q8).")

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Drill-down", "Experiment", "Night vs day"])

# ---------------- Overview ----------------
with tab1:
    wk = f.groupby(["week", "band"]).agg(orders=("order_id", "size"), cm=("cm", "sum"), gmv=("gmv", "sum")).reset_index()
    wk["cm_per_order"] = wk.cm / wk.orders
    l, r = st.columns(2)
    l.plotly_chart(px.line(wk, x="week", y="orders", color="band", markers=True, title="Orders by week"), width="stretch")
    r.plotly_chart(px.line(wk, x="week", y="cm_per_order", color="band", markers=True, title="Margin per order by week (Rs)"), width="stretch")
    hr = f.groupby("hour").agg(orders=("order_id", "size"), cm=("cm", "mean")).reset_index()
    l, r = st.columns(2)
    l.plotly_chart(px.bar(hr, x="hour", y="orders", title="Orders by hour (IST)"), width="stretch")
    r.plotly_chart(px.bar(hr, x="hour", y="cm", title="Margin per order by hour (Rs)"), width="stretch")

# ---------------- Drill-down ----------------
with tab2:
    st.subheader("City x hour band")
    rows = []
    for (city, band), g in f.groupby(["city", "hour_band"]):
        rows.append(dict(city=city, hour_band=band, **kpis(g)))
    tbl = pd.DataFrame(rows).round(2)
    st.dataframe(tbl, width="stretch", hide_index=True)
    st.subheader("Drill into a city")
    city = st.selectbox("City", sorted(f.city.unique()))
    fc = f[f.city == city]
    l, r = st.columns(2)
    hrs = fc.groupby("hour").agg(orders=("order_id", "size"), margin_per_order=("cm", "mean"), aov=("gmv", "mean")).round(2).reset_index()
    l.markdown(f"**{city}: by hour**"); l.dataframe(hrs, width="stretch", hide_index=True)
    sto = fc.groupby("store_id").agg(orders=("order_id", "size"), gmv=("gmv", "sum"), margin_per_order=("cm", "mean"),
                                    on_time_pct=("on_time", lambda s: 100 * s.mean())).round(2).reset_index()
    r.markdown(f"**{city}: by store**"); r.dataframe(sto, width="stretch", hide_index=True)
    st.markdown(f"**{city}: daily margin per order**")
    day = fc.groupby(["order_date", "band"]).agg(cm=("cm", "mean")).reset_index()
    st.plotly_chart(px.line(day, x="order_date", y="cm", color="band"), width="stretch")

# ---------------- Experiment ----------------
with tab3:
    st.caption("Free delivery waives the Rs 25 night delivery fee. Uses the city, hour band and week filters; both groups always shown.")
    fe = df[df.city.isin(cities) & df.hour_band.isin(bands) & df.week.between(w_lo, w_hi)]
    n_users = users[users.city.isin(cities)].groupby("experiment_group").users.sum()
    out = []
    for g in ["control", "free_delivery"]:
        x = fe[fe.experiment_group == g]
        nn = x[x.is_night]
        out.append(dict(group=GROUP_LABEL[g], assigned_users=int(n_users[g]), night_orders=len(nn),
                        night_orders_per_user=len(nn) / n_users[g], night_buyers_pct=100 * nn.customer_id.nunique() / n_users[g],
                        night_aov=nn.gmv.mean(), night_margin_per_order=nn.cm.mean() if len(nn) else float("nan")))
    st.dataframe(pd.DataFrame(out).round(3), width="stretch", hide_index=True)
    wk_rows = []
    for w in range(w_lo, w_hi + 1):
        r_ = {"week": w}
        for g in ["control", "free_delivery"]:
            r_[g] = len(fe[(fe.experiment_group == g) & fe.is_night & (fe.week == w)]) / n_users[g]
        r_["lift_pct"] = 100 * (r_["free_delivery"] / r_["control"] - 1) if r_["control"] else float("nan")
        wk_rows.append(r_)
    wkdf = pd.DataFrame(wk_rows)
    if wkdf[["control", "free_delivery"]].sum().sum() > 0:
        l, r = st.columns(2)
        l.plotly_chart(px.line(wkdf, x="week", y=["control", "free_delivery"], markers=True,
                               title="Night orders per assigned user, by week"), width="stretch")
        r.plotly_chart(px.bar(wkdf, x="week", y="lift_pct", title="Lift vs control (%): fades toward zero (novelty effect)"),
                       width="stretch")
    else:
        st.info("Select the Night band to see night-order experiment metrics.")

# ---------------- Night vs day ----------------
with tab4:
    st.caption("Uses the city, week and experiment filters; the hour-band filter is ignored so night and day can be compared.")
    fb = df[df.city.isin(cities) & df.week.between(w_lo, w_hi) & df.experiment_group.isin(groups)]
    rows = [dict(band=b, **kpis(fb[fb.band == b])) for b in ["night", "day"]]
    cmp_ = pd.DataFrame(rows).round(2)
    st.dataframe(cmp_, width="stretch", hide_index=True)
    wf = []
    for b in ["night", "day"]:
        x = fb[fb.band == b]
        if len(x):
            n = len(x)
            wf.append(dict(band=b, GMV=x.gmv.sum() / n, Discount=-x.discount.sum() / n,
                           GoodsCost=-(0.78 * (x.gmv - x.discount)).sum() / n, DeliveryFee=x.delivery_fee.sum() / n,
                           Rider=-x.rider_cost.sum() / n, Packaging=-x.packaging.sum() / n,
                           StoreCost=-x.store_cost.sum() / n, Margin=x.cm.sum() / n))
    st.markdown("**Rs per order: GMV to contribution margin**")
    st.dataframe(pd.DataFrame(wf).round(2), width="stretch", hide_index=True)
