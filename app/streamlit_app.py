"""Is College Worth It? interactive explorer.

Run from the repo root:  streamlit run app/streamlit_app.py
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SECTORS = ["Public", "Private nonprofit", "For-profit"]
COLORS = ["#2774AE", "#2E8B57", "#B23A2E"]

st.set_page_config(page_title="Is College Worth It?", layout="wide")


@st.cache_data
def load_rankings():
    return pd.read_csv(ROOT / "data/output/value_added_rankings.csv")


@st.cache_data
def load_programs():
    cols = ["UNITID", "INSTNM", "CONTROL", "CIPDESC", "CREDLEV", "EARN_COUNT_WNE_1YR",
            "EARN_MDN_1YR", "EARN_MDN_4YR", "DEBT_ALL_STGP_EVAL_MDN"]
    fos = pd.read_csv(ROOT / "data/clean/22-23_field_of_study.csv", usecols=cols)
    fos = fos[(fos["CREDLEV"] == 3) & fos["CONTROL"].isin(SECTORS)]   # bachelor's only
    fos["debt_to_salary"] = 100 * fos["DEBT_ALL_STGP_EVAL_MDN"] / fos["EARN_MDN_1YR"]
    return fos


def money(x):
    return "n/a" if pd.isna(x) else f"${x:,.0f}"


st.title("Is College Worth It?")
st.caption("U.S. Department of Education College Scorecard, 2022-23. Earnings cover federal aid recipients only.")

tab1, tab2 = st.tabs(["College value added", "Major ROI by school type"])

# ---------------- Tab 1: value added ----------------
with tab1:
    st.markdown(
        "Each college's median earnings 10 years after entry, compared with what a gradient boosting model "
        "predicts from its **students and context** (income mix, selectivity, major mix, size, sector, region). "
        "Positive value added means graduates earn more than schools with similar students. "
        "Predictions are out of fold, so no school is scored by a model that saw it."
    )
    rk = load_rankings()

    c1, c2, c3 = st.columns(3)
    states = c1.multiselect("State", sorted(rk["STABBR"].unique()))
    sectors = c2.multiselect("School type", SECTORS, default=SECTORS)
    min_size = c3.slider("Minimum undergrads", 0, 20000, 1000, step=500)

    view = rk[rk["CONTROL"].isin(sectors) & (rk["UGDS"] >= min_size)]
    if states:
        view = view[view["STABBR"].isin(states)]
    view = view.sort_values("value_added", ascending=False)

    st.write(f"**{len(view):,} colleges** match. Sorted from most to least value added.")
    table = view[["INSTNM", "STABBR", "CONTROL", "UGDS", "MD_EARN_WNE_P10", "predicted",
                  "value_added", "value_added_pct"]].rename(columns={
        "INSTNM": "School", "STABBR": "State", "CONTROL": "Type", "UGDS": "Undergrads",
        "MD_EARN_WNE_P10": "Actual ($)", "predicted": "Predicted ($)",
        "value_added": "Value added ($)", "value_added_pct": "Value added (%)"})
    st.dataframe(
        table, hide_index=True, use_container_width=True, height=380,
        column_config={
            "Actual ($)": st.column_config.NumberColumn(format="localized"),
            "Predicted ($)": st.column_config.NumberColumn(format="localized"),
            "Value added ($)": st.column_config.NumberColumn(format="localized"),
            "Value added (%)": st.column_config.NumberColumn(format="%.1f%%"),
            "Undergrads": st.column_config.NumberColumn(format="localized"),
        })

    st.subheader("Look up a college")
    pick = st.selectbox("College", sorted(rk["INSTNM"].unique()), index=None,
                        placeholder="Start typing a name")
    if pick:
        row = rk[rk["INSTNM"] == pick].iloc[0]
        pct = (rk["value_added"] < row["value_added"]).mean() * 100   # percentile among all ranked schools
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Actual earnings (10 yrs)", money(row["MD_EARN_WNE_P10"]))
        m2.metric("Predicted from intake", money(row["predicted"]))
        m3.metric("Value added", money(row["value_added"]), f"{row['value_added_pct']:+.1f}%")
        m4.metric("Percentile", f"{pct:.0f}th")
        st.caption(f"{row['CONTROL']} · {row['STABBR']} · {row['UGDS']:,.0f} undergrads · "
                   f"Pell share {row['PCTPELL']:.0%} · yearly cost {money(row['COSTT4_A'])}")

    st.info("Read with care: online and adult programs can rank high because their students are older and "
            "already working, and research or arts schools can rank low because many graduates are still in "
            "grad school 10 years after entry.")

# ---------------- Tab 2: major ROI ----------------
with tab2:
    fos = load_programs()
    counts = fos["CIPDESC"].value_counts()
    majors = sorted(counts[counts >= 20].index)   # majors offered at 20+ schools
    default = majors.index("Computer Science") if "Computer Science" in majors else 0
    major = st.selectbox("Bachelor's major", majors, index=default)

    sub = fos[fos["CIPDESC"] == major]
    summary = (sub.groupby("CONTROL")
               .agg(programs=("UNITID", "size"),
                    earn_1yr=("EARN_MDN_1YR", "median"),
                    earn_4yr=("EARN_MDN_4YR", "median"),
                    debt=("DEBT_ALL_STGP_EVAL_MDN", "median"),
                    debt_to_salary=("debt_to_salary", "median"))
               .reindex(SECTORS).dropna(how="all").reset_index())
    summary[["earn_1yr", "earn_4yr", "debt"]] = summary[["earn_1yr", "earn_4yr", "debt"]].round()

    left, right = st.columns([1, 1])
    with left:
        long = summary.melt(id_vars="CONTROL", value_vars=["earn_1yr", "earn_4yr"],
                            var_name="when", value_name="earnings")
        long["when"] = long["when"].map({"earn_1yr": "1 year out", "earn_4yr": "4 years out"})
        chart = (alt.Chart(long).mark_bar()
                 .encode(x=alt.X("when:N", title=None, axis=alt.Axis(labelAngle=0)),
                         y=alt.Y("earnings:Q", title="Median earnings ($)"),
                         color=alt.Color("CONTROL:N", scale=alt.Scale(domain=SECTORS, range=COLORS),
                                         title="School type"),
                         xOffset="CONTROL:N",
                         tooltip=["CONTROL", "when", alt.Tooltip("earnings:Q", format="$,.0f")])
                 .properties(height=320, title=f"{major.rstrip('.')}: typical earnings by school type"))
        st.altair_chart(chart, use_container_width=True)
    with right:
        st.markdown("**Typical program by school type**")
        show = summary.rename(columns={"CONTROL": "Type", "programs": "Programs", "earn_1yr": "Earnings 1 yr ($)",
                                       "earn_4yr": "Earnings 4 yr ($)", "debt": "Debt ($)",
                                       "debt_to_salary": "Debt / salary"})
        st.dataframe(show, hide_index=True, use_container_width=True, column_config={
            "Earnings 1 yr ($)": st.column_config.NumberColumn(format="localized"),
            "Earnings 4 yr ($)": st.column_config.NumberColumn(format="localized"),
            "Debt ($)": st.column_config.NumberColumn(format="localized"),
            "Debt / salary": st.column_config.NumberColumn(format="%.0f%%")})
        st.caption("Medians across programs. Debt / salary is median student debt as a percent of first-year pay.")

    st.subheader("Highest paying programs for this major")
    top = (sub[sub["EARN_COUNT_WNE_1YR"] >= 30]   # at least 30 working graduates
           .sort_values("EARN_MDN_4YR", ascending=False)
           .head(10)[["INSTNM", "CONTROL", "EARN_MDN_1YR", "EARN_MDN_4YR", "DEBT_ALL_STGP_EVAL_MDN"]]
           .rename(columns={"INSTNM": "School", "CONTROL": "Type", "EARN_MDN_1YR": "Earnings 1 yr ($)",
                            "EARN_MDN_4YR": "Earnings 4 yr ($)", "DEBT_ALL_STGP_EVAL_MDN": "Median debt ($)"}))
    if top.empty:
        st.write("No programs with 30+ working graduates for this major.")
    else:
        st.dataframe(top, hide_index=True, use_container_width=True, column_config={
            c: st.column_config.NumberColumn(format="localized") for c in ["Earnings 1 yr ($)", "Earnings 4 yr ($)", "Median debt ($)"]})
