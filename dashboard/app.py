"""HR Management dashboard.

Run from the project root:
    streamlit run dashboard/app.py
"""

import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "hr_management.db"
ACTIONS_PATH = ROOT / "data" / "processed" / "compliance_action_report.csv"

# Reference palette (validated): one blue for single-series magnitude,
# fixed status colours for risk levels, never reused as series colours.
BLUE = "#257de0"
GRID = "#e7e7e7"
STATUS = {
    "Low": "#0aac23",
    "Medium": "#fbb315",
    "High": "#f18a59",
    "Critical": "#dc3c3d",
}
RISK_BAND_COLOURS = {"Low": STATUS["Low"], "Medium": STATUS["Medium"], "High": STATUS["Critical"]}
PRIORITY_ORDER = ["Critical", "High", "Medium", "Low"]
RISK_BAND_ORDER = ["High", "Medium", "Low"]


st.set_page_config(page_title="HR Management Dashboard", page_icon="🏨", layout="wide")


# --------------------------------------------------
# DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    with sqlite3.connect(DB_PATH) as conn:
        hotels = pd.read_sql_query("SELECT * FROM hotels", conn)
        employees = pd.read_sql_query(
            "SELECT EmployeeNumber, HotelID, Department, JobRole, Attrition, "
            "OverTime, MonthlyIncome, YearsAtCompany FROM employees",
            conn,
        )
        recruitment = pd.read_sql_query("SELECT * FROM recruitment", conn)
        training = pd.read_sql_query(
            "SELECT t.*, e.HotelID FROM training t "
            "JOIN employees e ON t.EmployeeNumber = e.EmployeeNumber",
            conn,
        )
        risk = pd.read_sql_query("SELECT * FROM attrition_risk", conn)

    actions = pd.read_csv(ACTIONS_PATH) if ACTIONS_PATH.exists() else None

    hotel_cols = ["HotelID", "HotelName", "Country", "Region"]
    employees = employees.merge(hotels[hotel_cols], on="HotelID")
    recruitment = recruitment.merge(hotels[hotel_cols], on="HotelID")
    training = training.merge(hotels[hotel_cols], on="HotelID")
    risk = risk.merge(hotels[hotel_cols], on="HotelID")

    recruitment["ApplicationDate"] = pd.to_datetime(recruitment["ApplicationDate"])
    training["Mandatory"] = training["Mandatory"].astype(bool)
    training["ComplianceRisk"] = training["ComplianceRisk"].astype(bool)

    return hotels, employees, recruitment, training, risk, actions


def style(fig, height=360, legend=False):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=8, b=8),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
        bargap=0.25,
        hoverlabel=dict(font_size=13),
    )
    fig.update_xaxes(showgrid=False, title=None)
    fig.update_yaxes(gridcolor=GRID, title=None)
    return fig


def hbar(df, x, y, hover_fmt, colour=BLUE, height=None):
    """Horizontal bar, sorted with the largest value on top."""
    df = df.sort_values(x)
    fig = px.bar(df, x=x, y=y, orientation="h", text=x)
    fig.update_traces(
        marker_color=colour,
        texttemplate=hover_fmt,
        textposition="outside",
        hovertemplate=f"%{{y}}<br>{hover_fmt}<extra></extra>",
        cliponaxis=False,
    )
    fig = style(fig, height=height or max(260, 28 * len(df) + 40))
    # Headroom so the outside value labels on the longest bars aren't clipped.
    fig.update_xaxes(showticklabels=False, gridcolor=GRID, range=[0, df[x].max() * 1.2])
    fig.update_yaxes(showgrid=False)
    return fig


if not DB_PATH.exists():
    st.error(
        "Database not found at `data/hr_management.db`. Run the pipeline first "
        "(see README), ending with `python src/create_database.py`."
    )
    st.stop()

hotels, employees, recruitment, training, risk, actions = load_data()


# --------------------------------------------------
# FILTERS
# --------------------------------------------------

st.sidebar.title("HR Management")
st.sidebar.caption("Fictional 15-hotel EMEA group")

regions = sorted(hotels["Region"].unique())
sel_regions = st.sidebar.multiselect("Region", regions, default=regions)
hotel_options = sorted(hotels.loc[hotels["Region"].isin(sel_regions), "HotelName"])
sel_hotels = st.sidebar.multiselect("Hotel", hotel_options, default=hotel_options)

if not sel_hotels:
    st.warning("Select at least one hotel.")
    st.stop()


def f(df):
    return df[df["HotelName"].isin(sel_hotels)]


emp_f, rec_f, trn_f, risk_f = f(employees), f(recruitment), f(training), f(risk)
act_f = f(actions) if actions is not None else None

st.sidebar.divider()
st.sidebar.caption(
    f"Showing {len(sel_hotels)} of {len(hotels)} hotels · {len(emp_f):,} employees"
)


# --------------------------------------------------
# HEADER + KPIs
# --------------------------------------------------

st.title("HR Management Dashboard")

hires = rec_f[rec_f["Status"] == "Hired"]
mandatory = trn_f[trn_f["Mandatory"]]
overdue_mand = int(mandatory["ComplianceRisk"].sum())

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Employees", f"{len(emp_f):,}")
k2.metric("Hire rate", f"{len(hires) / max(len(rec_f), 1):.1%}", help="Hires ÷ applications")
k3.metric("Avg time to hire", f"{hires['TimeToHireDays'].mean():.1f} days")
k4.metric(
    "Mandatory training overdue",
    f"{overdue_mand:,}",
    help=f"{overdue_mand / max(len(mandatory), 1):.1%} of mandatory assignments",
)
k5.metric(
    "High attrition risk",
    f"{(risk_f['RiskBand'] == 'High').sum():,}",
    help=f"{(risk_f['RiskBand'] == 'High').mean():.1%} of employees",
)

tab_rec, tab_trn, tab_risk, tab_act = st.tabs(
    ["Recruitment", "Training & Compliance", "Attrition Risk", "Compliance Actions"]
)


# --------------------------------------------------
# RECRUITMENT
# --------------------------------------------------

with tab_rec:
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Hiring funnel")
        funnel = pd.DataFrame({
            "Stage": ["Applied", "Interviewed", "Offered", "Hired"],
            "Candidates": [
                len(rec_f),
                rec_f["InterviewDate"].notna().sum(),
                rec_f["OfferDate"].notna().sum(),
                (rec_f["Status"] == "Hired").sum(),
            ],
        })
        fig = go.Figure(go.Funnel(
            y=funnel["Stage"], x=funnel["Candidates"],
            marker_color=BLUE, textinfo="value+percent initial",
            hovertemplate="%{y}: %{x:,} (%{percentInitial:.1%} of applicants)<extra></extra>",
        ))
        st.plotly_chart(style(fig, height=300), width="stretch")

    with c2:
        st.subheader("Hire rate by source")
        by_source = (
            rec_f.groupby("Source")
            .agg(Applications=("ApplicationID", "count"),
                 Hires=("Status", lambda s: (s == "Hired").sum()))
            .reset_index()
        )
        by_source["HireRate"] = by_source["Hires"] / by_source["Applications"] * 100
        st.plotly_chart(hbar(by_source, "HireRate", "Source", "%{x:.1f}%", height=300),
                        width="stretch")

    c3, c4 = st.columns(2)

    with c3:
        st.subheader("Applications per month")
        monthly = (
            rec_f.set_index("ApplicationDate").resample("MS")["ApplicationID"].count()
            .rename("Applications").reset_index()
        )
        fig = px.line(monthly, x="ApplicationDate", y="Applications", markers=True)
        fig.update_traces(line=dict(color=BLUE, width=2), marker=dict(size=8),
                          hovertemplate="%{x|%b %Y}: %{y:,} applications<extra></extra>")
        fig = style(fig, height=320)
        fig.update_layout(hovermode="x")
        fig.update_yaxes(rangemode="tozero")
        st.plotly_chart(fig, width="stretch")

    with c4:
        st.subheader("Average time to hire by hotel")
        tth = hires.groupby("HotelName")["TimeToHireDays"].mean().reset_index()
        st.plotly_chart(hbar(tth, "TimeToHireDays", "HotelName", "%{x:.1f} days", height=320),
                        width="stretch")


# --------------------------------------------------
# TRAINING & COMPLIANCE
# --------------------------------------------------

with tab_trn:
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Compliance risk rate by hotel")
        by_hotel = (
            trn_f.groupby("HotelName")
            .agg(Records=("TrainingID", "count"), Risks=("ComplianceRisk", "sum"))
            .reset_index()
        )
        by_hotel["RiskRate"] = by_hotel["Risks"] / by_hotel["Records"] * 100
        st.plotly_chart(hbar(by_hotel, "RiskRate", "HotelName", "%{x:.1f}%"),
                        width="stretch")
        st.caption("Compliance risks ÷ all training records, matching sql/02_training_analysis.sql")

    with c2:
        st.subheader("Completion rate by course category")
        cat = (
            trn_f.groupby("CourseCategory")
            .agg(Records=("TrainingID", "count"),
                 Completed=("Status", lambda s: (s == "Completed").sum()))
            .reset_index()
        )
        cat["CompletionRate"] = cat["Completed"] / cat["Records"] * 100
        st.plotly_chart(hbar(cat, "CompletionRate", "CourseCategory", "%{x:.1f}%", height=260),
                        width="stretch")

        st.subheader("Average training score by category")
        score = trn_f.dropna(subset=["Score"]).groupby("CourseCategory")["Score"].mean().reset_index()
        st.plotly_chart(hbar(score, "Score", "CourseCategory", "%{x:.1f}", height=260),
                        width="stretch")


# --------------------------------------------------
# ATTRITION RISK
# --------------------------------------------------

with tab_risk:
    st.info(
        "Model scores are predictive associations for workforce planning, not "
        "decisions about individuals. Age, gender and marital status are not used "
        "as features.",
        icon="⚖️",
    )
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Employees by risk band")
        bands = (
            risk_f["RiskBand"].value_counts().reindex(RISK_BAND_ORDER, fill_value=0)
            .rename_axis("RiskBand").reset_index(name="Employees")
        )
        fig = px.bar(bands, x="RiskBand", y="Employees", color="RiskBand",
                     color_discrete_map=RISK_BAND_COLOURS, text="Employees")
        fig.update_traces(textposition="outside", cliponaxis=False,
                          hovertemplate="%{x} risk: %{y:,} employees<extra></extra>")
        st.plotly_chart(style(fig, height=320), width="stretch")

    with c2:
        st.subheader("High-risk share by hotel")
        hr = (
            risk_f.groupby("HotelName")
            .agg(Employees=("EmployeeNumber", "count"),
                 High=("RiskBand", lambda s: (s == "High").sum()))
            .reset_index()
        )
        hr["HighRiskRate"] = hr["High"] / hr["Employees"] * 100
        st.plotly_chart(hbar(hr, "HighRiskRate", "HotelName", "%{x:.1f}%"),
                        width="stretch")

    st.subheader("Average predicted risk by department")
    dept = risk_f.groupby("Department")["AttritionRisk"].mean().mul(100).reset_index()
    st.plotly_chart(hbar(dept, "AttritionRisk", "Department", "%{x:.1f}%", height=200),
                    width="stretch")


# --------------------------------------------------
# COMPLIANCE ACTIONS
# --------------------------------------------------

with tab_act:
    if act_f is None:
        st.warning("Run `python src/compliance_alerts.py` to generate the action report.")
    else:
        counts = act_f["Priority"].value_counts()
        cols = st.columns(4)
        icons = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}
        for col, p in zip(cols, PRIORITY_ORDER):
            col.metric(f"{icons[p]} {p}", int(counts.get(p, 0)))

        sel_pri = st.multiselect("Priority", PRIORITY_ORDER, default=PRIORITY_ORDER)
        table = (
            act_f[act_f["Priority"].isin(sel_pri)]
            .assign(Priority=lambda d: pd.Categorical(d["Priority"], PRIORITY_ORDER, ordered=True))
            .sort_values(["Priority", "DaysOverdue"], ascending=[True, False])
        )
        st.dataframe(
            table[["Priority", "DaysOverdue", "RecommendedAction", "EmployeeNumber",
                   "JobRole", "HotelName", "CourseName", "DueDate"]],
            width="stretch",
            hide_index=True,
            column_config={
                "DaysOverdue": st.column_config.ProgressColumn(
                    "Days overdue", format="%d", min_value=0,
                    max_value=int(actions["DaysOverdue"].max()),
                ),
            },
        )
        st.download_button(
            "Download filtered report (CSV)",
            table.to_csv(index=False),
            file_name="compliance_actions.csv",
            mime="text/csv",
        )
