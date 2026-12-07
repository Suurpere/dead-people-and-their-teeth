# Skript 27: logistilise regressiooni L1, L2, C ja klassikaalude võrdlus.
# Lisakatse kasutab ainult treeningandmete olemasolevaid valideerimisosi.

from pathlib import Path

import pandas as pd
from sklearn import __version__
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, precision_score, recall_score


# l1_ratio valib siin regulariseerimise. See kasutus vajab scikit-learn 1.8 või uuemat.
sklearn_version = __version__.split(".")
if (int(sklearn_version[0]), int(sklearn_version[1])) < (1, 8):
    raise ValueError("See skript vajab scikit-learn 1.8 või uuemat. Uuenda scikit-learn teeki.")


# 1. Loeme treeningandmed ja varem määratud valideerimisosad.
project_folder = Path(__file__).resolve().parent.parent
output_folder = project_folder / "results" / "modelling"
train = pd.read_csv(project_folder / "data" / "processed" / "pa_train.csv", dtype=str, keep_default_na=False)
person_columns = ["cemetery", "Nr"]
tooth_columns = person_columns + ["tooth_position"]
train["periapical_lesion"] = train["periapical_lesion"].astype(int)


# 2. Määrame katsetatavad väärtused ja kolm tunnusekomplekti.
# l1_ratio=1 tähendab L1 ja l1_ratio=0 tähendab L2 regulariseerimist.
regularisations = {"L1": 1, "L2": 0}
C_values = [0.0001, 0.1, 1, 10, 100]
# None tähendab, et igal hambal on õpetamisel sama kaal.
class_weights = {"none": None, "balanced": "balanced"}
parameter_columns = ["regularisation", "C", "class_weight"]
number_of_settings = len(regularisations) * len(C_values) * len(class_weights)
feature_sets = {
    "severity": ["severity_category"],
    "wear": ["wear_category"],
    "combined": ["severity_category", "wear_category"],
}
metrics = ["recall", "precision", "average_precision", "accuracy"]
if not train["cv_fold"].isin(["1", "2", "3", "4", "5"]).all():
    raise ValueError("Treeninghambal puudub lubatud valideerimisosa number.")


# 3. Võrdleme kõiki seadistusi iga tunnusekomplektiga viies voorus.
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

    for name, features in feature_sets.items():
        X_fit = pd.get_dummies(fit[features], dtype=int)
        X_validation = pd.get_dummies(validation[features], dtype=int)
        X_validation = X_validation.reindex(columns=X_fit.columns, fill_value=0)

        for regularisation, l1_ratio in regularisations.items():
            for C in C_values:
                for weight_name, weight in class_weights.items():
                    # liblinear sobib mõlemale regulariseerimisele.
                    # balanced arvutab kaalud ainult selle vooru õppimisandmetest.
                    model = LogisticRegression(
                        C=C, l1_ratio=l1_ratio, class_weight=weight,
                        solver="liblinear", max_iter=2000, random_state=42
                    )
                    model.fit(X_fit, fit["periapical_lesion"])
                    probabilities = model.predict_proba(X_validation)[:, 1]
                    predicted = model.predict(X_validation)
                    actual = validation["periapical_lesion"]

                    result_rows.append({
                        "regularisation": regularisation,
                        "C": C,
                        "class_weight": weight_name,
                        "feature_set": name, "cv_fold": fold,
                        "recall": recall_score(actual, predicted),
                        "precision": precision_score(actual, predicted, zero_division=0),
                        "average_precision": average_precision_score(actual, probabilities),
                        "accuracy": accuracy_score(actual, predicted),
                    })
                    fold_predictions = validation[tooth_columns].copy()
                    fold_predictions["regularisation"] = regularisation
                    fold_predictions["C"] = C
                    fold_predictions["class_weight"] = weight_name
                    fold_predictions["feature_set"] = name
                    fold_predictions["pa_probability"] = probabilities
                    prediction_tables.append(fold_predictions)


# 4. Iga hammas peab saama iga seadistuse ja tunnusekomplektiga ühe ennustuse.
results = pd.DataFrame(result_rows)
predictions = pd.concat(prediction_tables, ignore_index=True)
expected_predictions = len(train) * len(feature_sets) * number_of_settings
if len(predictions) != expected_predictions or predictions.duplicated(parameter_columns + ["feature_set"] + tooth_columns).any():
    raise ValueError("Iga hammas peab saama iga seadistuse ja tunnusekomplektiga ühe valideerimisennustuse.")


# 5. Salvestame iga vooru tulemused ja viie vooru keskmised.
summary = results.groupby(parameter_columns + ["feature_set"], sort=False)[metrics].mean().reset_index()
mean_results = summary.copy()
mean_results["cv_fold"] = "mean"
results = pd.concat([results, mean_results], ignore_index=True)

output_folder.mkdir(parents=True, exist_ok=True)
results.to_csv(output_folder / "pa_logistic_balanced_cv_results.csv", index=False, encoding="utf-8-sig")
predictions[tooth_columns + parameter_columns + ["feature_set", "pa_probability"]].to_csv(
    output_folder / "pa_logistic_balanced_cv_predictions.csv", index=False, encoding="utf-8-sig"
)

print(summary.round(4).to_string(index=False))
