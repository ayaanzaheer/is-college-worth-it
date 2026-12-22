# Is College Worth It?

**Cost, completion and earnings across 6,484 U.S. colleges and 75,572 degree programs**, using the U.S. Department of Education's [College Scorecard](https://collegescorecard.ed.gov/data/) (2022-23).

A five person data analysis project in R. We cleaned two messy government files (3,379 columns, about half of them empty) into analysis ready datasets, then each team member answered one question about the value of college with regression, hypothesis tests and bootstrapping.

**Tools:** R, tidyverse (dplyr, ggplot2, readr, stringr), linear and multiple regression, Welch t-tests, bootstrap resampling, R Markdown

## Key findings

| Question | Finding |
|---|---|
| **Is a private college worth the price?** | Private nonprofits cost about **$31,400 more per year** than publics, but once you compare the same major and degree level their graduates earn only **$3,282 more** 4 years out. For-profit graduates earn **$9,212 less** than public graduates with the same major and degree. |
| **Do low income students do as well?** | Pell Grant students graduate about **5 points less often** at public and private nonprofit schools, and Pell graduates earn **about $3,000 less** in their first year with the same degree. |
| **Where is debt hardest to repay?** | Half of private nonprofit programs leave graduates owing more than half a year's salary (vs 31% at publics). Arts majors are worst: Graphic Communications graduates owe about **91% of a year's pay**. |
| **What predicts whether students finish?** | Each 10 points more Pell students goes with **2.2 points lower completion**. Average SAT score alone explains **59 to 68%** of the variation in completion rates. |
| **Do schools with more women pay off less?** | Yes at first: **$1,149 lower** median earnings per 10 points more women. Controlling for major mix removes the gap overall, but **a $3,817 gap remains at public schools**. |

![Yearly cost of attendance by school type](figures/roi_cost.png)

## My contribution (Ayaan Zaheer)

I owned the **gender and earnings** analysis ([`04_gender_and_earnings.Rmd`](analysis/04_gender_and_earnings.Rmd), [report](reports/04_gender_and_earnings.html)).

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

Knitted reports with every table and chart are in [`reports/`](reports/), and the final presentation is in [`docs/presentation.pdf`](docs/presentation.pdf).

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

The raw files (`MERGED2022_23_PP.csv`, `Most-Recent-Cohorts-Institution.csv`, `Most-Recent-Cohorts-Field-of-Study.csv`) are too large for the repo. To rerun the cleaning step, download them from the [College Scorecard data page](https://collegescorecard.ed.gov/data/) into `data/raw/`. Without them, `00_data_cleaning.Rmd` still knits and shows its code.

## How to run

```r
install.packages(c("tidyverse", "rmarkdown"))
```

Open any file in `analysis/` in RStudio and click **Knit**. Each one reads the cleaned data from `data/clean/`, so they run independently and in any order.

## Limitations

* Scorecard earnings only cover students who received federal aid.
* Analyses are at the school or program level, so they show associations, not individual outcomes or causes.
* Several promising columns (gender earnings, 10 year loan payments, loan repayment rates) are empty in this release, which limited what we could test.

## Team

Built for UCLA STATS 20 (Fall 2026) by Adrien Chu, Nabil Danandeh, Jeremiah David, Tyler Prellwitz and Ayaan Zaheer.
