# Skript 25: valitud logistilise regressiooni ja otsustuspuu lõpphindamine.

from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    precision_score,
    recall_score,
)


# 1. Loeme varem eraldatud treening- ja testandmed.
project_folder = Path(__file__).resolve().parent.parent
output_folder = project_folder / "results" / "modelling"
train = pd.read_csv(project_folder / "data" / "processed" / "pa_train.csv", dtype=str, keep_default_na=False)
test = pd.read_csv(project_folder / "data" / "processed" / "pa_test.csv", dtype=str, keep_default_na=False)

for data in [train, test]:
    data["periapical_lesion"] = data["periapical_lesion"].astype(int)
    if not data["periapical_lesion"].isin([0, 1]).all() or data["periapical_lesion"].nunique() != 2:
        raise ValueError("Treeningus ja testis peavad olema mõlemad PA klassid: 0 ja 1.")

person_columns = ["cemetery", "Nr"]
train_people = train[person_columns].drop_duplicates()
test_people = test[person_columns].drop_duplicates()
overlap = train_people.merge(test_people, on=person_columns)
if not overlap.empty:
    raise ValueError("Sama isik on nii treeningus kui ka testis.")


# 2. Kasutame varem valitud mudeleid ja kolme tunnusekomplekti.
models = {
    "logistic_regression": LogisticRegression(C=1, max_iter=2000),
    "decision_tree": DecisionTreeClassifier(max_depth=3, random_state=42),
}
feature_sets = {
    "severity": ["severity_category"],
    "wear": ["wear_category"],
    "combined": ["severity_category", "wear_category"],
}


# 3. Õpetame kogu treeningandmestikul ja hindame testandmetel.
result_rows = []
for model_name, model in models.items():
    for name, features in feature_sets.items():
        X_train = pd.get_dummies(train[features], dtype=int)
        X_test = pd.get_dummies(test[features], dtype=int)
        X_test = X_test.reindex(columns=X_train.columns, fill_value=0)

        model.fit(X_train, train["periapical_lesion"])
        predicted = model.predict(X_test)
        probabilities = model.predict_proba(X_test)[:, 1]
        actual = test["periapical_lesion"]

        # TN ja TP on õiged, FP ja FN valed ennustused.
        tn, fp, fn, tp = confusion_matrix(actual, predicted, labels=[0, 1]).ravel()
        result_rows.append({
            "model": model_name,
            "feature_set": name,
            "recall": recall_score(actual, predicted),
            "precision": precision_score(actual, predicted, zero_division=0),
            "average_precision": average_precision_score(actual, probabilities),
            "accuracy": accuracy_score(actual, predicted),
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
        })


# 4. Salvestame ja väljastame ainult tulemuste tabeli.
results = pd.DataFrame(result_rows)
output_folder.mkdir(parents=True, exist_ok=True)
results.to_csv(output_folder / "pa_final_evaluation_results.csv", index=False, encoding="utf-8-sig")
print(results.round(4).to_string(index=False))
