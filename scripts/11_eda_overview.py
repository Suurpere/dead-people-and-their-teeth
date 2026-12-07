# Skript 11: kirjeldame säilimist, kaariest, PA-d ja hammaste kulumist.
# Sisendiks on skriptis 10 kontrollitud hambainventar.

from pathlib import Path

import pandas as pd


# 1. Loeme hambainventari. Tühjad väärtused säilivad tühja tekstina.
project_folder = Path(__file__).resolve().parent.parent
input_file = project_folder / "data" / "processed" / "teeth_inventory.csv"
output_folder = project_folder / "results" / "eda"
teeth = pd.read_csv(input_file, dtype=str, keep_default_na=False)

cemeteries = ["Jakobi", "Vastseliina", "Kodavere", "Kokku"]
person_columns = ["cemetery", "Nr"]
overview_rows = []
wear_rows = []


# 2. Koostame iga kalmistu ning kogu andmestiku kokkuvõtte.
for cemetery in cemeteries:
    if cemetery == "Kokku":
        part = teeth
    else:
        part = teeth.loc[teeth["cemetery"] == cemetery]

    preserved = part.loc[part["preservation_harmonised"] == "1"]
    pa_known = part.loc[part["periapical_lesion"].isin(["0", "1"])]
    is_molar = preserved["tooth_position"].str[2:].str.startswith("M")
    molars = preserved.loc[is_molar]
    nonmolars = preserved.loc[~is_molar]

    overview_rows.append({
        "cemetery": cemetery,
        "individuals": len(part[person_columns].drop_duplicates()),
        "preserved_teeth": len(preserved),
        "missing_am": part["preservation_harmonised"].eq("am").sum(),
        "missing_pm": part["preservation_harmonised"].eq("pm").sum(),
        "unerupted_X": part["preservation_harmonised"].eq("X").sum(),
        "preservation_unknown": part["preservation_harmonised"].eq("").sum(),
        "caries_1": preserved["caries"].eq("1").sum(),
        "pa_1": pa_known["periapical_lesion"].eq("1").sum(),
        "pa_known_n": len(pa_known),
        "pa_1_preserved_teeth": preserved["periapical_lesion"].eq("1").sum(),
    })

    # Purihammaste 0, astmed 1–8 ja kaariese tõttu hindamatu C on eraldi kategooriad.
    # Mittepurihambaid kirjeldame eraldi, sest nende kulumist ei hinnatud samal skaalal.
    wear_row = {
        "cemetery": cemetery,
        "molars_unworn_0": molars["wear_grade"].eq("0").sum(),
    }
    for grade in range(1, 9):
        wear_row[f"grade_{grade}"] = molars["wear_grade"].eq(str(grade)).sum()
    wear_row["molars_unassessable_C"] = molars["wear_grade"].eq("C").sum()
    wear_row["preserved_nonmolars"] = len(nonmolars)
    wear_rows.append(wear_row)


# 3. Salvestame põhiarvud kahte tabelisse. Viimane rida "Kokku" on üldsumma.
overview = pd.DataFrame(overview_rows)
wear = pd.DataFrame(wear_rows)
output_folder.mkdir(parents=True, exist_ok=True)
overview.to_csv(output_folder / "01_overview_by_cemetery.csv", index=False, encoding="utf-8-sig")
wear.to_csv(output_folder / "01_wear_grade_counts.csv", index=False, encoding="utf-8-sig")


# 4. Kuvame kokkuvõtte. Protsendid arvutame põhiarvudest, mitte ei salvesta lisaveergudena.
for _, row in overview.iterrows():
    print(f"{row['cemetery']}: {row['individuals']} isikut, {row['preserved_teeth']} säilinud hammast.")

    if row["preserved_teeth"] > 0:
        caries_percent = round(row["caries_1"] / row["preserved_teeth"] * 100, 2)
        print(f"  Kaariesega hambaid: {row['caries_1']} ({caries_percent}% säilinud hammastest).")
    else:
        print("  Kaariese osakaalu arvutamiseks puuduvad säilinud hambad.")

    if row["pa_known_n"] > 0:
        pa_percent = round(row["pa_1"] / row["pa_known_n"] * 100, 2)
        print(f"  PA-ga positsioone: {row['pa_1']} ({pa_percent}% teadaoleva PA staatusega positsioonidest).")
        print(f"  Neist PA-ga säilinud hambaid: {row['pa_1_preserved_teeth']}.")
    else:
        print("  PA osakaalu arvutamiseks puuduvad teadaoleva PA staatusega positsioonid.")

print("\nPA üldülevaade hõlmab ka am, pm ja X positsioone, mille PA staatus on teada.")
print("Kulumise tabelis on C eraldi kategooria: kaariese tõttu ei saanud kulumisastet määrata.")
print("Salvestatud kausta:", output_folder)
print("01_overview_by_cemetery.csv")
print("01_wear_grade_counts.csv")
