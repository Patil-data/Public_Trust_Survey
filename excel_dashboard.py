"""Step 3: build an Excel dashboard whose numbers are live formulas."""
import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

db = sqlite3.connect("survey.db")
rows = pd.read_sql("""
    SELECT r.year AS Year, r.party AS Party, r.education AS Education, r.age_group AS AgeGroup,
           r.weight AS Weight, (c.answer = 3) * r.weight AS DistrustWeight
    FROM confidence c JOIN respondents r ON r.respondent_id = c.respondent_id
    WHERE c.institution = 'Press' AND r.year >= 2000
    ORDER BY r.year
""", db)

wb = Workbook()
dash = wb.active
dash.title = "Dashboard"
data = wb.create_sheet("Data")
data.append(list(rows.columns))
for r in rows.itertuples(index=False):
    data.append([None if pd.isna(v) else v for v in r])
data.freeze_panes = "A2"
data.auto_filter.ref = data.dimensions
last = len(rows) + 1
col = lambda c: f"Data!${c}$2:${c}${last}"
YEAR, PARTY, EDU, AGE, W, DW = (col(c) for c in "ABCDEF")

bold, head = Font(bold=True), PatternFill("solid", fgColor="1F3864")
def header(row, values):
    for i, v in enumerate(values, 1):
        c = dash.cell(row, i, v)
        c.font, c.fill = Font(bold=True, color="FFFFFF"), head
        c.alignment = Alignment(horizontal="center", wrap_text=True)

dash["A1"] = 'Distrust of the press: % "hardly any" confidence (weighted)'
dash["A1"].font = Font(bold=True, size=14)
dash["A2"], dash["B2"] = "Pick a year:", 2024
dash["A2"].font = bold
dash["B2"].fill = PatternFill("solid", fgColor="FFF2CC")
years = sorted(rows.Year.unique())
pick = DataValidation(type="list", formula1='"' + ",".join(map(str, years)) + '"')
dash.add_data_validation(pick)
pick.add("B2")

def block(start, title, field, groups):
    header(start, [title, "% hardly any", "Responses"])
    for k, g in enumerate(groups, 1):
        r = start + k
        dash.cell(r, 1, g)
        dash.cell(r, 2, f'=IFERROR(SUMIFS({DW},{YEAR},$B$2,{field},A{r})/SUMIFS({W},{YEAR},$B$2,{field},A{r}),"-")').number_format = "0.0%"
        dash.cell(r, 3, f"=COUNTIFS({YEAR},$B$2,{field},A{r})")

block(4, "Party", PARTY, ["Democrat", "Independent", "Republican"])
block(9, "Education", EDU, ["Less than high school", "High school", "Associate", "Bachelor", "Graduate"])
block(16, "Age group", AGE, ["18-29", "30-44", "45-64", "65+"])

header(22, ["Year", "Democrat", "Independent", "Republican"])
for k, y in enumerate(years, 23):
    dash.cell(k, 1, int(y))
    for j, letter in enumerate("BCD", 2):
        dash.cell(k, j, f"=IFERROR(SUMIFS({DW},{YEAR},$A{k},{PARTY},{letter}$22)/SUMIFS({W},{YEAR},$A{k},{PARTY},{letter}$22),0)").number_format = "0.0%"

chart = LineChart()
chart.title, chart.y_axis.title, chart.height, chart.width = "Trend by party", "% hardly any", 9, 18
end = 22 + len(years)
chart.add_data(Reference(dash, min_col=2, max_col=4, min_row=22, max_row=end), titles_from_data=True)
chart.set_categories(Reference(dash, min_col=1, min_row=23, max_row=end))
for s, color in zip(chart.series, ["2166AC", "7F7F7F", "B2182B"]):
    s.graphicalProperties.line.solidFill = color
chart.x_axis.delete = chart.y_axis.delete = False
chart.y_axis.number_format = "0%"
dash.add_chart(chart, "F4")
for c, w in zip("ABCD", [24, 15, 14, 14]):
    dash.column_dimensions[c].width = w
wb.save("outputs/press_trust_dashboard.xlsx")
