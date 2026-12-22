# Is College Worth It?

[![Live demo](https://img.shields.io/badge/Live_demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://is-college-worth-it.streamlit.app/) ![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![R](https://img.shields.io/badge/R-276DC3?logo=r&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)

**Which U.S. colleges actually raise graduate earnings, once you account for who they admit?** A value-added model on 1,869 colleges, an interactive dashboard, and statistical analyses of the Department of Education's [College Scorecard](https://collegescorecard.ed.gov/data/) (2022-23): 6,484 colleges and 75,572 degree programs.

**Live dashboard:** [is-college-worth-it.streamlit.app](https://is-college-worth-it.streamlit.app/)

## Key findings

| Question | Finding |
|---|---|
| **Which colleges add the most value?** | Student intake alone (income mix, selectivity, majors, size, region) predicts **75% of the variation** in graduate earnings. Babson, Bentley, Santa Clara and Holy Cross beat their predictions by **$27,000 to $45,000** a year. |
| **Is a private college worth the price?** | Private nonprofits cost about **$31,400 more per year**, but with the same major and degree their graduates earn only **$3,282 more** 4 years out. |
| **Do schools with more women pay off less?** | **$1,149 lower** earnings per 10 points more women, explained by major mix overall, but **a $3,817 gap remains at public colleges**. |
| **Do low income students do as well?** | Pell Grant graduates earn **about $3,000 less** in their first year than classmates with the same degree. |
| **Where is debt hardest to repay?** | Arts majors: Graphic Communications graduates owe about **91% of a year's pay**. |

![Dashboard](figures/app_value_added.png)

## What I built

- **Value-added model** ([notebook](notebooks/05_value_added_model.ipynb)): gradient boosting vs ridge regression with 5-fold cross-validation (R² 0.75 vs 0.66, mean absolute error $6,250). Scores use out-of-fold predictions, and the notebook documents where the rankings mislead, such as online adult programs ranking high.
- **Dashboard** ([code](app/streamlit_app.py)): search any college's actual vs predicted earnings, or compare earnings and debt by major and school type.
- **Gender and earnings analysis** ([R](analysis/04_gender_and_earnings.Rmd)): multiple regression and a hand written bootstrap showed a pooled near zero effect was two opposite effects canceling out across public and private colleges.

Analyses 0 to 4 were a five person team project for UCLA STATS 20 (Fall 2026): data cleaning by Adrien Chu, ROI by Nabil Danandeh, Pell gap and debt by Jeremiah David, and completion rates by Tyler Prellwitz. The value-added model and dashboard are my extensions.

Model details, every table and chart, the team analyses and limitations are in [docs/methodology.md](docs/methodology.md).

## Run it

```bash
pip install -r requirements.txt && streamlit run app/streamlit_app.py   # dashboard
pip install -r notebooks/requirements.txt                                 # rerun the model notebook
```

R analyses: open any file in `analysis/` in RStudio and click **Knit** (needs `tidyverse` and `rmarkdown`). All read the cleaned data in `data/clean/`.
