# Skript 16: valmistame ette isikupõhise treeningu, testi ja ristvalideerimise.

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedGroupKFold


# 1. Loeme skriptis 15 kontrollitud andmed.
project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "data" / "processed"
teeth = pd.read_csv(data_folder / "teeth_ml_with_caries_severity.csv", dtype=str, keep_default_na=False)
person_columns = ["cemetery", "Nr"]
teeth["caries"] = teeth["caries"].astype(int)
teeth["periapical_lesion"] = teeth["periapical_lesion"].astype(int)


# 2. Loome mudeli kategooriad.
is_molar = teeth["tooth_position"].str[2:].isin(["M1", "M2", "M3"])
positive = teeth["caries"] == 1
teeth["wear_category"] = teeth["wear_grade"]
teeth.loc[~is_molar, "wear_category"] = "non_molar_0"
teeth["severity_category"] = teeth["max_severity"]
teeth.loc[~positive, "severity_category"] = "no_caries"


# 3. Jagame isikud treeninguks ja testiks. Sama isiku hambad jäävad kokku.
people = teeth.groupby(person_columns)["periapical_lesion"].max().reset_index()
people = people.rename(columns={"periapical_lesion": "has_pa"})
# has_pa tasakaalustab jaotust; seda ei kasutata mudeli sisendina.
strata = people["cemetery"] + "_" + people["has_pa"].astype(str)
train_people, test_people = train_test_split(
    people, test_size=0.2, random_state=42, stratify=strata
)
train = teeth.merge(train_people[person_columns], on=person_columns, validate="many_to_one")
test = teeth.merge(test_people[person_columns], on=person_columns, validate="many_to_one")

overlap = train_people[person_columns].merge(test_people[person_columns], on=person_columns)
if not overlap.empty:
    raise ValueError("Sama isik on nii treeningus kui ka testis.")
if len(train) + len(test) != len(teeth):
    raise ValueError("Mõni hammas jäi andmejaotusest välja.")
if train["periapical_lesion"].nunique() != 2 or test["periapical_lesion"].nunique() != 2:
    raise ValueError("Treeningus või testis puudub üks PA klass.")


# 4. Määrame viis isikupõhist ristvalideerimisosa ainult treeningandmetele.
# Säilitame senise rühmade nummerdamise, et valideerimisosad ei muutuks.
groups = pd.factorize(train["cemetery"] + "_" + train["Nr"])[0]
cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
train["cv_fold"] = ""

for fold, (fit_rows, validation_rows) in enumerate(
    cv.split(train, train["periapical_lesion"], groups=groups), start=1
):
    if train.iloc[fit_rows]["periapical_lesion"].nunique() != 2:
        raise ValueError("Ristvalideerimise treeninguosas puudub üks PA klass.")
    if train.iloc[validation_rows]["periapical_lesion"].nunique() != 2:
        raise ValueError("Ristvalideerimise valideerimisosas puudub üks PA klass.")
    train.loc[validation_rows, "cv_fold"] = str(fold)

if train["cv_fold"].eq("").any():
    raise ValueError("Mõni treeninghammas ei saanud valideerimisosa.")
if train.groupby(person_columns)["cv_fold"].nunique().max() != 1:
    raise ValueError("Sama isiku hambad sattusid eri valideerimisosadesse.")


# 5. Salvestame ainult vajalikud veerud; cv_fold jääb treeningtabelisse.
# caries taastatakse skriptis 17 kategooriast no_caries / S / M / L.
output_columns = person_columns + ["tooth_position", "wear_category", "severity_category", "periapical_lesion"]
train[output_columns + ["cv_fold"]].to_csv(data_folder / "pa_train.csv", index=False, encoding="utf-8-sig")
test[output_columns].to_csv(data_folder / "pa_test.csv", index=False, encoding="utf-8-sig")


# 6. Kuvame jaotuse kokkuvõtte.
summary = pd.DataFrame({
    "split": ["train", "test"],
    "individuals": [len(train_people), len(test_people)],
    "teeth": [len(train), len(test)],
    "pa_positive": [train["periapical_lesion"].sum(), test["periapical_lesion"].sum()],
    "pa_percent": [round(train["periapical_lesion"].mean() * 100, 2),
                   round(test["periapical_lesion"].mean() * 100, 2)],
})
print(summary.to_string(index=False))
print("Sama isiku kattumisi treeningu ja testi vahel:", len(overlap))
print("Isikupõhiseid ristvalideerimisosi:", train["cv_fold"].nunique())
print("Salvestatud:", data_folder / "pa_train.csv")
print("Salvestatud:", data_folder / "pa_test.csv")
