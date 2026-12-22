"""Is College Worth It? interactive explorer.

Run from the repo root:  streamlit run app/streamlit_app.py
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SECTORS = ["Public", "Private nonprofit", "For-profit"]
COLORS = ["#4EA8DE", "#52D19C", "#FF7A59"]   # bright enough for a dark background

st.set_page_config(page_title="Is College Worth It?", page_icon="🎓", layout="wide")

# a little custom styling on top of the dark theme
st.markdown("""
<style>
.hero-title {
    display: inline-block; font-size: 3rem; font-weight: 800; line-height: 1.1; margin-bottom: 0.2rem;
    background: linear-gradient(90deg, #FF7A59, #FFC857, #52D19C, #4EA8DE);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero-sub { font-size: 1.15rem; color: #B9BED0; margin-bottom: 1.4rem; }
.card {
    background: #1B1F2E; border: 1px solid #2A3045; border-radius: 18px;
    padding: 1.1rem 1.3rem; min-height: 135px;
}
.card .big { font-size: 1.9rem; font-weight: 800; }
.card .small { color: #B9BED0; font-size: 0.95rem; }
.verdict {
    border-radius: 16px; padding: 1rem 1.3rem; font-size: 1.15rem; font-weight: 700;
    margin: 0.6rem 0 0.4rem 0;
}
div[data-testid="stMetric"] {
    background: #1B1F2E; border: 1px solid #2A3045; border-radius: 16px; padding: 0.8rem 1rem;
}
button[data-baseweb="tab"] p { font-size: 1.05rem; font-weight: 600; }
</style>
""", unsafe_allow_html=True)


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


def card(col, emoji, big, small):
    col.markdown(f'<div class="card"><div class="big">{emoji} {big}</div>'
                 f'<div class="small">{small}</div></div>', unsafe_allow_html=True)


rk = load_rankings()
big_schools = rk[rk["UGDS"] >= 1000]
champ = big_schools.sort_values("value_added", ascending=False).iloc[0]

# ---------------- Hero ----------------
st.markdown('<div class="hero-title">🎓 Is College Worth It?</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">We crunched federal data on thousands of U.S. colleges to find which ones '
            'actually boost your paycheck, not just the ones that admit students who were going to earn a lot anyway.</div>',
            unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
card(c1, "🏫", f"{len(rk):,}", "bachelor's colleges scored")
card(c2, "🎯", "R² 0.75", "how well student intake predicts earnings")
card(c3, "🚀", f"+{money(champ['value_added'])}", f"biggest overachiever: {champ['INSTNM']}")
card(c4, "💡", "Major > school", "your major moves earnings more than public vs private")
st.write("")

tab1, tab2 = st.tabs(["🏆 Overachiever leaderboard", "💸 Major money check"])

# ---------------- Tab 1: value added ----------------
with tab1:
    st.markdown(
        "A model predicts each college's median earnings **10 years after entry** from its students and setting "
        "(income mix, selectivity, majors offered, size, region). **Value added** is how far the real number beats "
        "that prediction. Think of it as earnings *above expectations*."
    )

    f1, f2, f3 = st.columns(3)
    states = f1.multiselect("📍 State", sorted(rk["STABBR"].unique()), placeholder="All states")
    sectors = f2.multiselect("🏛️ School type", SECTORS, default=SECTORS)
    min_size = f3.slider("👥 Minimum undergrads", 0, 20000, 1000, step=500)

    view = rk[rk["CONTROL"].isin(sectors) & (rk["UGDS"] >= min_size)]
    if states:
        view = view[view["STABBR"].isin(states)]
    view = view.sort_values("value_added", ascending=False).reset_index(drop=True)

    # podium for the top 3
    if len(view) >= 3:
        st.markdown("#### 🏅 Podium")
        p1, p2, p3 = st.columns(3)
        for col, medal, i in [(p1, "🥇", 0), (p2, "🥈", 1), (p3, "🥉", 2)]:
            r = view.iloc[i]
            card(col, medal, f"+{money(r['value_added'])}",
                 f"<b>{r['INSTNM']}</b> ({r['STABBR']})<br>earns {money(r['MD_EARN_WNE_P10'])} vs "
                 f"{money(r['predicted'])} predicted")
        st.write("")

    st.write(f"**{len(view):,} colleges** match your filters, ranked from biggest overachiever down.")
    table = view[["INSTNM", "STABBR", "CONTROL", "UGDS", "MD_EARN_WNE_P10", "predicted",
                  "value_added", "value_added_pct"]].rename(columns={
        "INSTNM": "School", "STABBR": "State", "CONTROL": "Type", "UGDS": "Undergrads",
        "MD_EARN_WNE_P10": "Actual ($)", "predicted": "Predicted ($)",
        "value_added": "Value added ($)", "value_added_pct": "Value added (%)"})
    st.dataframe(
        table, hide_index=True, use_container_width=True, height=360,
        column_config={
            "Actual ($)": st.column_config.NumberColumn(format="localized"),
            "Predicted ($)": st.column_config.NumberColumn(format="localized"),
            "Value added ($)": st.column_config.NumberColumn(format="localized"),
            "Value added (%)": st.column_config.ProgressColumn(
                format="%.1f%%", min_value=-50, max_value=50,
                help="Bar starts at -50% and ends at +50%"),
            "Undergrads": st.column_config.NumberColumn(format="localized"),
        })

    st.markdown("#### 🔎 How does your college stack up?")
    pick = st.selectbox("College", sorted(rk["INSTNM"].unique()), index=None,
                        placeholder="Start typing a name, like University of California-Los Angeles",
                        label_visibility="collapsed")
    if pick:
        row = rk[rk["INSTNM"] == pick].iloc[0]
        pct = (rk["value_added"] < row["value_added"]).mean() * 100   # percentile among all ranked schools
        va = row["value_added_pct"]
        if va >= 5:
            msg, color = f"🚀 Overachiever! Grads earn {va:.0f}% more than expected.", "#123D2C"
        elif va <= -5:
            msg, color = f"📉 Underperformer. Grads earn {abs(va):.0f}% less than expected.", "#47201C"
        else:
            msg, color = "😐 Right on target. Earnings are about what the model expects.", "#2A2F45"
        st.markdown(f'<div class="verdict" style="background:{color}">{msg}</div>', unsafe_allow_html=True)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("💰 Actual earnings (10 yrs)", money(row["MD_EARN_WNE_P10"]))
        m2.metric("🤖 Predicted from intake", money(row["predicted"]))
        m3.metric("✨ Value added", money(row["value_added"]), f"{va:+.1f}%")
        m4.metric("📊 Percentile", f"{pct:.0f}th")
        st.caption(f"{row['CONTROL']} · {row['STABBR']} · {row['UGDS']:,.0f} undergrads · "
                   f"Pell share {row['PCTPELL']:.0%} · yearly cost {money(row['COSTT4_A'])}")

    with st.expander("🧐 Read this before you brag (or panic)"):
        st.markdown(
            "* **Online and adult programs** can rank high because their students are older and already working.\n"
            "* **Research and arts schools** can rank low because many grads are still in PhD programs or in fields "
            "the five major groups don't capture.\n"
            "* Earnings only cover students who got federal aid, and value added is a residual, not proof of cause."
        )

# ---------------- Tab 2: major ROI ----------------
with tab2:
    fos = load_programs()
    counts = fos["CIPDESC"].value_counts()
    majors = sorted(counts[counts >= 20].index)   # majors offered at 20+ schools
    default = majors.index("Computer Science") if "Computer Science" in majors else 0
    major = st.selectbox("🎒 Pick a bachelor's major", majors, index=default)

    sub = fos[fos["CIPDESC"] == major]
    summary = (sub.groupby("CONTROL")
               .agg(programs=("UNITID", "size"),
                    earn_1yr=("EARN_MDN_1YR", "median"),
                    earn_4yr=("EARN_MDN_4YR", "median"),
                    debt=("DEBT_ALL_STGP_EVAL_MDN", "median"),
                    debt_to_salary=("debt_to_salary", "median"))
               .reindex(SECTORS).dropna(how="all").reset_index())
    summary[["earn_1yr", "earn_4yr", "debt"]] = summary[["earn_1yr", "earn_4yr", "debt"]].round()

    # quick headline cards for this major
    k1, k2, k3 = st.columns(3)
    card(k1, "💵", money(sub["EARN_MDN_1YR"].median()), "typical pay 1 year after graduating")
    card(k2, "📈", money(sub["EARN_MDN_4YR"].median()), "typical pay 4 years out")
    card(k3, "🧾", f"{sub['debt_to_salary'].median():.0f}%", "of first-year pay owed in student debt")
    st.write("")

    left, right = st.columns([1, 1])
    with left:
        long = summary.melt(id_vars="CONTROL", value_vars=["earn_1yr", "earn_4yr"],
                            var_name="when", value_name="earnings")
        long["when"] = long["when"].map({"earn_1yr": "1 year out", "earn_4yr": "4 years out"})
        chart = (alt.Chart(long).mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8)
                 .encode(x=alt.X("when:N", title=None, axis=alt.Axis(labelAngle=0)),
                         y=alt.Y("earnings:Q", title="Median earnings ($)"),
                         color=alt.Color("CONTROL:N", scale=alt.Scale(domain=SECTORS, range=COLORS),
                                         title="School type"),
                         xOffset="CONTROL:N",
                         tooltip=["CONTROL", "when", alt.Tooltip("earnings:Q", format="$,.0f")])
                 .properties(height=320, title=f"{major}: pay by school type"))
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

    st.markdown("#### 🏆 Highest paying programs for this major")
    top = (sub[sub["EARN_COUNT_WNE_1YR"] >= 30]   # at least 30 working graduates
           .sort_values("EARN_MDN_4YR", ascending=False)
           .head(10)[["INSTNM", "CONTROL", "EARN_MDN_1YR", "EARN_MDN_4YR", "DEBT_ALL_STGP_EVAL_MDN"]]
           .rename(columns={"INSTNM": "School", "CONTROL": "Type", "EARN_MDN_1YR": "Earnings 1 yr ($)",
                            "EARN_MDN_4YR": "Earnings 4 yr ($)", "DEBT_ALL_STGP_EVAL_MDN": "Median debt ($)"}))
    if top.empty:
        st.write("No programs with 30+ working graduates for this major.")
    else:
        ranks = ["🥇", "🥈", "🥉"] + [str(i) for i in range(4, 11)]
        top.insert(0, "Rank", ranks[:len(top)])
        st.dataframe(top, hide_index=True, use_container_width=True, column_config={
            c: st.column_config.NumberColumn(format="localized")
            for c in ["Earnings 1 yr ($)", "Earnings 4 yr ($)", "Median debt ($)"]})

st.divider()
st.caption("Data: U.S. Department of Education College Scorecard, 2022-23. Earnings cover federal aid recipients only. "
           "Built by Ayaan Zaheer · [GitHub repo](https://github.com/ayaanzaheer/is-college-worth-it)")
