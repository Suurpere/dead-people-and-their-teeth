# Skript 29: PA seoste ja logistilise regressiooni tulemuste joonised.
# Loeme olemasolevaid andmeid ja tulemusi; mudeleid uuesti ei õpetata.

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


# 1. Loeme andmestiku ning skriptide 18 ja 25 tulemused.
project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "data" / "processed"
model_folder = project_folder / "results" / "modelling"
figure_folder = project_folder / "results" / "figures"

teeth = pd.read_csv(
    data_folder / "teeth_ml_with_caries_severity.csv",
    dtype=str, keep_default_na=False,
)
cv = pd.read_csv(
    model_folder / "pa_logistic_parameter_cv_results.csv",
    dtype={"cv_fold": str}, keep_default_na=False,
)
final = pd.read_csv(model_folder / "pa_final_evaluation_results.csv")

teeth["periapical_lesion"] = teeth["periapical_lesion"].astype(int)
teeth["severity_category"] = teeth["max_severity"]
teeth.loc[teeth["caries"] == "0", "severity_category"] = "no_caries"
is_molar = teeth["tooth_position"].str[2:].isin(["M1", "M2", "M3"])
teeth["wear_category"] = teeth["wear_grade"]
teeth.loc[~is_molar, "wear_category"] = "non_molar_0"

# Kasutame kaaludeta C=1 mudeli viit vooru, jättes keskmiste read välja.
feature_order = ["severity", "wear", "combined"]
cv = cv.loc[(cv["C"] == 1) & (cv["cv_fold"] != "mean")].copy()
if (
    len(cv) != 15
    or not cv["feature_set"].isin(feature_order).all()
    or not cv["cv_fold"].isin(["1", "2", "3", "4", "5"]).all()
    or cv.duplicated(["feature_set", "cv_fold"]).any()
):
    raise ValueError("Skripti 18 tulemustes peab C=1 mudelil olema iga tunnusekomplektiga viis vooru.")

final = final.loc[
    (final["model"] == "logistic_regression") & (final["feature_set"] == "combined")
]
if len(final) != 1:
    raise ValueError("Skripti 25 tulemustest puudub logistilise regressiooni combined-rida või see kordub.")

figure_folder.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.size": 11, "axes.titlesize": 15, "axes.labelsize": 11})
severity_order = ["no_caries", "S", "M", "L"]
severity_labels = ["Kaarieseta", "S", "M", "L"]
wear_order = [str(i) for i in range(9)] + ["C"]


# 2. Neli tulpdiagrammi: kulumine, kaaries, tugevus ja kaarieseta purihambad.
plots = [
    (
        teeth.loc[is_molar], "wear_grade", wear_order, wear_order,
        "Hambajuure tühimikega purihammaste osakaal kulumiskoodi järgi",
        "Kulumiskood", "29_01_pa_by_molar_wear.png",
    ),
    (
        teeth, "caries", ["0", "1"], ["Kaarieseta", "Kaariesega"],
        "Hambajuure tühimikega hammaste osakaal kaariese staatuse järgi",
        "Kaariese staatus", "29_02_pa_by_caries.png",
    ),
    (
        teeth, "severity_category", severity_order, severity_labels,
        "Hambajuure tühimikega hammaste osakaal kaariese tugevuse järgi",
        "Hamba suurim kaariese tugevus", "29_03_pa_by_severity.png",
    ),
    (
        teeth.loc[is_molar & (teeth["caries"] == "0")],
        "wear_grade", wear_order[:-1], wear_order[:-1],
        "Hambajuure tühimikega, kuid kaarieseta purihammaste osakaal kulumisastme järgi",
        "Kulumisaste", "29_05_pa_by_wear_without_caries.png",
    ),
]

for data, column, order, labels, title, xlabel, filename in plots:
    table = data.groupby(column)["periapical_lesion"].agg(["count", "sum"])
    table = table.reindex(order)
    table["percent"] = table["sum"] / table["count"] * 100

    positions = list(range(len(order)))
    if column == "wear_grade":
        colours = ["#ab5477"] * len(order)  # Kulumine
    else:
        colours = ["#54ab88"] * len(order)  # Kaaries
    note = "Silt: Hambajuure tühimikuga hammaste osakaal ja arv / kõik antud kulumusega hambad."
    if "C" in order:
        positions[-1] += 0.5
        colours[-1] = "#BC7042"
        note += "\nC - kulumust ei saa kaariese põhjustatud kroonikahjustuse tõttu hinnata; see ei ole kulumisaste."

    fig, ax = plt.subplots(figsize=(11.5, 6.5))
    ax.bar(positions, table["percent"], color=colours, width=0.65)
    for position, category in zip(positions, order):
        row = table.loc[category]
        if pd.isna(row["count"]) or row["count"] == 0:
            text = "Hambaid pole"
            height = 1
        else:
            text = f"{row['percent']:.1f}%\n{int(row['sum'])}/{int(row['count'])}"
            height = row["percent"] + 1.5
        ax.text(position, height, text, ha="center", va="bottom", fontsize=10)

    ax.set_xticks(positions, labels)
    ax.set_xlabel(xlabel, labelpad=12)
    ax.set_ylabel("Tühimikuga hammaste osakaal (%)")
    ax.set_ylim(0, 100)
    ax.set_title(title, pad=18)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#E2E5E8")
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.02, 0.025, note, fontsize=9, va="bottom")
    fig.tight_layout(rect=[0, 0.13, 1, 1])
    fig.savefig(figure_folder / filename, dpi=300, facecolor="white")
    plt.close(fig)


# 3. Soojuskaart: kaariese tugevus ja kulumiskategooria koos.
joint = teeth.groupby(["severity_category", "wear_category"])["periapical_lesion"]
joint = joint.agg(["count", "sum"]).reset_index()
joint["percent"] = joint["sum"] / joint["count"] * 100
heatmap_order = ["non_molar_0"] + wear_order
percent = joint.pivot(index="severity_category", columns="wear_category", values="percent")
counts = joint.pivot(index="severity_category", columns="wear_category", values="count")
positive = joint.pivot(index="severity_category", columns="wear_category", values="sum")
percent = percent.reindex(index=severity_order, columns=heatmap_order)
counts = counts.reindex(index=severity_order, columns=heatmap_order)
positive = positive.reindex(index=severity_order, columns=heatmap_order)

cmap = plt.get_cmap("YlOrRd").copy()
cmap.set_bad("#E5E7E9")
fig, ax = plt.subplots(figsize=(14.5, 7))
image = ax.imshow(percent, cmap=cmap, vmin=0, vmax=100, aspect="auto")
ax.set_xticks(range(len(heatmap_order)), ["Mittepurihambad"] + wear_order, fontsize=9)
ax.set_yticks(range(len(severity_order)), severity_labels)
ax.set_xlabel("Kulumiskategooria (0–8 ja C: purihambad)", labelpad=12)
ax.set_ylabel("Hamba suurim kaariese tugevus")
ax.set_title("Tühimikega hammaste osakaal kaariese tugevuse ja kulumiskategooria järgi", pad=18)
fig.colorbar(image, ax=ax, label="Tühimikega hammaste osakaal (%)", pad=0.02)

for i in range(len(severity_order)):
    for j in range(len(heatmap_order)):
        value = percent.iloc[i, j]
        if pd.isna(value):
            text = "—"
            colour = "#60666B"
        else:
            text = f"{value:.1f}%\n{int(positive.iloc[i, j])}/{int(counts.iloc[i, j])}"
            colour = "white" if value >= 55 else "black"
        ax.text(j, i, text, ha="center", va="center", color=colour, fontsize=9)

fig.text(
    0.02, 0.025,
    "Silt: Tühimikega hammaste osakaal ja arv / rühma hammaste koguarv. Hall lahter ja kriips: kombinatsioonis hambaid pole.\n"
    "Mittepurihammaste kategooria ei tähista molaaridega samal skaalal mõõdetud kulumist.\n"
    "C - kulumus kaariese tõttu hindamatu. Väga väikeste rühmade protsendid ei toeta üldistusi.",
    fontsize=9, va="bottom",
)
fig.tight_layout(rect=[0, 0.17, 1, 1])
fig.savefig(figure_folder / "29_04_pa_severity_wear_heatmap.png", dpi=300, facecolor="white")
plt.close(fig)


# 4. Kolme tunnusekomplekti keskmised ja standardhälbed ristvalideerimisel.
metrics = ["recall", "precision", "average_precision"]
means = cv.groupby("feature_set")[metrics].mean().reindex(feature_order)
deviations = cv.groupby("feature_set")[metrics].std().reindex(feature_order)
feature_labels = ["Ainult kaariese\ntugevus", "Ainult\nkulumiskategooria", "Mõlemad\nkoos"]
titles = ["Recall (saagis)", "Precision", "AP"]
fig, axes = plt.subplots(1, 3, figsize=(15.5, 6.5))

for ax, metric, title in zip(axes, metrics, titles):
    scale = 1 if metric == "average_precision" else 100
    values = means[metric] * scale
    errors = deviations[metric] * scale
    ax.bar(
        range(3), values, yerr=errors, capsize=5, width=0.6,
        color=[
            "#54ab88", # Ainult kaariese tugevus
            "#ab5477", # Ainult kulumiskategooria
            "#5c54ab" # Mõlemad koos
        ],
    )
    for i in range(3):
        text = f"{values.iloc[i]:.3f}" if scale == 1 else f"{values.iloc[i]:.1f}%"
        ax.text(i, values.iloc[i] + errors.iloc[i] + scale * 0.025, text, ha="center", fontsize=11)
    ax.set_xticks(range(3), feature_labels, fontsize=10)
    ax.set_ylim(0, scale)
    ax.set_title(title, pad=12)
    ax.set_ylabel("AP (0–1)" if scale == 1 else "Protsent (%)")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#E2E5E8")
    ax.spines[["top", "right"]].set_visible(False)

fig.suptitle("Logistiline regressioon: tunnusekomplektide võrdlus", fontsize=16)
fig.text(
    0.02, 0.025,
    "Viie isikupõhise ristvalideerimisvooru keskmine ja standardhälve\n"
    "Klassikaaludeta mudel: C=1, max_iter=2000",
    fontsize=9, va="bottom",
)
fig.tight_layout(rect=[0, 0.15, 1, 0.94])
fig.savefig(figure_folder / "29_06_logistic_feature_comparison_cv.png", dpi=300, facecolor="white")
plt.close(fig)


# 5. Lõppmudeli õiged ja valed ennustused olemasoleval testhindamisel.
row = final.iloc[0]
matrix = [[int(row["tn"]), int(row["fp"])], [int(row["fn"]), int(row["tp"])]]
cell_labels = [["Õige PA-negatiivne", "Vale PA-positiivne"], ["Leidmata PA-juht", "Leitud PA-juht"]]
fig, ax = plt.subplots(figsize=(8, 7))
ax.imshow(matrix, cmap="Blues", vmin=0)
for i in range(2):
    for j in range(2):
        colour = "white" if matrix[i][j] > max(matrix[0] + matrix[1]) / 2 else "black"
        ax.text(j, i, f"{matrix[i][j]}\n{cell_labels[i][j]}", ha="center", va="center", color=colour, fontsize=13)
ax.set_xticks([0, 1], ["PA puudub", "PA esineb"])
ax.set_yticks([0, 1], ["PA puudub", "PA esineb"])
ax.set_xlabel("Mudeli ennustus", labelpad=12)
ax.set_ylabel("Andmestikus registreeritud seisund", labelpad=12)
ax.set_title("Logistilise regressiooni segadusmaatriks testandmetel", pad=18)
fig.text(
    0.02, 0.025,
    "Kaariese tugevus ja kulumiskategooria koos; klassikaaludeta mudel, C=1, max_iter=2000.\n"
    "Arvud pärinevad skripti 25 salvestatud tulemustest; testhindamist ei korrata.",
    fontsize=9, va="bottom",
)
fig.tight_layout(rect=[0, 0.13, 1, 1])
fig.savefig(figure_folder / "29_07_logistic_confusion_matrix_test.png", dpi=300, facecolor="white")
plt.close(fig)

print("Valmis 7 joonist:", figure_folder)
