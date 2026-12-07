# Skript 26: PA osakaal kaariese tugevuse ja kulumiskategooria järgi.

from pathlib import Path

import pandas as pd


# 1. Loeme kogu modelleerimise aluseks oleva hambatasandi andmestiku.
project_folder = Path(__file__).resolve().parent.parent
output_folder = project_folder / "results" / "eda"
teeth = pd.read_csv(
    project_folder / "data" / "processed" / "teeth_ml_with_caries_severity.csv",
    dtype=str, keep_default_na=False
)
teeth["periapical_lesion"] = teeth["periapical_lesion"].astype(int)


# 2. Loome samad kategooriad nagu skriptis 16.
teeth["severity_category"] = teeth["max_severity"]
teeth.loc[teeth["caries"] == "0", "severity_category"] = "no_caries"
is_molar = teeth["tooth_position"].str[2:].isin(["M1", "M2", "M3"])
teeth["wear_category"] = teeth["wear_grade"]
teeth.loc[~is_molar, "wear_category"] = "non_molar_0"

# Need järjekorrad on ainult tabelite loetavamaks järjestamiseks.
severity_order = {"no_caries": 0, "S": 1, "M": 2, "L": 3}
wear_order = {
    "non_molar_0": 0, "0": 1, "1": 2, "2": 3, "3": 4,
    "4": 5, "5": 6, "6": 7, "7": 8, "8": 9, "C": 10,
}
tables = {
    "pa_by_severity.csv": ["severity_category"],
    "pa_by_wear.csv": ["wear_category"],
    "pa_by_severity_and_wear.csv": ["severity_category", "wear_category"],
}


# 3. Loendame hambad ja PA-juhud ning arvutame PA protsendi.
output_folder.mkdir(parents=True, exist_ok=True)
for filename, columns in tables.items():
    summary = teeth.groupby(columns)["periapical_lesion"].agg(["count", "sum"]).reset_index()
    summary = summary.rename(columns={"count": "teeth", "sum": "pa_positive"})
    summary["pa_percent"] = (summary["pa_positive"] / summary["teeth"] * 100).round(2)

    sort_columns = []
    if "severity_category" in columns:
        summary["severity_order"] = summary["severity_category"].map(severity_order)
        sort_columns.append("severity_order")
    if "wear_category" in columns:
        summary["wear_order"] = summary["wear_category"].map(wear_order)
        sort_columns.append("wear_order")
    summary = summary.sort_values(sort_columns).drop(columns=sort_columns)

    # Väljundisse jäävad ainult kategooriad, hammaste arv, PA-juhtude arv ja protsent.
    summary.to_csv(output_folder / filename, index=False, encoding="utf-8-sig")
    print(filename)
    print(summary.to_string(index=False))
    print()
