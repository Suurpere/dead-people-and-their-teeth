# Skript 28: koondame katsete keskmised ja standardhälbed ühte tabelisse.
# Kasutame salvestatud voorutulemusi; standardhälve ei ole usaldusvahemik.

from pathlib import Path

import pandas as pd


# 1. Määrame skriptide 17–24 ja 27 tulemuste failid.
project_folder = Path(__file__).resolve().parent.parent
results_folder = project_folder / "results" / "modelling"
output_file = results_folder / "pa_experiment_summary.csv"
files = {
    "pa_tree_parameter_cv_results.csv": "decision_tree",
    "pa_logistic_parameter_cv_results.csv": "logistic_regression",
    "pa_forest_parameter_cv_results.csv": "random_forest",
    "pa_svm_parameter_cv_results.csv": "svm_linear",
    "pa_knn_parameter_cv_results.csv": "knn",
    "pa_hist_gradient_boosting_parameter_cv_results.csv": "hist_gradient_boosting",
    "pa_svm_rbf_parameter_cv_results.csv": "svm_rbf",
    "pa_svm_polynomial_parameter_cv_results.csv": "svm_polynomial",
    "pa_logistic_balanced_cv_results.csv": "logistic_regression",
}

# Need on mudeliskriptides fikseeritud parameetrid.
fixed_parameters = {
    "decision_tree": ["random_state=42"],
    "logistic_regression": ["max_iter=2000"],
    "random_forest": ["random_state=42"],
    "svm_linear": ["kernel=linear"],
    "knn": [],
    "hist_gradient_boosting": ["max_iter=200", "max_leaf_nodes=15", "random_state=42"],
    "svm_rbf": ["kernel=rbf"],
    "svm_polynomial": ["kernel=poly", "gamma=auto"],
}
parameter_columns = [
    "n_estimators", "max_depth", "C", "n_neighbors", "learning_rate",
    "gamma", "degree", "regularisation", "solver", "random_state",
]
metrics = ["recall", "precision", "average_precision"]
output_columns = [
    "phase", "model", "parameters", "feature_set",
    "recall", "recall_std", "precision", "precision_std",
    "average_precision", "average_precision_std",
]


# 2. Loeme iga faili viie vooru tulemused ja arvutame nende kokkuvõtte.
rows = []
for filename, model_name in files.items():
    path = results_folder / filename
    if not path.exists():
        raise FileNotFoundError(f"Puudub {filename}. Käivita enne vastav mudeliskript.")
    table = pd.read_csv(path, dtype={"cv_fold": str}, keep_default_na=False)
    table = table.loc[table["cv_fold"] != "mean"].copy()
    if table.empty:
        raise ValueError(f"Failis {filename} puuduvad voorutulemused. Standardhälbe jaoks on vaja viit vooru.")
    if not table["cv_fold"].isin(["1", "2", "3", "4", "5"]).all():
        raise ValueError(f"Failis {filename} on ootamatu valideerimisosa number.")

    # Vanemas skriptis 27 oli C=1; uuemas loeme C tulemuste failist.
    if filename == "pa_logistic_balanced_cv_results.csv":
        if "class_weight" not in table.columns:
            raise ValueError("Puudub class_weight veerg. Käivita enne uuendatud skript 27.")
        if not table["class_weight"].isin(["none", "balanced"]).all():
            raise ValueError("Skripti 27 tulemuste failis on ootamatu class_weight väärtus.")
        if "C" not in table.columns:
            table["C"] = 1
        if "regularisation" in table.columns:
            table["solver"] = "liblinear"
            table["random_state"] = 42

    group_columns = ["feature_set"]
    for column in parameter_columns + ["class_weight"]:
        if column in table.columns:
            group_columns.append(column)

    grouped = table.groupby(group_columns, sort=False)
    if table.duplicated(group_columns + ["cv_fold"]).any() or not grouped["cv_fold"].nunique().eq(5).all():
        raise ValueError(f"Failis {filename} peab igal seadistusel olema täpselt viis erinevat vooru.")

    means = grouped[metrics].mean().reset_index()
    deviations = grouped[metrics].std().reset_index()
    deviations = deviations.rename(columns={
        "recall": "recall_std",
        "precision": "precision_std",
        "average_precision": "average_precision_std",
    })
    table = means.merge(deviations, on=group_columns, validate="one_to_one")

    for index, row in table.iterrows():
        parts = []
        for column in parameter_columns:
            if column in table.columns:
                value = str(row[column])
                # 1.0 ja 1 tähistavad sama parameetriväärtust.
                if value.endswith(".0"):
                    value = value[:-2]
                parts.append(f"{column}={value}")
        parts = parts + fixed_parameters[model_name]
        name = model_name
        if "class_weight" in table.columns and row["class_weight"] == "balanced":
            name = "logistic_regression_balanced"
            parts.append("class_weight=balanced")

        rows.append({
            "phase": "additional_cv_after_test",
            "model": name,
            "parameters": "; ".join(parts),
            "feature_set": row["feature_set"],
            "recall": row["recall"],
            "recall_std": row["recall_std"],
            "precision": row["precision"],
            "precision_std": row["precision_std"],
            "average_precision": row["average_precision"],
            "average_precision_std": row["average_precision_std"],
        })


# 3. Säilitame varem dokumenteeritud algsete katsete read, kui need on olemas.
summary = pd.DataFrame(rows, columns=output_columns)
if output_file.exists():
    # Kui algkatsete standardhälbeid pole salvestatud, jäävad need väljad tühjaks.
    previous = pd.read_csv(output_file)
    previous = previous.loc[previous["phase"] == "initial_cv"].reindex(columns=output_columns)
    summary = pd.concat([previous, summary], ignore_index=True)

# Sama kaaludeta C=1 katse võib tulla skriptidest 18 ja 27.
summary = summary.drop_duplicates(subset=["phase", "model", "parameters", "feature_set"], keep="last")
summary = summary.sort_values(["phase", "model", "parameters", "feature_set"])


# 4. Salvestame ja väljastame keskmised ning voorude standardhälbed.
summary.to_csv(output_file, index=False, encoding="utf-8-sig")
print(summary.round(4).fillna("").to_string(index=False))
