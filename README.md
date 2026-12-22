# Is College Worth It?

[![Live demo](https://img.shields.io/badge/Live_demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://is-college-worth-it.streamlit.app/) ![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![R](https://img.shields.io/badge/R-276DC3?logo=r&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)

**Which U.S. colleges actually pay off, once you account for who they admit?** A machine learning value-added model, an interactive dashboard and five statistical analyses of the Department of Education's [College Scorecard](https://collegescorecard.ed.gov/data/) (2022-23): 6,484 colleges and 75,572 degree programs.

### Highlights

* **Value-added model (Python):** gradient boosting predicts a college's graduate earnings from its student intake with a **cross-validated R² of 0.75** (vs 0.66 for a linear baseline), then ranks the schools that beat their prediction. Babson, Bentley, Santa Clara and Holy Cross outperform by $27,000 to $45,000 a year.
* **Interactive dashboard (Streamlit), [live here](https://is-college-worth-it.streamlit.app/):** search any college's actual vs predicted earnings, or pick a major to compare earnings and debt by school type.
* **Statistical analysis (R):** regression, bootstrap confidence intervals and subgroup models showed a gender composition earnings gap that pooled data hid: **$3,817 per 10 points more women at public colleges**, even after controlling for majors.
* **Real data wrangling:** two government files with 3,379 columns (about half empty), mixed missing value codes and text ranges, cleaned and joined into analysis ready datasets.

The original analysis was a five person team project; the value-added model and dashboard are my extensions. [My contribution](#my-contribution-ayaan-zaheer) breaks down exactly what I built.

## Key findings

| Question | Finding |
|---|---|
| **Is a private college worth the price?** | Private nonprofits cost about **$31,400 more per year** than publics, but once you compare the same major and degree level their graduates earn only **$3,282 more** 4 years out. For-profit graduates earn **$9,212 less** than public graduates with the same major and degree. |
| **Do low income students do as well?** | Pell Grant students graduate about **5 points less often** at public and private nonprofit schools, and Pell graduates earn **about $3,000 less** in their first year with the same degree. |
| **Where is debt hardest to repay?** | Half of private nonprofit programs leave graduates owing more than half a year's salary (vs 31% at publics). Arts majors are worst: Graphic Communications graduates owe about **91% of a year's pay**. |
| **What predicts whether students finish?** | Each 10 points more Pell students goes with **2.2 points lower completion**. Average SAT score alone explains **59 to 68%** of the variation in completion rates. |
| **Which colleges add the most value?** | Intake alone (income mix, selectivity, major mix, size, region) predicts **75% of the variation** in a college's earnings. Babson, Bentley, Santa Clara and Holy Cross beat their predictions by **$27,000 to $45,000** a year. |
| **Do schools with more women pay off less?** | Yes at first: **$1,149 lower** median earnings per 10 points more women. Controlling for major mix removes the gap overall, but **a $3,817 gap remains at public schools**. |

![Interactive dashboard](figures/app_value_added.png)

## My contribution (Ayaan Zaheer)

### 1. Value-added model (Python)

[`notebooks/05_value_added_model.ipynb`](notebooks/05_value_added_model.ipynb)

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
<img src="figures/va_top15.png" width="49%">
<img src="figures/va_feature_importance.png" width="49%">
</p>

### 2. Interactive dashboard (Streamlit)

**Live:** [is-college-worth-it.streamlit.app](https://is-college-worth-it.streamlit.app/)

[`app/streamlit_app.py`](app/streamlit_app.py) lets you filter and search the value-added rankings by state, school type and size, look up any college's actual vs predicted earnings, and pick a bachelor's major to compare earnings, debt and debt to salary by school type along with the highest paying programs.

![Major ROI tab](figures/app_major_roi.png)

### 3. Gender and earnings (R)

[`04_gender_and_earnings.Rmd`](analysis/04_gender_and_earnings.Rmd), [report](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/04_gender_and_earnings.html)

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

![Women share effect by school type](figures/by_type.png)

## The analyses

| # | Analysis | Author | Methods |
|---|---|---|---|
| 0 | [Data cleaning](analysis/00_data_cleaning.Rmd) | Adrien Chu | Column selection, missing value codes, public/private net price merge, joining a third file for locale, text ranges to midpoints, counts to shares, data dictionary |
| 1 | [ROI: private vs public](analysis/01_roi_public_vs_private.Rmd) | Nabil Danandeh | Joins on school ID, Welch t-tests, regression with major and degree controls |
| 2 | [Pell gap and debt burden](analysis/02_pell_gap_and_debt.Rmd) | Jeremiah David | Grouped comparisons, debt to salary ratio, ranking majors |
| 3 | [What predicts completion](analysis/03_completion_rates.Rmd) | Tyler Prellwitz | Per sector regressions, multiple regression with CIs, small school filtering |
| 4 | [Gender and earnings](analysis/04_gender_and_earnings.Rmd) | Ayaan Zaheer | Simple and multiple regression, custom bootstrap, subgroup models |
| 5 | [Value-added model](notebooks/05_value_added_model.ipynb) | Ayaan Zaheer | Gradient boosting vs ridge, 5-fold CV, out-of-fold residuals, permutation importance |
| | [Dashboard](app/streamlit_app.py) | Ayaan Zaheer | Streamlit, Altair |

Analyses 0 to 4 were the original class project; 5 and the dashboard are extensions I built afterward. Knitted reports with every table and chart are in [`reports/`](reports/) and can be viewed in the browser: [cleaning](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/00_data_cleaning.html), [ROI](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/01_roi_public_vs_private.html), [Pell and debt](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/02_pell_gap_and_debt.html), [completion](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/03_completion_rates.html), [gender](https://htmlpreview.github.io/?https://github.com/ayaanzaheer/is-college-worth-it/blob/main/reports/04_gender_and_earnings.html), and the class presentation is in [`docs/presentation.pdf`](docs/presentation.pdf).

<p>
<img src="figures/pell_earnings_gap.png" width="49%">
<img src="figures/debt_by_major.png" width="49%">
</p>
<p>
<img src="figures/completion_vs_cost.png" width="49%">
<img src="figures/sat_vs_completion.png" width="49%">
</p>

## Data

* `data/clean/22-23_institution.csv`: one row per school (6,484 × 63)
* `data/clean/22-23_field_of_study.csv`: one row per program (75,572 × 42)
* `data/clean/22-23_data_dictionary.csv`: what each column means and how much of it is filled in
* `data/output/value_added_rankings.csv`: model predictions and value-added scores for 1,869 colleges (made by the notebook, read by the dashboard)

The raw files (`MERGED2022_23_PP.csv`, `Most-Recent-Cohorts-Institution.csv`, `Most-Recent-Cohorts-Field-of-Study.csv`) are too large for the repo. To rerun the cleaning step, download them from the [College Scorecard data page](https://collegescorecard.ed.gov/data/) into `data/raw/`. Without them, `00_data_cleaning.Rmd` still knits and shows its code.

## How to run

**R analyses:** install the packages, then open any file in `analysis/` in RStudio and click **Knit**. Each reads `data/clean/`, so they run independently.

```r
install.packages(c("tidyverse", "rmarkdown"))
```

**Python model and dashboard:**

```bash
pip install -r requirements.txt               # dashboard only
streamlit run app/streamlit_app.py

pip install -r notebooks/requirements.txt     # to rerun the model
jupyter notebook notebooks/05_value_added_model.ipynb   # rebuilds data/output/value_added_rankings.csv
```

## Limitations

* Scorecard earnings only cover students who received federal aid.
* Value added is a residual, not a causal effect: it also picks up local job markets, student age, grad school enrollment and noise.
* Analyses are at the school or program level, so they show associations, not individual outcomes or causes.
* Several promising columns (gender earnings, 10 year loan payments, loan repayment rates) are empty in this release, which limited what we could test.

## Team

Analyses 0 to 4 were built for UCLA STATS 20 (Fall 2026) by Adrien Chu, Nabil Danandeh, Jeremiah David, Tyler Prellwitz and Ayaan Zaheer. The value-added model and dashboard are by Ayaan Zaheer.
