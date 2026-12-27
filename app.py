import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Zippto Night Owl — Unit Economics & Experiment Readout",
    page_icon="🦉",
    layout="wide",
)

st.markdown(
    """
    <div style="background-color:#1B2A4A;padding:16px 24px;border-radius:8px;margin-bottom:18px;">
        <h2 style="color:white;margin:0;font-size:24px;">🦉 Zippto Night Owl — Unit Economics & Experiment Readout</h2>
        <p style="color:#CBD5E1;margin:4px 0 0 0;font-size:13px;">16-Week Operations, Contribution Margin & Free-Delivery A/B Test Analysis</p>
    </div>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    orders = pd.read_csv("fact_orders.csv", dtype={"order_id": str})
    stores = pd.read_csv("dim_stores.csv")
    exp = pd.read_csv("dim_experiment.csv")
    orders["order_date_dt"] = pd.to_datetime(orders["order_date"])
    return orders, stores, exp


orders, stores, exp = load_data()

# ==========================================
# SIDEBAR FILTERS (Matches Power BI Slicers)
# ==========================================
st.sidebar.header("Dashboard Filters")
sel_cities = st.sidebar.multiselect(
    "City", sorted(orders["city_clean"].dropna().unique()), default=[]
)
sel_bands = st.sidebar.multiselect(
    "Hour Band", sorted(orders["hour_band"].dropna().unique()), default=[]
)
sel_weeks = st.sidebar.multiselect(
    "Week", sorted(orders["week_label"].dropna().unique()), default=[]
)
sel_exp = st.sidebar.multiselect(
    "Experiment Group",
    sorted(orders["experiment_group"].dropna().unique()),
    default=[],
)

df = orders.copy()
st_df = stores.copy()
if sel_cities:
    df = df[df["city_clean"].isin(sel_cities)]
    st_df = st_df[st_df["city_clean"].isin(sel_cities)]
if sel_bands:
    df = df[df["hour_band"].isin(sel_bands)]
if sel_weeks:
    df = df[df["week_label"].isin(sel_weeks)]
if sel_exp:
    df = df[df["experiment_group"].isin(sel_exp)]

# Helper: Calculate Fixed Night Store Cost (₹2,300/night per night-enabled store)
launch_date = pd.to_datetime("2026-09-28")
if sel_weeks:
    active_nights = df[df["order_date_dt"] >= launch_date]["order_date_dt"].nunique()
else:
    max_dt = orders["order_date_dt"].max()
    active_nights = max(0, (max_dt - launch_date).days + 1) if pd.notna(max_dt) else 0

night_stores_cnt = st_df[st_df["night_enabled"] == True]["store_id"].nunique()
fixed_night_cost = 0.0 if sel_bands == ["Day"] else (night_stores_cnt * active_nights * 2300.0)

tab1, tab2 = st.tabs(
    ["📊 Executive Overview & Unit Economics", "🧪 Free-Delivery Experiment (M4)"]
)

# ==========================================
# TAB 1: EXECUTIVE OVERVIEW (Page 1 Mirror)
# ==========================================
with tab1:
    total_orders = len(df)
    net_gmv = df["net_gmv"].sum()
    aov = df["gmv"].mean() if total_orders > 0 else 0.0
    total_cm = df["cm_variable"].sum() - fixed_night_cost
    cm_per_order = (total_cm / total_orders) if total_orders > 0 else 0.0
    cust_orders = df.groupby("customer_id")["order_id"].count()
    repeat_rate = ((cust_orders >= 2).mean() * 100) if len(cust_orders) > 0 else 0.0
    on_time_pct = (df["is_on_time"].mean() * 100) if total_orders > 0 else 0.0

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("Total Orders", f"{total_orders:,}")
    k2.metric("Total Net GMV", f"₹{net_gmv:,.0f}")
    k3.metric("AOV", f"₹{aov:,.2f}")
    k4.metric("CM per Order", f"₹{cm_per_order:,.2f}")
    k5.metric("Repeat Rate", f"{repeat_rate:.2f}%")
    k6.metric("On-Time %", f"{on_time_pct:.2f}%")

    st.divider()
    c_left, c_right = st.columns(2)

    with c_left:
        st.subheader("CM per Order by City & Hour Band")
        city_hb = (
            df.groupby(["city_clean", "hour_band"])
            .agg(orders=("order_id", "count"), cm_var=("cm_variable", "sum"))
            .reset_index()
        )
        city_store_map = (
            stores[stores["night_enabled"] == True]
            .groupby("city_clean")["store_id"]
            .nunique()
            .to_dict()
        )
        city_hb["fixed_cost"] = city_hb.apply(
            lambda r: (city_store_map.get(r["city_clean"], 0) * active_nights * 2300.0)
            if r["hour_band"] == "Night"
            else 0.0,
            axis=1,
        )
        city_hb["cm_per_order"] = (city_hb["cm_var"] - city_hb["fixed_cost"]) / city_hb["orders"]

        fig_city = px.bar(
            city_hb,
            x="cm_per_order",
            y="city_clean",
            color="hour_band",
            barmode="group",
            orientation="h",
            text=city_hb["cm_per_order"].map(lambda x: f"₹{x:.2f}"),
            color_discrete_map={"Day": "#00A88F", "Night": "#E65550"},
            labels={
                "cm_per_order": "CM per Order (₹)",
                "city_clean": "City",
                "hour_band": "Hour Band",
            },
        )
        fig_city.update_traces(textposition="outside")
        fig_city.update_layout(height=360, margin=dict(l=10, r=30, t=20, b=20))
        st.plotly_chart(fig_city, use_container_width=True)

    with c_right:
        st.subheader("Weekly Orders & CM per Order (W01–W16)")
        wk = (
            df.groupby(["week_num", "week_label"])
            .agg(
                orders=("order_id", "count"),
                cm_var=("cm_variable", "sum"),
                post_days=("order_date_dt", lambda s: s[s >= launch_date].nunique()),
            )
            .reset_index()
            .sort_values("week_num")
        )
        wk["fixed_cost"] = wk["post_days"].apply(
            lambda d: 0.0 if sel_bands == ["Day"] else (night_stores_cnt * d * 2300.0)
        )
        wk["cm_per_order"] = (wk["cm_var"] - wk["fixed_cost"]) / wk["orders"]

        fig_wk = go.Figure()
        fig_wk.add_bar(
            x=wk["week_label"],
            y=wk["orders"],
            name="Total Orders",
            marker_color="#1B2A4A",
        )
        fig_wk.add_trace(
            go.Scatter(
                x=wk["week_label"],
                y=wk["cm_per_order"],
                name="CM per Order (₹)",
                yaxis="y2",
                mode="lines+markers",
                line=dict(color="#00A88F", width=3),
            )
        )
        fig_wk.update_layout(
            height=360,
            margin=dict(l=10, r=10, t=20, b=20),
            yaxis=dict(title="Total Orders"),
            yaxis2=dict(
                title="CM per Order (₹)", overlaying="y", side="right", showgrid=False
            ),
            legend=dict(orientation="h", y=1.12),
        )
        st.plotly_chart(fig_wk, use_container_width=True)

    st.subheader("Operations & Margin Drill-Down (City → Store → Hour)")
    drill_level = st.radio(
        "Select Aggregation Level:",
        ["City", "City + Store", "City + Store + Hour"],
        horizontal=True,
    )
    group_cols = (
        ["city_clean"]
        if drill_level == "City"
        else (
            ["city_clean", "store_id"]
            if drill_level == "City + Store"
            else ["city_clean", "store_id", "hour_ist"]
        )
    )

    drill_df = (
        df.groupby(group_cols)
        .agg(
            Orders=("order_id", "count"),
            Net_GMV=("net_gmv", "sum"),
            AOV=("gmv", "mean"),
            Variable_CM=("cm_variable", "sum"),
            On_Time_Pct=("is_on_time", lambda s: s.mean() * 100),
        )
        .reset_index()
    )
    drill_df["Net_GMV"] = drill_df["Net_GMV"].round(2)
    drill_df["AOV"] = drill_df["AOV"].round(2)
    drill_df["Variable_CM"] = drill_df["Variable_CM"].round(2)
    drill_df["On_Time_Pct"] = drill_df["On_Time_Pct"].round(2)
    st.dataframe(drill_df, use_container_width=True, hide_index=True)

# ==========================================
# TAB 2: EXPERIMENT READOUT (Page 2 Mirror)
# ==========================================
with tab2:
    night_exp_orders = orders[
        (orders["since_launch"] == True)
        & (orders["hour_band"] == "Night")
        & (orders["experiment_group"].isin(["free_delivery", "control"]))
    ].copy()
    exp_users = exp[
        exp["experiment_group"].isin(["free_delivery", "control"])
    ].copy()

    if sel_cities:
        night_exp_orders = night_exp_orders[
            night_exp_orders["city_clean"].isin(sel_cities)
        ]
        exp_users = exp_users[exp_users["city_clean"].isin(sel_cities)]

    arm_users = exp_users.groupby("experiment_group")["customer_id"].nunique()
    arm_orders = night_exp_orders.groupby("experiment_group").agg(
        night_orders=("order_id", "count"),
        aov=("gmv", "mean"),
        var_cm_per_order=("cm_variable", "mean"),
    )
    arm_summary = arm_orders.join(arm_users.rename("assigned_users"))
    arm_summary["orders_per_user"] = (
        arm_summary["night_orders"] / arm_summary["assigned_users"]
    )

    fd_opu = arm_summary.loc["free_delivery", "orders_per_user"]
    ct_opu = arm_summary.loc["control", "orders_per_user"]
    lift_pct = ((fd_opu - ct_opu) / ct_opu) * 100 if ct_opu > 0 else 0.0

    e1, e2, e3, e4 = st.columns(4)
    e1.metric("Free Delivery Orders / User", f"{fd_opu:.4f}")
    e2.metric("Control Orders / User", f"{ct_opu:.4f}")
    e3.metric("Order Lift (%)", f"+{lift_pct:.2f}%")
    e4.metric(
        "Free Delivery Variable CM / Order",
        f"₹{arm_summary.loc['free_delivery', 'var_cm_per_order']:.2f}",
    )

    st.divider()
    ec1, ec2 = st.columns(2)

    with ec1:
        st.subheader("Night Economics: Free Delivery vs. Control")
        comp_df = arm_summary.reset_index().melt(
            id_vars="experiment_group",
            value_vars=["aov", "var_cm_per_order"],
            var_name="Metric",
            value_name="INR",
        )
        comp_df["Metric"] = comp_df["Metric"].map(
            {"aov": "AOV (₹)", "var_cm_per_order": "Variable CM / Order (₹)"}
        )
        fig_exp_bar = px.bar(
            comp_df,
            x="experiment_group",
            y="INR",
            color="Metric",
            barmode="group",
            text=comp_df["INR"].map(lambda x: f"₹{x:.2f}"),
            color_discrete_map={
                "AOV (₹)": "#00A88F",
                "Variable CM / Order (₹)": "#E65550",
            },
        )
        fig_exp_bar.update_traces(textposition="outside")
        fig_exp_bar.update_layout(height=360, margin=dict(l=10, r=10, t=20, b=20))
        st.plotly_chart(fig_exp_bar, use_container_width=True)

    with ec2:
        st.subheader("Weekly Night Orders per User (Novelty Effect Check)")
        wk_exp = (
            night_exp_orders.groupby(["week_num", "week_label", "experiment_group"])["order_id"]
            .count()
            .reset_index()
            .rename(columns={"order_id": "orders"})
        )
        wk_exp["assigned_users"] = wk_exp["experiment_group"].map(arm_users)
        wk_exp["orders_per_user"] = wk_exp["orders"] / wk_exp["assigned_users"]

        fig_nov = px.line(
            wk_exp.sort_values("week_num"),
            x="week_label",
            y="orders_per_user",
            color="experiment_group",
            markers=True,
            color_discrete_map={"free_delivery": "#00A88F", "control": "#E65550"},
            labels={
                "week_label": "Week",
                "orders_per_user": "Night Orders / Assigned User",
                "experiment_group": "Group",
            },
        )
        fig_nov.update_layout(height=360, margin=dict(l=10, r=10, t=20, b=20))
        st.plotly_chart(fig_nov, use_container_width=True)
