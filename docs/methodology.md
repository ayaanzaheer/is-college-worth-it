# Methodology and full results

Everything behind the summary in the [README](../README.md).

## Value-added model

[`notebooks/05_value_added_model.ipynb`](../notebooks/05_value_added_model.ipynb)

Raw earnings rankings mostly reward schools for who they admit. I built a model that predicts each college's median earnings 10 years after entry from **intake and context only** (Pell share, women share, part-time share, admission rate, SAT, major mix, size, sector, region, locale), then scored each school by how far it beats that prediction.

* **Compared two models with 5-fold cross-validation** on 1,869 bachelor's colleges. Gradient boosting won: R² 0.75 and a $6,250 mean absolute error, vs 0.66 and $7,576 for ridge regression and $13,339 for guessing the mean.
* **Used out-of-fold predictions** for the scores, so no school is judged by a model that trained on it.
* **Permutation importance** shows Pell share, share of health degrees and average SAT drive predicted earnings the most.
* **Checked the rankings for bias** instead of taking them at face value: online adult programs rank high because their students are older and already working, and research universities rank low because many graduates are still in PhD programs. Both are documented as limits.

| Model (5-fold CV) | R² | Mean absolute error |
|---|---:|---:|
| Gradient boosting | **0.750** | **$6,250** |
| Ridge regression | 0.661 | $7,576 |
| Guess the mean | 0.000 | $13,339 |

<p>
<img src="../figures/va_top15.png" width="49%">
<img src="../figures/va_feature_importance.png" width="49%">
</p>

## Gender and earnings

[`04_gender_and_earnings.Rmd`](../analysis/04_gender_and_earnings.Rmd), [report](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/04_gender_and_earnings.html)

* **Reframed the question when the data failed.** The plan was a within program pay gap (men vs women in the same major), but the Scorecard's gender earnings columns are 0% filled in this release. I switched to each school's share of women and tested whether that predicts graduate earnings.
* **Separated gender from major mix** with multiple regression on 1,521 bachelor's schools, adding the share of degrees in computer science, engineering, health, business and liberal arts plus school type. R² rose from 0.008 to 0.223, and the women effect fell from −$1,149 to +$95 (CI includes 0).
* **Wrote a bootstrap from scratch** (2,000 resamples, refitting each model) because earnings are skewed and normal theory intervals may be off.
* **Found what the pooled model hid.** Fitting public and private nonprofit schools separately showed opposite effects: a gap of −$3,817 at publics even after controlling for majors, and +$1,167 at private nonprofits. The near zero pooled result was two effects canceling out.

| Model | Change per +10 pts women | 95% bootstrap CI | R² |
|---|---:|---:|---:|
| 10 yrs after entry, gender only | −$1,149 | −$1,982 to −$256 | 0.008 |
| 10 yrs, + major mix & school type | +$95 | −$800 to $938 | 0.223 |
| 1 yr after graduating, gender only | +$1,082 | $299 to $1,867 | 0.012 |
| 1 yr, + major mix & school type | +$69 | −$516 to $653 | 0.484 |

![Women share effect by school type](../figures/by_type.png)

## Team analyses

| # | Analysis | Author | Methods |
|---|---|---|---|
| 0 | [Data cleaning](../analysis/00_data_cleaning.Rmd) | Adrien Chu | Column selection, missing value codes, public/private net price merge, joining a third file for locale, text ranges to midpoints, counts to shares, data dictionary |
| 1 | [ROI: private vs public](../analysis/01_roi_public_vs_private.Rmd) | Nabil Danandeh | Joins on school ID, Welch t-tests, regression with major and degree controls |
| 2 | [Pell gap and debt burden](../analysis/02_pell_gap_and_debt.Rmd) | Jeremiah David | Grouped comparisons, debt to salary ratio, ranking majors |
| 3 | [What predicts completion](../analysis/03_completion_rates.Rmd) | Tyler Prellwitz | Per sector regressions, multiple regression with CIs, small school filtering |
| 4 | [Gender and earnings](../analysis/04_gender_and_earnings.Rmd) | Ayaan Zaheer | Simple and multiple regression, custom bootstrap, subgroup models |
| 5 | [Value-added model](../notebooks/05_value_added_model.ipynb) | Ayaan Zaheer | Gradient boosting vs ridge, 5-fold CV, out-of-fold residuals, permutation importance |
| | [Dashboard](../app/streamlit_app.py) | Ayaan Zaheer | Streamlit, Altair |

Analyses 0 to 4 were the original class project; 5 and the dashboard are extensions I built afterward. Knitted reports with every table and chart are in [`reports/`](../reports/) and can be viewed in the browser: [cleaning](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/00_data_cleaning.html), [ROI](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/01_roi_public_vs_private.html), [Pell and debt](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/02_pell_gap_and_debt.html), [completion](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/03_completion_rates.html), [gender](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/04_gender_and_earnings.html), and the class presentation is in [`docs/presentation.pdf`](presentation.pdf).

<p>
<img src="../figures/pell_earnings_gap.png" width="49%">
<img src="../figures/debt_by_major.png" width="49%">
</p>
<p>
<img src="../figures/completion_vs_cost.png" width="49%">
<img src="../figures/sat_vs_completion.png" width="49%">
</p>

## Data

* `data/clean/22-23_institution.csv`: one row per school (6,484 × 63)
* `data/clean/22-23_field_of_study.csv`: one row per program (75,572 × 42)
* `data/clean/22-23_data_dictionary.csv`: what each column means and how much of it is filled in
* `data/output/value_added_rankings.csv`: model predictions and value-added scores for 1,869 colleges (made by the notebook, read by the dashboard)

The raw files (`MERGED2022_23_PP.csv`, `Most-Recent-Cohorts-Institution.csv`, `Most-Recent-Cohorts-Field-of-Study.csv`) are too large for the repo. To rerun the cleaning step, download them from the [College Scorecard data page](https://collegescorecard.ed.gov/data/) into `data/raw/`. Without them, `00_data_cleaning.Rmd` still knits and shows its code.


## Limitations

* Scorecard earnings only cover students who received federal aid.
* Value added is a residual, not a causal effect: it also picks up local job markets, student age, grad school enrollment and noise.
* Analyses are at the school or program level, so they show associations, not individual outcomes or causes.
* Several promising columns (gender earnings, 10 year loan payments, loan repayment rates) are empty in this release, which limited what we could test.
