"""Step 2: run the SQL, draw charts, test differences and fit a predictive model."""
import json
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy.stats import chi2_contingency
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

COLORS = {"Democrat": "#2166ac", "Independent": "#7f7f7f", "Republican": "#b2182b"}
db = sqlite3.connect("survey.db")

# Each query in the .sql file starts with "-- name: something"
results = {}
for block in open("sql/queries.sql").read().split("-- name: ")[1:]:
    name, sql = block.split("\n", 1)
    results[name] = pd.read_sql(sql, db)
    results[name].to_csv(f"outputs/{name}.csv", index=False)

sns.set_theme(style="whitegrid")

def save(filename):
    plt.tight_layout()
    plt.savefig(f"outputs/{filename}", dpi=150)
    plt.close()

t = results["press_by_year"]
plt.figure(figsize=(10, 5))
plt.plot(t.year, t.pct_hardly_any, marker="o", color="#222")
plt.title('Americans with "hardly any" confidence in the press')
plt.ylabel("% (weighted)")
save("1_press_trend.png")

p = results["press_by_party"]
plt.figure(figsize=(10, 5))
sns.lineplot(data=p, x="year", y="pct_hardly_any", hue="party", palette=COLORS, marker="o")
plt.title("The same measure, split by party")
plt.ylabel('% "hardly any" (weighted)')
save("2_press_by_party.png")

i = results["institutions_change"]
plt.figure(figsize=(10, 5))
sns.barplot(data=i, x="change_points", y="institution", color="#4c72b0")
plt.title('Change in "hardly any" confidence, 2000 to 2024')
plt.xlabel("Percentage points")
plt.ylabel("")
save("3_institutions_change.png")

# Data for tests and the model: press answers since 2000
df = pd.read_sql("""
    SELECT r.year, r.age, r.sex, r.race, r.education, r.party, (c.answer = 3) AS distrust
    FROM confidence c JOIN respondents r ON r.respondent_id = c.respondent_id
    WHERE c.institution = 'Press' AND r.year >= 2000
""", db).dropna()

# Chi-square: is distrust linked to party in 2024?  (unweighted counts)
d24 = df[(df.year == 2024) & (df.party != "Other")]
table = pd.crosstab(d24.party, d24.distrust)
chi2, p_value, dof, _ = chi2_contingency(table)
cramers_v = (chi2 / (table.values.sum() * (min(table.shape) - 1))) ** 0.5

# Logistic regression: predict "hardly any" confidence in the press
X, y = df.drop(columns="distrust"), df["distrust"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
cats = ["sex", "race", "education", "party"]
model = Pipeline([
    ("prep", ColumnTransformer([
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), cats),
        ("num", StandardScaler(), ["year", "age"]),
    ])),
    ("clf", LogisticRegression(max_iter=1000)),
])
model.fit(X_train, y_train)
prob = model.predict_proba(X_test)[:, 1]
auc = roc_auc_score(y_test, prob)
accuracy = ((prob >= 0.5) == y_test).mean()
baseline = max(y_test.mean(), 1 - y_test.mean())

names = [n.split("__")[1] for n in model["prep"].get_feature_names_out()]
odds = pd.Series(model["clf"].coef_[0], index=names).pipe(lambda s: s.apply(lambda v: 2.718281828 ** v))
odds.sort_values(ascending=False).round(2).to_csv("outputs/model_odds_ratios.csv", header=["odds_ratio"])

summary = {
    "respondents": int(pd.read_sql("SELECT COUNT(*) n FROM respondents", db).n[0]),
    "first_year": int(t.year.min()), "last_year": int(t.year.max()),
    "distrust_first": float(t.pct_hardly_any.iloc[0]), "distrust_last": float(t.pct_hardly_any.iloc[-1]),
    "party_2024": p[p.year == 2024].set_index("party").pct_hardly_any.to_dict(),
    "party_2000": p[p.year == 2000].set_index("party").pct_hardly_any.to_dict(),
    "chi2_2024": round(float(chi2), 1), "p_value": float(p_value), "cramers_v": round(float(cramers_v), 2),
    "model_rows": int(len(df)), "auc": round(float(auc), 3),
    "accuracy": round(float(accuracy), 3), "baseline": round(float(baseline), 3),
}
json.dump(summary, open("outputs/summary.json", "w"), indent=2)
print(json.dumps(summary, indent=2))
for k, v in results.items():
    if k != "press_by_party":
        print("\n", k, "\n", v.tail(9).to_string(index=False))
print(odds.sort_values().round(2))
