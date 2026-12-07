# Skript 02: loome interim-Excelitest esialgse hambapositsioonide tabeli.

from pathlib import Path

import pandas as pd
from openpyxl.utils import get_column_letter


# 1. Leiame projektikausta. See fail peab asuma scripts-kaustas.
project_folder = Path(__file__).resolve().parent.parent
input_folder = project_folder / "data" / "interim"
output_folder = project_folder / "data" / "processed"

files = {
    "Jakobi": input_folder / "Tartu Püha Jakobi kalmistu hambapatoloogiad - Interim.xlsx",
    "Vastseliina": input_folder / "Hambad_Vastseliina alevikalmistu_TÜ 2645 - Interim.xlsx",
    "Kodavere": input_folder / "Hambad_Kodavere_TÜ 2666_Interim.xlsx",
}

sheet_names = {"Jakobi": "Üld", "Vastseliina": "Üldinfo", "Kodavere": "Üldinfo"}

# Exceli esimene ja viimane isikurida. Kokkuvõtteridu sisse ei loeta.
data_rows = {"Jakobi": (5, 594), "Vastseliina": (4, 146), "Kodavere": (4, 72)}

# Igas rühmas: lõualuu ja pool, esimene veerg, viimane veerg.
# Veerunumbrid on Exceli järgi: A = 1, B = 2 jne.
# Jakobi alalõua veerud on vasak-parem, teistel kalmistutel parem-vasak.
tooth_groups = {
    "Jakobi": [("UR", 9, 16), ("UL", 17, 24), ("LL", 25, 32), ("LR", 33, 40)],
    "Vastseliina": [("UR", 6, 14), ("UL", 15, 23), ("LR", 24, 31), ("LL", 32, 39)],
    "Kodavere": [("UR", 5, 12), ("UL", 13, 20), ("LR", 21, 28), ("LL", 29, 36)],
}

tooth_labels = {
    "1": "I1", "2": "I2", "3": "C", "4": "PM1",
    "5": "PM2", "6": "M1", "7": "M2", "8": "M3",
}

preservation_codes = {
    "1": "1", "ph": "1", "am": "am", "pm": "pm", "x": "X",
    "na": "", "?": "", "": "",
}

inventory_rows = []
mapping_rows = []
blank_people = []
summary_rows = []


# 2. Loeme iga kalmistu üldlehe ja koostame hambapositsioonide kaardi.
for cemetery in files:
    data = pd.read_excel(
        files[cemetery], sheet_name=sheet_names[cemetery],
        header=None, dtype=str, keep_default_na=False
    )

    positions = []
    for quadrant, first_column, last_column in tooth_groups[cemetery]:
        for column in range(first_column, last_column + 1):
            # Exceli päis on real 3; pandase indeksid algavad nullist.
            label = str(data.iloc[2, column - 1]).strip().upper()
            if label in tooth_labels:
                label = tooth_labels[label]
            if label not in ["I1", "I2", "C", "PM1", "PM2", "M1", "M2", "M3", "M4"]:
                raise ValueError(f"{cemetery}: tundmatu hambatähis lahtris {get_column_letter(column)}3.")

            position = quadrant + label
            positions.append((column, position))
            mapping_rows.append({
                "cemetery": cemetery,
                "excel_column": get_column_letter(column),
                "tooth_position": position,
            })

    # 3. Valime isikuread ning kontrollime isikunumbrite olemasolu ja kordusi.
    first_row, last_row = data_rows[cemetery]
    people = data.iloc[first_row - 1:last_row]
    if len(people) != last_row - first_row + 1:
        raise ValueError(f"{cemetery}: üldlehel puudub osa oodatud isikuridu.")

    person_numbers = people.iloc[:, 0].str.strip()
    if person_numbers.isna().any() or person_numbers.eq("").any():
        raise ValueError(f"{cemetery}: isikunumber on puudu.")
    if person_numbers.duplicated().any():
        raise ValueError(f"{cemetery}: isikunumbrid korduvad.")

    blank_count = 0
    position_count = 0
    recorded_count = 0

    # 4. Üks väljundrida tähistab ühe isiku üht hambapositsiooni.
    for row_number, row in people.iterrows():
        nr = person_numbers.loc[row_number]
        has_source_value = False

        for column, position in positions:
            raw = str(row.iloc[column - 1]).strip().lower()
            if raw != "":
                has_source_value = True

            # Täitmata M4 lahtrid ei tähista registreeritud lisahambaid.
            if position.endswith("M4") and raw == "":
                continue
            if raw not in preservation_codes:
                cell = get_column_letter(column) + str(row_number + 1)
                raise ValueError(f"{cemetery}, Nr {nr}: tundmatu säilimiskood {raw!r} lahtris {cell}.")

            status = preservation_codes[raw]
            inventory_rows.append({
                "cemetery": cemetery, "Nr": nr,
                "tooth_position": position, "preservation_harmonised": status,
            })
            position_count += 1
            if status != "":
                recorded_count += 1

        # Need isikud jäävad praegu inventari; nende väljajätmine toimub hiljem.
        if not has_source_value:
            blank_people.append({"cemetery": cemetery, "Nr": nr})
            blank_count += 1

    summary_rows.append({
        "cemetery": cemetery, "individuals": len(people),
        "blank_individuals": blank_count, "tooth_positions": position_count,
        "recorded_statuses": recorded_count,
    })


# 5. Kontrollime hambapositsioonide kordusi ja salvestame kolm vajalikku faili.
inventory = pd.DataFrame(inventory_rows)
mapping = pd.DataFrame(mapping_rows)
blank_individuals = pd.DataFrame(blank_people, columns=["cemetery", "Nr"])

if mapping.duplicated(["cemetery", "tooth_position"]).any():
    raise ValueError("Hambapositsioonide kaardis on korduvaid positsioone.")

output_folder.mkdir(parents=True, exist_ok=True)
inventory.to_csv(output_folder / "tooth_inventory_preliminary.csv", index=False, encoding="utf-8-sig")
mapping.to_csv(output_folder / "tooth_position_mapping.csv", index=False, encoding="utf-8-sig")
blank_individuals.to_csv(output_folder / "blank_individuals_to_validate.csv", index=False, encoding="utf-8-sig")

summary = pd.DataFrame(summary_rows)
print(summary.to_string(index=False))
print("\nSalvestatud kausta:", output_folder)
print("tooth_inventory_preliminary.csv")
print("tooth_position_mapping.csv")
print("blank_individuals_to_validate.csv")
