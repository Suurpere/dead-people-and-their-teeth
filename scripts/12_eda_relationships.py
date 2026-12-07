# Skript 12: kirjeldame kaariese, kulumise ja PA seoseid.
# Sisendiks on skriptis 10 kontrollitud hambainventar.

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# 1. Valime säilinud hambad ja nende seast purihambad.
project_folder = Path(__file__).resolve().parent.parent
input_file = project_folder / "data" / "processed" / "teeth_inventory.csv"
output_folder = project_folder / "results" / "eda"
teeth = pd.read_csv(input_file, dtype=str, keep_default_na=False)
preserved = teeth.loc[teeth["preservation_harmonised"] == "1"]
molars = preserved.loc[preserved["tooth_position"].str[2:].str.startswith("M")]

cemeteries = ["Jakobi", "Vastseliina", "Kodavere", "Kokku"]
wear_codes = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "C"]
caries_pa_rows = []
wear_pa_rows = []
wear_caries_rows = []


# 2. Koostame kolm seosetabelit kalmistute kaupa ja kogu valimi kohta.
for cemetery in cemeteries:
    if cemetery == "Kokku":
        part = preserved
        part_molars = molars
    else:
        part = preserved.loc[preserved["cemetery"] == cemetery]
        part_molars = molars.loc[molars["cemetery"] == cemetery]

    # Kaariese ja PA võrdluses kasutame kõiki säilinud hambaid.
    for caries in ["0", "1"]:
        group = part.loc[part["caries"] == caries]
        caries_pa_rows.append({
            "cemetery": cemetery, "caries": caries,
            "n_total": len(group), "outcome_1": group["periapical_lesion"].eq("1").sum(),
        })

    # Kulumise võrdlustes kasutame ainult säilinud purihambaid.
    for wear_code in wear_codes:
        group = part_molars.loc[part_molars["wear_grade"] == wear_code]
        wear_pa_rows.append({
            "cemetery": cemetery, "wear_grade": wear_code,
            "n_total": len(group), "outcome_1": group["periapical_lesion"].eq("1").sum(),
        })
        wear_caries_rows.append({
            "cemetery": cemetery, "wear_grade": wear_code,
            "n_total": len(group), "outcome_1": group["caries"].eq("1").sum(),
        })


# 3. Salvestame põhiarvud. outcome_1 on vastavalt PA-ga või kaariesega hammaste arv.
# Positiivsete osakaalu ja negatiivsete arvu saab arvutada neist samadest veergudest.
caries_pa = pd.DataFrame(caries_pa_rows)
wear_pa = pd.DataFrame(wear_pa_rows)
wear_caries = pd.DataFrame(wear_caries_rows)
output_folder.mkdir(parents=True, exist_ok=True)
caries_pa.to_csv(output_folder / "02_caries_vs_pa.csv", index=False, encoding="utf-8-sig")
wear_pa.to_csv(output_folder / "02_molar_wear_vs_pa.csv", index=False, encoding="utf-8-sig")
wear_caries.to_csv(output_folder / "02_molar_wear_vs_caries.csv", index=False, encoding="utf-8-sig")


# 4. Joonistame kogu valimi PA osakaalud kaariese ja kulumise järgi.
plots = [
    (caries_pa, "02_pa_by_caries.png", ["Kaarieseta (0)", "Kaariesega (1)"],
     "PA osakaal säilinud hammastel kaariesestaatuse järgi"),
    (wear_pa, "02_pa_by_molar_wear.png", wear_codes,
     "PA osakaal säilinud purihammastel kulumiskoodi järgi"),
]

for table, filename, labels, title in plots:
    plot_data = table.loc[table["cemetery"] == "Kokku"].copy().reset_index(drop=True)
    plot_data["percent"] = (plot_data["outcome_1"] / plot_data["n_total"] * 100).round(2)

    figure_size = (8, 5)
    if len(plot_data) > 4:
        figure_size = (10, 5.5)
    plt.figure(figsize=figure_size)

    # Tühja rühma protsent jääb määramata; joonisel märgime selle "andmeid pole".
    heights = plot_data["percent"].fillna(0)
    plt.bar(labels, heights)
    plt.title(title)
    plt.ylabel("PA = 1 osakaal säilinud hammastest (%)")
    plt.ylim(0, heights.max() * 1.18 + 6)

    for index, row in plot_data.iterrows():
        if row["n_total"] == 0:
            label = "andmeid pole"
        else:
            label = f"{row['percent']:.1f}%\n(n={row['n_total']})"
        plt.annotate(label, (index, heights.iloc[index]), xytext=(0, 4),
                     textcoords="offset points", ha="center", fontsize=8)

    plt.tight_layout()
    plt.savefig(output_folder / filename, dpi=160)
    plt.close()


print("Võrdlustes säilinud hambaid:", len(preserved))
print("Kulumise võrdlustes purihambaid:", len(molars))
print("C on kaariese tõttu hindamatu kulumine; selles rühmas on kaaries alati olemas.")
print("Seosed on kirjeldavad; sama isiku hambad ei ole sõltumatud vaatlused.")
print("Salvestatud kausta:", output_folder)
print("02_caries_vs_pa.csv")
print("02_molar_wear_vs_pa.csv")
print("02_molar_wear_vs_caries.csv")
print("02_pa_by_caries.png")
print("02_pa_by_molar_wear.png")
