# Skript 13: võrdleme PA osakaalu kaarieserühmades kalmistute kaupa.
# Kasutame skripti 12 tabelit; samade andmetega uusi CSV-faile pole vaja.

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# 1. Loeme kaariese ja PA seosetabeli.
project_folder = Path(__file__).resolve().parent.parent
output_folder = project_folder / "results" / "eda"
table = pd.read_csv(output_folder / "02_caries_vs_pa.csv", dtype={"caries": str})
cemeteries = ["Jakobi", "Vastseliina", "Kodavere"]


# 2. Joonistame igale kalmistule kaarieseta ja kaariesega hammaste tulbad.
plt.figure(figsize=(9, 5.5))
width = 0.36
max_height = 0

for group_number, (caries, label) in enumerate([("0", "Kaarieseta"), ("1", "Kaariesega")]):
    part = table.loc[table["caries"] == caries].set_index("cemetery").loc[cemeteries].reset_index()
    part["percent"] = (part["outcome_1"] / part["n_total"] * 100).round(2)
    positions = []
    for index in range(len(cemeteries)):
        positions.append(index + (group_number - 0.5) * width)

    # Tühja rühma protsent jääb määramata ja selle juurde tuleb "andmeid pole".
    heights = part["percent"].fillna(0)
    plt.bar(positions, heights, width=width, label=label)
    max_height = max(max_height, heights.max())

    for index, row in part.iterrows():
        if row["n_total"] == 0:
            text = "andmeid pole"
        else:
            text = f"{row['percent']:.1f}%\n(n={row['n_total']})"
        plt.annotate(text, (positions[index], heights.iloc[index]), xytext=(0, 5),
                     textcoords="offset points", ha="center", fontsize=8)


# 3. Salvestame ühe joonise.
plt.xticks(range(len(cemeteries)), cemeteries)
plt.ylim(0, max_height * 1.28 + 3)
plt.ylabel("PA = 1 osakaal säilinud hammastest (%)")
plt.title("PA esinemine kaariesestaatuse järgi kalmistutes")
plt.legend()
plt.tight_layout()
output_file = output_folder / "03_pa_by_caries_cemetery.png"
plt.savefig(output_file, dpi=160)
plt.close()

print("Loodud joonis:", output_file)
print("Seoste põhiarvud on skripti 12 CSV-failides.")
