"""Step 1: clean the raw survey file and load it into a SQLite database."""
import sqlite3
import pandas as pd

LABELS = {
    "sex": {1: "Male", 2: "Female"},
    "race": {1: "White", 2: "Black", 3: "Other"},
    "education": {0: "Less than high school", 1: "High school", 2: "Associate",
                  3: "Bachelor", 4: "Graduate"},
    # partyid runs from 0 (strong Democrat) to 6 (strong Republican); 7 = other party
    "party": {0: "Democrat", 1: "Democrat", 2: "Independent", 3: "Independent",
              4: "Independent", 5: "Republican", 6: "Republican", 7: "Other"},
}
INSTITUTIONS = {
    "conpress": "Press", "confed": "Federal government", "conlegis": "Congress",
    "consci": "Science", "conmedic": "Medicine", "coneduc": "Education",
    "conbus": "Major companies", "conjudge": "Supreme Court", "conarmy": "Military",
}

raw = pd.read_csv("data/gss_subset.csv")

people = pd.DataFrame({
    "respondent_id": range(1, len(raw) + 1),
    "year": raw["year"].astype(int),
    "age": raw["age"],
    "sex": raw["sex"].map(LABELS["sex"]),
    "race": raw["race"].map(LABELS["race"]),
    "education": raw["degree"].map(LABELS["education"]),
    "party": raw["partyid"].map(LABELS["party"]),
    "weight": raw["wtssps"],          # survey weight: makes the sample match the population
})
people["age_group"] = pd.cut(people["age"], [17, 29, 44, 64, 120],
                             labels=["18-29", "30-44", "45-64", "65+"]).astype(object)

# One row per person per institution they were asked about.
# Answers: 1 = a great deal, 2 = only some, 3 = hardly any.
answers = raw[list(INSTITUTIONS)].assign(respondent_id=people["respondent_id"])
answers = answers.melt("respondent_id", var_name="code", value_name="answer").dropna()
answers["institution"] = answers["code"].map(INSTITUTIONS)
answers = answers[["respondent_id", "institution", "answer"]].astype({"answer": int})

with sqlite3.connect("survey.db") as db:
    people.to_sql("respondents", db, if_exists="replace", index=False)
    answers.to_sql("confidence", db, if_exists="replace", index=False)
    db.execute("CREATE UNIQUE INDEX ix_resp ON respondents(respondent_id)")
    db.execute("CREATE INDEX ix_conf ON confidence(institution, respondent_id)")

print(f"respondents: {len(people):,} | answers: {len(answers):,}")
