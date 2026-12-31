"""Is College Worth It? College value added and major ROI explorer.

Run from the repo root:  streamlit run app/streamlit_app.py
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SECTORS = ["Public", "Private nonprofit", "For-profit"]
SECTOR_COLORS = ["#8CB8EA", "#C9B783", "#A9ADB8"]   # muted, used only inside charts
ACCENT = "#8CB8EA"   # exam blue book
GRID = "#333844"
MUTED = "#A9ADB8"
SOURCE = "Source: U.S. Department of Education, College Scorecard 2022-23. Earnings cover federal aid recipients."
MODEL_R2 = 0.750   # 5 fold cross-validated R squared from notebooks/05_value_added_model.ipynb

st.set_page_config(page_title="Is College Worth It?", layout="wide")

st.markdown(f"<style>{(ROOT / 'app/style.css').read_text()}</style>", unsafe_allow_html=True)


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


def signed_money(x):
    return "n/a" if pd.isna(x) else ("+" if x >= 0 else "−") + f"${abs(x):,.0f}"


def diverging(v):
    # green above zero, red below, for the value added column
    if pd.isna(v):
        return ""
    return "color: #6CBF8B" if v > 0 else "color: #E07F72" if v < 0 else ""


def stats_row(*cells, tight=False):
    # several stats in one panel, split by thin lines. each cell: (label, value, note, tone)
    html = "".join(f'<div class="card"><div class="label">{label}</div><div class="value {tone}">{value}</div>'
                   f'<div class="sub">{note}</div></div>' for label, value, note, tone in cells)
    st.markdown(f'<div class="stats{" tight" if tight else ""}" style="--n:{len(cells)}">{html}</div>', unsafe_allow_html=True)


def college_map(data, pick=None):
    # every college as a dot: predicted earnings across, actual earnings up, diagonal = exactly as predicted
    lo, hi = 20000, 170000
    axis = alt.Axis(format="$~s", tickCount=6)
    x = alt.X("predicted:Q", title="Predicted earnings", axis=axis, scale=alt.Scale(domain=[lo, 140000]))
    y = alt.Y("MD_EARN_WNE_P10:Q", title="Actual earnings", axis=axis, scale=alt.Scale(domain=[lo, hi]))
    tips = [alt.Tooltip("INSTNM:N", title="College"),
            alt.Tooltip("MD_EARN_WNE_P10:Q", format="$,.0f", title="Actual"),
            alt.Tooltip("predicted:Q", format="$,.0f", title="Predicted"),
            alt.Tooltip("value_added:Q", format="+$,.0f", title="Value added")]
    dots = alt.Chart(data).mark_circle(size=22, color="#D5DAE4", opacity=0.30).encode(x=x, y=y, tooltip=tips)
    line = alt.Chart(pd.DataFrame({"a": [lo, 140000]})).mark_line(color="#D5DAE4", strokeWidth=1.2).encode(
        x="a:Q", y="a:Q")
    note = alt.Chart(pd.DataFrame({"x": [139000], "y": [98000], "t": ["Earns as predicted"]})).mark_text(
        align="right", baseline="top", dy=6, color=MUTED, fontSize=12, font="Public Sans").encode(x="x:Q", y="y:Q", text="t:N")
    layers = dots + line + note
    if pick is not None:
        one = data[data["UNITID"] == pick]
        # the vertical gap between the dot and the diagonal is the value added
        gap = alt.Chart(one).mark_rule(color=ACCENT, strokeWidth=3).encode(x="predicted:Q", y="predicted:Q", y2="MD_EARN_WNE_P10:Q")
        dot = alt.Chart(one).mark_circle(size=170, color=ACCENT, opacity=1).encode(x="predicted:Q", y="MD_EARN_WNE_P10:Q", tooltip=tips)
        layers = layers + gap + dot
    return layers.properties(height=430)


def clean_chart(chart):
    return (chart.configure(background="transparent", font="Public Sans").configure_view(strokeWidth=0)
            .configure_axis(gridColor=GRID, domainColor=GRID, tickColor=GRID,
                            labelColor=MUTED, titleColor=MUTED, labelFontSize=12, titleFontSize=12)
            .configure_legend(labelColor=MUTED, titleColor=MUTED, orient="bottom")
            .configure_title(color=MUTED, fontSize=12, fontWeight="normal", anchor="start"))


rk = load_rankings()

# ---------------- header: title, page properties, then look up a college ----------------
st.markdown('<div class="head"><div><h1>Is College Worth It?</h1>'
            '<p class="subtitle">Graduate earnings at U.S. bachelor\'s colleges compared with what their '
            'student intake predicts, plus earnings and debt by major.</p></div>'
            '<div class="props">'
            '<div class="row"><div class="k">Data</div><div class="v">College Scorecard, 2022-23</div></div>'
            '<div class="row"><div class="k">Model</div><div class="v">Gradient boosting, 5 fold cross validation</div></div>'
            '<div class="row"><div class="k">Built by</div><div class="v">Ayaan Zaheer</div></div>'
            '<div class="row"><div class="k">Code</div><div class="v">'
            '<a href="https://github.com/ayaanzaheer/is-college-worth-it">GitHub repository</a></div></div>'
            '</div></div>', unsafe_allow_html=True)

left, right = st.columns([1, 1.45], gap="large")
with left:
    # some colleges share a name, so those get their state added
    shared = rk["INSTNM"].duplicated(keep=False)
    labels = rk["INSTNM"].where(~shared, rk["INSTNM"] + " (" + rk["STABBR"] + ")")
    labels = dict(sorted(zip(rk["UNITID"], labels), key=lambda x: x[1]))
    start = rk.loc[rk["INSTNM"] == "Babson College", "UNITID"].iloc[0]
    pick = st.selectbox("Find a college", list(labels), index=list(labels).index(start),
                        format_func=labels.get, placeholder="Search for a college")
    if pick:
        row = rk[rk["UNITID"] == pick].iloc[0]
        rank = (rk["value_added"] > row["value_added"]).sum() + 1   # 1 = most value added
        va = row["value_added_pct"]
        direction = "more" if va >= 0 else "less"
        tone = "good" if va >= 0 else "bad"
        st.markdown(f'<p class="finding">{labels[pick]} graduates earn {abs(va):.1f}% {direction} than predicted</p>'
                    f'<p class="note">Ranks {rank:,} of {len(rk):,} colleges by value added.</p>',
                    unsafe_allow_html=True)
        stats_row(("Actual", money(row["MD_EARN_WNE_P10"]), "10 years after entry", ""),
                  ("Predicted", money(row["predicted"]), "from its student intake", ""),
                  ("Value added", signed_money(row["value_added"]), f"{va:+.1f}%", tone), tight=True)
        pell = "n/a" if pd.isna(row["PCTPELL"]) else f"{row['PCTPELL'] * 100:.1f}%"
        st.caption(f"{row['CONTROL']} college in {row['STABBR']} with {row['UGDS']:,.0f} undergraduates. "
                   f"Pell share {pell}, cost of attendance {money(row['COSTT4_A'])} per year.")
    else:
        st.markdown('<p class="note">Search for a college to see how its graduates earn against the prediction.</p>',
                    unsafe_allow_html=True)
with right:
    st.altair_chart(clean_chart(college_map(rk, pick)), width="stretch")
    st.caption("Each dot is one college. Dots above the line earn more than predicted, dots below earn less. " + SOURCE)

stats_row(("Colleges scored", f"{len(rk):,}", "bachelor's colleges", ""),
          ("Model R²", f"{MODEL_R2:.3f}", "5 fold cross validation", ""),
          ("Median value added", signed_money(rk["value_added"].median()), "actual minus predicted", ""),
          ("Share beating prediction", f"{(rk['value_added'] > 0).mean() * 100:.1f}%", "of all colleges", ""))

tab1, tab2, tab3 = st.tabs(["College rankings", "Earnings and debt by major", "Methodology"])

# ---------------- Tab 1: value added ----------------
with tab1:
    st.markdown('<p class="note">Value added is a college\'s median earnings 10 years after entry minus the '
                'earnings predicted from its students and setting. Positive values mean graduates earn more '
                'than at colleges with similar students.</p>', unsafe_allow_html=True)

    f1, f2, f3 = st.columns(3)
    states = f1.multiselect("State", sorted(rk["STABBR"].unique()), placeholder="All states")
    sectors = f2.multiselect("School type", SECTORS, default=SECTORS)
    min_size = f3.slider("Minimum undergraduates", 0, 20000, 1000, step=500)

    view = rk[rk["CONTROL"].isin(sectors) & (rk["UGDS"] >= min_size)]
    if states:
        view = view[view["STABBR"].isin(states)]
    view = view.sort_values("value_added", ascending=False)

    st.markdown(f"### Colleges ranked by value added ({len(view):,} shown)")
    table = view[["INSTNM", "STABBR", "CONTROL", "UGDS", "MD_EARN_WNE_P10", "predicted",
                  "value_added", "value_added_pct"]].rename(columns={
        "INSTNM": "College", "STABBR": "State", "CONTROL": "Type", "UGDS": "Undergraduates",
        "MD_EARN_WNE_P10": "Actual ($)", "predicted": "Predicted ($)",
        "value_added": "Value added ($)", "value_added_pct": "Value added (%)"})
    styled = (table.style
              .format({"Undergraduates": "{:,.0f}", "Actual ($)": "{:,.0f}",
                       "Predicted ($)": "{:,.0f}", "Value added ($)": "{:+,.0f}",
                       "Value added (%)": "{:+.1f}%"})
              .map(diverging, subset=["Value added ($)", "Value added (%)"]))
    st.dataframe(styled, hide_index=True, width="stretch", height=380)
    st.caption(SOURCE + " Click a column header to sort.")

# ---------------- Tab 2: major ROI ----------------
with tab2:
    fos = load_programs()
    counts = fos["CIPDESC"].value_counts()
    majors = sorted(counts[counts >= 20].index)   # majors offered at 20+ colleges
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

    # chart title states the finding: which school type pays most 4 years out, and by how much
    ranked = summary.dropna(subset=["earn_4yr"]).sort_values("earn_4yr", ascending=False)
    if len(ranked) >= 2:
        top_type, second = ranked.iloc[0], ranked.iloc[1]
        gap = top_type["earn_4yr"] - second["earn_4yr"]
        headline = (f"{top_type['CONTROL']} programs pay the most 4 years out, "
                    f"{money(gap)} more than {second['CONTROL'].lower()} programs")
    else:
        headline = f"Median earnings for {major}"

    st.markdown(f"### {headline}")
    long = summary.melt(id_vars="CONTROL", value_vars=["earn_1yr", "earn_4yr"],
                        var_name="when", value_name="earnings")
    long["when"] = long["when"].map({"earn_1yr": "1 year after graduating", "earn_4yr": "4 years after graduating"})
    chart = (alt.Chart(long).mark_bar(cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
             .encode(x=alt.X("when:N", title=None, axis=alt.Axis(labelAngle=0, labelLimit=300)),
                     y=alt.Y("earnings:Q", title="Median earnings ($)", axis=alt.Axis(format="$,.0f")),
                     color=alt.Color("CONTROL:N", scale=alt.Scale(domain=SECTORS, range=SECTOR_COLORS),
                                     title="School type"),
                     xOffset="CONTROL:N",
                     tooltip=["CONTROL", "when", alt.Tooltip("earnings:Q", format="$,.0f")])
             .properties(height=320))
    st.altair_chart(clean_chart(chart), width="stretch")
    st.caption(f"Medians across bachelor's programs in {major}. " + SOURCE)

    st.markdown("### Typical program by school type")
    show = summary.rename(columns={"CONTROL": "Type", "programs": "Programs", "earn_1yr": "Earnings, 1 year ($)",
                                   "earn_4yr": "Earnings, 4 years ($)", "debt": "Median debt ($)",
                                   "debt_to_salary": "Debt to first year salary (%)"})
    st.dataframe(show.style.format({"Programs": "{:,.0f}", "Earnings, 1 year ($)": "{:,.0f}",
                                    "Earnings, 4 years ($)": "{:,.0f}", "Median debt ($)": "{:,.0f}",
                                    "Debt to first year salary (%)": "{:.1f}%"}, na_rep="n/a"),
                 hide_index=True, width="stretch")
    st.caption("Debt to first year salary is median student loan debt divided by median earnings 1 year after "
               "graduating. " + SOURCE)

    st.markdown("### Highest paying programs, 4 years after graduating")
    top = (sub[sub["EARN_COUNT_WNE_1YR"] >= 30]   # at least 30 working graduates
           .sort_values("EARN_MDN_4YR", ascending=False)
           .head(10)[["INSTNM", "CONTROL", "EARN_MDN_1YR", "EARN_MDN_4YR", "DEBT_ALL_STGP_EVAL_MDN"]]
           .rename(columns={"INSTNM": "College", "CONTROL": "Type", "EARN_MDN_1YR": "Earnings, 1 year ($)",
                            "EARN_MDN_4YR": "Earnings, 4 years ($)", "DEBT_ALL_STGP_EVAL_MDN": "Median debt ($)"}))
    if top.empty:
        st.write("No programs in this major have 30 or more working graduates.")
    else:
        top.insert(0, "Rank", range(1, len(top) + 1))
        st.dataframe(top.style.format({"Earnings, 1 year ($)": "{:,.0f}", "Earnings, 4 years ($)": "{:,.0f}",
                                       "Median debt ($)": "{:,.0f}"}, na_rep="n/a"),
                     hide_index=True, width="stretch")
        st.caption("Programs with at least 30 working graduates. " + SOURCE)

# ---------------- Tab 3: methodology ----------------
with tab3:
    st.markdown(
        f"* **Sample:** {len(rk):,} colleges whose main degree is a bachelor's and that report median earnings "
        "10 years after entry.\n"
        "* **Model:** gradient boosting regression on intake and context only: Pell share, women share, "
        "part-time share, federal loan share, admission rate, average SAT, share of degrees in five major "
        "groups, log enrollment, sector, region and locale. Missing SAT and admission rates are flagged.\n"
        f"* **Validation:** 5 fold cross-validation, R² {MODEL_R2:.3f} and mean absolute error of $6,250, "
        "compared with R² 0.661 for ridge regression. Value added uses out of fold predictions, so no college "
        "is scored by a model trained on it.\n"
        "* **Limitations:** value added is a residual, not a causal effect. It also reflects local labor "
        "markets, student age (online and adult programs rank high) and graduate school enrollment "
        "(research universities rank low). Earnings cover federal aid recipients only and include students "
        "who did not graduate."
    )

st.divider()
st.caption("Data: U.S. Department of Education College Scorecard, 2022-23. "
           "Model: gradient boosting on student intake, 5 fold cross-validated. "
           "Built by Ayaan Zaheer. [Source code on GitHub](https://github.com/ayaanzaheer/is-college-worth-it)")
