# Skript 15: lisame säilinud hammaste ML-tabelile suurima kaariese tugevuse.

from pathlib import Path

import pandas as pd


# 1. Loeme skriptide 10 ja 14 tulemused.
project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "data" / "processed"
teeth = pd.read_csv(data_folder / "teeth_ml.csv", dtype=str, keep_default_na=False)
inventory = pd.read_csv(data_folder / "teeth_inventory.csv", dtype=str, keep_default_na=False)
severity = pd.read_csv(data_folder / "caries_severity_by_tooth.csv", dtype=str, keep_default_na=False)
issues = pd.read_csv(data_folder / "caries_severity_issues_to_validate.csv", dtype=str, keep_default_na=False)
tooth_columns = ["cemetery", "Nr", "tooth_position"]
model_columns = ["caries", "wear_grade", "periapical_lesion"]
confirmed_exceptions = [("Jakobi", "1", "ULM1"), ("Kodavere", "30", "LRM2")]
if not issues.empty:
    raise ValueError("Kaariese tugevuse kontrollfailis on lahendamata kirjeid. Vaata skripti 14 tulemusi.")


# 2. ML-tabeli hambad ja põhiandmed peavad vastama kontrollitud inventarile.
expected = inventory.loc[inventory["preservation_harmonised"] == "1", tooth_columns + model_columns]
comparison = teeth.merge(expected, on=tooth_columns, how="outer", suffixes=("", "_inventory"),
                         validate="one_to_one", indicator=True)
if not comparison["_merge"].eq("both").all():
    raise ValueError("ML-tabeli hambad ei vasta inventari säilinud hammastele.")
for column in model_columns:
    if not comparison[column].eq(comparison[column + "_inventory"]).all():
        raise ValueError(f"ML-tabeli ja inventari {column} väärtused ei vasta teineteisele.")


# 3. Tugevustabel peab sisaldama täpselt kõiki kaariesega hambaid.
positive_keys = teeth.loc[teeth["caries"] == "1", tooth_columns]
coverage = positive_keys.merge(severity[tooth_columns], on=tooth_columns, how="outer",
                               validate="one_to_one", indicator=True)
if not coverage["_merge"].eq("both").all():
    raise ValueError("Tugevustabeli hambad ei vasta täpselt ML-tabeli kaariesega hammastele.")
if not severity["max_severity"].isin(["S", "M", "L"]).all():
    raise ValueError("Kaariesega hambal puudub lubatud tugevusaste.")

teeth = teeth.merge(severity[tooth_columns + ["max_severity"]], on=tooth_columns,
                    how="left", validate="one_to_one")
# Kaarieseta hambal ei ole kahjustuse tugevust hinnata; tema väli jääb tühjaks.
teeth["max_severity"] = teeth["max_severity"].fillna("")


# 4. Kontrollime C ja tugevuse kombinatsioone ka pärast tabelite ühendamist.
for _, row in teeth.loc[teeth["wear_grade"] == "C"].iterrows():
    key = (row["cemetery"], row["Nr"], row["tooth_position"])
    if key in confirmed_exceptions:
        if row["max_severity"] != "M":
            raise ValueError(f"Kinnitatud C/M erandi tugevus on muutunud: {key}.")
    elif row["max_severity"] != "L":
        raise ValueError(f"Leiti kinnitamata C ja tugevuse kombinatsioon: {key}.")

for cemetery, nr, position in confirmed_exceptions:
    part = teeth.loc[(teeth["cemetery"] == cemetery) & (teeth["Nr"] == nr) & (teeth["tooth_position"] == position)]
    if len(part) != 1 or not part["caries"].eq("1").all() or not part["wear_grade"].eq("C").all() or not part["max_severity"].eq("M").all():
        raise ValueError(f"Kinnitatud C/M erand ei vasta oodatule: {cemetery}, {nr}, {position}.")


# 5. Salvestame ühe tugevuseveeruga valmistabeli.
output_columns = tooth_columns + model_columns + ["max_severity"]
output_file = data_folder / "teeth_ml_with_caries_severity.csv"
teeth[output_columns].to_csv(output_file, index=False, encoding="utf-8-sig")

print("ML-tabeli mõõtmed:", teeth[output_columns].shape)
print("Kaariesega hambaid koos tugevusega:", len(severity))
print("Kaarieseta hambaid tühja tugevuseväljaga:", teeth["caries"].eq("0").sum())
print("Salvestatud:", output_file)
