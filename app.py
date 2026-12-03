import altair as alt
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Churn Dashboard", page_icon="📉", layout="wide")

st.title("Otieno Wholesale Orders")

st.subheader("Upload your order file")

uploaded = st.file_uploader("Choose a CSV file", type=["csv"])

if uploaded is not None:
    df = pd.read_csv(uploaded, parse_dates=["order_date"])
else:
    st.info("No file uploaded. Showing analyzed orders below")
    df = pd.read_csv("data/clean/orders_clean.csv", parse_dates=["order_date"])

col1, col2 = st.columns(2)

with col1:
    start_date = st.date_input("From", df["order_date"].min())
with col2:
    end_date = st.date_input("To", df["order_date"].max())

counties = ["All"] + sorted(df["county"].unique().tolist())

selected_county = st.selectbox("Filter by county", counties)

if selected_county == "All":
    county_filtered = df
else:
    county_filtered = df[df["county"] == selected_county]
mask = (
    (county_filtered["order_date"] >= pd.Timestamp(start_date)) 
    & (county_filtered["order_date"] <= pd.Timestamp(end_date))
)

date_filtered = county_filtered[mask]

st.write(f"Orders between {start_date} and {end_date}: {len(date_filtered)} Rows")

date_filtered = date_filtered.assign(date=date_filtered["order_date"].dt.date)

st.dataframe(date_filtered)

st.download_button(
    "Download filtered data (CSV)",
    data=date_filtered.to_csv(index=False).encode("utf-8"),
    file_name="orders_filtered.csv",
    mime="text/csv",
)

df["month"] = df["order_date"].dt.strftime("%b")

monthly = df.pivot_table(index="customer", columns="month", values="revenue",
                         aggfunc="sum", fill_value=0)[["Aug", "Sep"]]

aug_total = monthly["Aug"].sum()

sep_total = monthly["Sep"].sum()

change = f"{(sep_total / aug_total - 1):+.1%}"

st.subheader("Monthly Revenue Change")

col1, col2, col3 = st.columns(3)

col1.metric("AUG Total", f"KES {aug_total}")

col2.metric("SEP Total", f"KES {sep_total}")

col3.metric("Percentage Change", f"{change}%")

df["order_date"] = pd.to_datetime(df["order_date"])

min_date = df["order_date"].min().date()

max_date = df["order_date"].max().date()

default_start = max(min_date, (df["order_date"].max() - pd.Timedelta(days=30)).date())

st.subheader("Filter with date_range slider")

date_range = st.slider(
    "Select date range",
    min_value=min_date,
    max_value=max_date,
    value=(default_start, max_date)

)

filtered = df[
    (df["order_date"] >= pd.to_datetime(date_range[0])) &
    (df["order_date"] <= pd.to_datetime(date_range[1]))
]

st.subheader("Showing Revenue Trend By County")

chart_date = filtered.copy()

chart_date = chart_date.sort_values("order_date")

chart_data = chart_date.pivot(
    index="order_no",
    columns="county",
    values="revenue",
).sort_index()

st.line_chart(chart_data)

orders_chart = filtered.groupby("county")["revenue"].sum().reset_index()
st.subheader("Revenue Trend")
st.bar_chart(orders_chart.set_index("county")["revenue"], horizontal=True)

# At_risk customers

agg = monthly.groupby("customer", as_index=False).agg({"Aug":"sum", "Sep":"sum"})

def status_row(r):
    if r["Aug"] > 0 and r["Sep"] == 0:
        return "Lapsed"
    if r["Aug"] > 0 and r["Sep"] < 0.5 * r["Aug"]:
        return "Declining"
    return "Active"

agg["status"] = agg.apply(status_row, axis=1)

at_risk = agg[agg["status"] != "Active"].copy()

risk_value = at_risk["Aug"].sum() - at_risk["Sep"].sum()

st.subheader(f"{len(at_risk)} customers at risk: KES {int(risk_value):,} of August revenue") 
st.write("Dark red = no September order. Light red = spend down by more than half.")

at_risk = at_risk.sort_values("Aug", ascending=False)

color_scale = alt.Scale(domain=["Lapsed","Declining"], range=["#8B0000","#F4AFAF"])

chart = alt.Chart(at_risk).mark_bar().encode( x=alt.X('Aug:Q', title='August revenue (KES)'), y=alt.Y('customer:N', sort=alt.EncodingSortField(field='Aug', order='descending'), title=None), color=alt.Color('status:N', scale=color_scale, legend=alt.Legend(title='Status')), tooltip=['customer','Aug','Sep','status'] ).properties(height=400)

st.altair_chart(chart, use_container_width=True)

# Growing customers

total = monthly.groupby("customer", as_index=False).agg({"Aug":"sum", "Sep":"sum"})

def growing_status(r):
    if r["Aug"] == 0 and r["Sep"] > 0:
        return "New"
    if r["Aug"] > 0 and r["Sep"] > 1.5 * r["Aug"]:
        return "Growing"
    return "Stable"
total["status"] = total.apply(growing_status, axis=1)

total["growth"] = total["Sep"] - total["Aug"]

growing = total[total["status"] != "Stable"].copy()

growing = growing.sort_values("growth", ascending=False)

growth_value = growing["growth"].sum()

st.subheader(f"{len(growing)} customers growing: +KES {growth_value:,.0f} vs August")

color_scale = alt.Scale(domain=["New", "Growing"], range=["#2E7D32", "#A5D6A7"])

chart_growing = (
    alt.Chart(growing).mark_bar()
    .encode(
        x=alt.X('growth:Q', title='Growth vs August (KES)'),
        y=alt.Y('customer:N',
                sort=alt.EncodingSortField(field='growth', order='descending'), 
                title=None),
            color=alt.Color('status:N', scale=color_scale, legend=alt.Legend(title='Status')),
            tooltip=['customer','Aug','Sep','growth', 'status']
    )
    .properties(height=400)
)

st.altair_chart(chart_growing, use_container_width=True)

# Risk by county

monthly = df.pivot_table(index="county", columns="month", values="revenue",
                         aggfunc="sum", fill_value=0)[["Aug", "Sep"]]

agg = monthly.groupby("county", as_index=False).agg({"Aug":"sum", "Sep":"sum"})
def status_row(r):
    if r["Aug"] > 0 and r["Sep"] == 0:
        return "Lapsed"
    if r["Aug"] > 0 and r["Sep"] < 0.5 * r["Aug"]:
        return "Declining"
    return "Active"

agg["status"] = agg.apply(status_row, axis=1)

color_scale = alt.Scale(domain=["Lapsed","Declining"], range=["#8B0000","#F4AFAF"])

at_risk = agg[agg["status"] != "Active"].copy()
at_risk["lost"] = at_risk["Aug"] - at_risk["Sep"]
at_risk = at_risk.sort_values("lost", ascending=False)

st.subheader(
    f"{len(at_risk)} counties at risk: KES {at_risk['lost'].sum():,.0f} "
    f"lost vs August"
)
st.write("Dark red = no September order. Light red = spend down by more than half.")

chart = (
    alt.Chart(at_risk).mark_bar()
    .encode(
        x=alt.X("lost:Q", title="Revenue lost, Aug to Sep (KES)"),
        y=alt.Y("county:N", sort=alt.EncodingSortField(field="lost", order="descending"), title=None),
        color=alt.Color("status:N", scale=color_scale, legend=alt.Legend(title="Status")),
        tooltip=["county", "Aug", "Sep", "lost", "status"],
    )
    .properties(height=400)
)
st.altair_chart(chart, use_container_width=True)
"""


Lapsed: ordered in August, no order in September.

Declining: ordered in both months, but September spend is less than half of August.


Growing: ordered in September, with order > 0 in August and September spend is more than 1.5 times August.

New: ordered in September, but no order in August.

Unknown county has been excluded from the county-risk analysis, but is included in the overall analysis.

Kiambu and Kericho have one customer each, who ordered in August but not September. They are the only counties with 100% revenue loss.

Two months of data cannot rule out seasonality, but the analysis shows that a few large accounts are masking the loss of revenue from many smaller accounts. 
The client should investigate the reasons for the decline in orders from these at-risk customers, and consider strategies to retain them.
"""