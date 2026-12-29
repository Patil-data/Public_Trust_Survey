# Who has lost trust in the press?

A public opinion study on 75,699 survey respondents (US General Social Survey, 1972-2024), using Python, SQL and Excel.

## Findings
- "Hardly any" confidence in the press rose from 14.5% (1973) to 55.0% (2024).
- The Republican-Democrat gap grew from 15 points (2000) to 45 points (2024).
- In 2024, party and distrust are clearly linked (chi-square 156.5, p < 0.001, Cramer's V 0.28).
- From 2000 to 2024, distrust rose most for the Supreme Court (+23 points) and Congress (+23 points).
- A logistic regression predicts distrust with ROC-AUC 0.65 and 61% accuracy (always guessing the larger class gives 54%). Useful, but modest.

![Press distrust by party](outputs/2_press_by_party.png)

## What is inside
| File | What it does |
|---|---|
| `extract_data.R` | Pulls 17 columns from the full GSS file |
| `etl.py` | Cleans and labels the data, loads SQLite (two tables) |
| `sql/queries.sql` | Joins, CTEs, `UNION ALL` and a window function |
| `analysis.py` | Charts (Matplotlib, Seaborn), chi-square test, logistic regression |
| `excel_dashboard.py` | Excel dashboard with `SUMIFS`, `COUNTIFS`, a year picker and a chart |
| `make_slides.py` | Five-slide client summary |

## Run it
```bash
pip install -r requirements.txt
python etl.py
python analysis.py
python excel_dashboard.py
python make_slides.py
```

## Limits
- Percentages use survey weights. The chi-square test and the model use unweighted rows and ignore the survey's clustering, so treat the p-value as optimistic.
- The survey moved partly online in 2021, which can affect comparisons over time.
- US data only. Links shown here are not proof of cause.

## Data source
General Social Survey, NORC at the University of Chicago (https://gss.norc.org), accessed through the `gssr` R package by Kieran Healy.

Built with help from an AI coding tool.
