# Skript 19: Otsustusmets parameetrite võrdlus for-tsüklitega.
# Lisakatsed kasutavad ainult treeningandmete olemasolevaid valideerimisosi.

from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, average_precision_score, precision_score, recall_score


# 1. Loeme treeningandmed.
project_folder = Path(__file__).resolve().parent.parent
output_folder = project_folder / "results" / "modelling"
train = pd.read_csv(project_folder / "data" / "processed" / "pa_train.csv", dtype=str, keep_default_na=False)
person_columns = ["cemetery", "Nr"]
tooth_columns = person_columns + ["tooth_position"]
train["periapical_lesion"] = train["periapical_lesion"].astype(int)


# 2. Siin saab muuta automaatselt proovitavaid väärtusi.
n_estimators_values = [50, 100, 200, 300, 600]
max_depth_values = [4, 6, 10, 20]
parameter_columns = ['n_estimators', 'max_depth']
number_of_settings = len(n_estimators_values) * len(max_depth_values)
feature_sets = {
    "severity": ["severity_category"],
    "wear": ["wear_category"],
    "combined": ["severity_category", "wear_category"],
}
metrics = ["recall", "precision", "average_precision", "accuracy"]
if not train["cv_fold"].isin(["1", "2", "3", "4", "5"]).all():
    raise ValueError("Treeninghambal puudub lubatud valideerimisosa number.")


# 3. Võrdleme parameetreid iga tunnusekomplektiga viies voorus.
result_rows = []
prediction_tables = []
for fold in range(1, 6):
    validation_mask = train["cv_fold"] == str(fold)
    fit = train.loc[~validation_mask]
    validation = train.loc[validation_mask]

    fit_people = fit[person_columns].drop_duplicates()
    validation_people = validation[person_columns].drop_duplicates()
    overlap = fit_people.merge(validation_people, on=person_columns)
    if not overlap.empty:
        raise ValueError("Sama isik on vooru õppimis- ja valideerimisosas.")
    if fit["periapical_lesion"].nunique() != 2 or validation["periapical_lesion"].nunique() != 2:
        raise ValueError("Vooru õppimis- või valideerimisosas puudub üks PA klass.")

    for n_estimators in n_estimators_values:
        for max_depth in max_depth_values:
            for name, features in feature_sets.items():
                X_fit = pd.get_dummies(fit[features], dtype=int)
                X_validation = pd.get_dummies(validation[features], dtype=int)
                X_validation = X_validation.reindex(columns=X_fit.columns, fill_value=0)

                model = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=42)
                model.fit(X_fit, fit["periapical_lesion"])
                probabilities = model.predict_proba(X_validation)[:, 1]
                predicted = model.predict(X_validation)
                actual = validation["periapical_lesion"]

                result_rows.append({
                    "n_estimators": n_estimators,
                    "max_depth": max_depth,
                    "feature_set": name, "cv_fold": fold,
                    "recall": recall_score(actual, predicted),
                    "precision": precision_score(actual, predicted, zero_division=0),
                    "average_precision": average_precision_score(actual, probabilities),
                    "accuracy": accuracy_score(actual, predicted),
                })
                fold_predictions = validation[tooth_columns].copy()
                fold_predictions["n_estimators"] = n_estimators
                fold_predictions["max_depth"] = max_depth
                fold_predictions["feature_set"] = name
                fold_predictions["pa_probability"] = probabilities
                prediction_tables.append(fold_predictions)


# 4. Iga hammas peab saama iga seadistuse ja tunnusekomplektiga ühe ennustuse.
results = pd.DataFrame(result_rows)
predictions = pd.concat(prediction_tables, ignore_index=True)
expected_predictions = len(train) * len(feature_sets) * number_of_settings
if len(predictions) != expected_predictions or predictions.duplicated(parameter_columns + ["feature_set"] + tooth_columns).any():
    raise ValueError("Iga hammas peab saama iga seadistuse ja tunnusekomplektiga ühe valideerimisennustuse.")


# 5. Salvestame kõik voorud ja iga seadistuse viie vooru keskmised.
summary = results.groupby(parameter_columns + ["feature_set"], sort=False)[metrics].mean().reset_index()
mean_results = summary.copy()
mean_results["cv_fold"] = "mean"
results = pd.concat([results, mean_results], ignore_index=True)

output_folder.mkdir(parents=True, exist_ok=True)
results.to_csv(output_folder / "pa_forest_parameter_cv_results.csv", index=False, encoding="utf-8-sig")
predictions[tooth_columns + parameter_columns + ["feature_set", "pa_probability"]].to_csv(
    output_folder / "pa_forest_parameter_cv_predictions.csv", index=False, encoding="utf-8-sig"
)

print(summary.round(4).to_string(index=False))
