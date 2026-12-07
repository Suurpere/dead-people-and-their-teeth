# Skript 07: lisame kaariesega täiendatud hambatabelile kulumisastme.

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string, get_column_letter


# 1. Loeme skriptide 02 ja 05 tulemused.
project_folder = Path(__file__).resolve().parent.parent
input_folder = project_folder / "data" / "interim"
output_folder = project_folder / "data" / "processed"

teeth = pd.read_csv(
    output_folder / "tooth_inventory_with_caries_preliminary.csv", dtype=str, keep_default_na=False
)
mapping = pd.read_csv(output_folder / "tooth_position_mapping.csv", dtype=str, keep_default_na=False)
tooth_columns = ["cemetery", "Nr", "tooth_position"]

files = {
    "Jakobi": input_folder / "Tartu Püha Jakobi kalmistu hambapatoloogiad - Interim.xlsx",
    "Vastseliina": input_folder / "Hambad_Vastseliina alevikalmistu_TÜ 2645 - Interim.xlsx",
    "Kodavere": input_folder / "Hambad_Kodavere_TÜ 2666_Interim.xlsx",
}

# Tööleht, esimene isikurida, viimane isikurida ja päiserida Exceli järgi.
# Vastseliina isikuread lõpevad real 84, kuigi töölehe tehniline ulatus on suurem.
layout = {
    "Jakobi": ("Kulumine", 4, 255, 3),
    "Vastseliina": ("Kulumus", 4, 84, 3),
    "Kodavere": ("Kulumus", 5, 73, 4),
}
tooth_numbers = {"I1": "1", "I2": "2", "C": "3", "PM1": "4", "PM2": "5", "M1": "6", "M2": "7", "M3": "8"}
graded_codes = ["1", "2", "3", "4", "5", "6", "7", "8"]
allowed_codes = ["0"] + graded_codes + ["C"]


# Ühtlustame Exceli väärtuste tekstikuju: tühi lahter -> "", arv 1.0 -> "1".
def text(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


# 2. Loeme kulumise algkirjed. Kasutame üldlehe veerukaarti, sh Vastseliina M4.
source_rows = []
issues = []
for cemetery in files:
    cemetery_mapping = mapping.loc[mapping["cemetery"] == cemetery].copy()
    cemetery_mapping["column_number"] = cemetery_mapping["excel_column"].map(column_index_from_string)
    cemetery_mapping = cemetery_mapping.sort_values("column_number")
    expected_count = 32
    if cemetery == "Vastseliina":
        expected_count = 34
    if len(cemetery_mapping) != expected_count or cemetery_mapping["tooth_position"].duplicated().any():
        raise ValueError(f"{cemetery}: hambapositsioonide kaart ei vasta oodatule.")

    positions = []
    for _, tooth in cemetery_mapping.iterrows():
        positions.append((int(tooth["column_number"]), tooth["tooth_position"]))

    sheet_name, first_row, last_row, header_row = layout[cemetery]
    workbook = load_workbook(files[cemetery], read_only=True, data_only=True)
    sheet = workbook[sheet_name]

    for column, position in positions:
        if cemetery == "Vastseliina":
            expected = position[2:]
        else:
            expected = tooth_numbers[position[2:]]
        if text(sheet.cell(header_row, column).value).upper() != expected:
            raise ValueError(f"{cemetery}: kulumislehe päis {get_column_letter(column)}{header_row} ei vasta kaardile.")

    last_column = int(cemetery_mapping["column_number"].max())
    for row_number, cells in enumerate(
        sheet.iter_rows(min_row=first_row, max_row=last_row, max_col=last_column), start=first_row
    ):
        nr = text(cells[0].value)
        for column, position in positions:
            raw = text(cells[column - 1].value)
            cell_address = get_column_letter(column) + str(row_number)
            if nr == "":
                if raw != "":
                    issues.append({
                        "cemetery": cemetery, "Nr": "", "tooth_position": position,
                        "preservation_harmonised": "", "wear_raw": raw, "excel_cell": cell_address,
                        "issue": "kulumise_kirje_ilma_indiviidi_numbrita",
                    })
                continue
            source_rows.append({
                "cemetery": cemetery, "Nr": nr, "tooth_position": position,
                "wear_raw": raw, "excel_cell": cell_address,
            })

    workbook.close()


# 3. Leiame täidetud kulumislahtrid, millele hambainventaris vastet ei ole.
source = pd.DataFrame(source_rows, columns=tooth_columns + ["wear_raw", "excel_cell"])
unmatched = source.merge(teeth[tooth_columns], on=tooth_columns, how="left", indicator=True)
unmatched = unmatched.loc[(unmatched["_merge"] == "left_only") & unmatched["wear_raw"].ne("")]
for _, row in unmatched.iterrows():
    issues.append({
        "cemetery": row["cemetery"], "Nr": row["Nr"], "tooth_position": row["tooth_position"],
        "preservation_harmonised": "", "wear_raw": row["wear_raw"], "excel_cell": row["excel_cell"],
        "issue": "kulumise_kirje_puudub_hambainventarist",
    })


# 4. Lisame kulumisinfo võtmete järgi; sama hammas võib tabelis olla ainult üks kord.
teeth = teeth.merge(source, on=tooth_columns, how="left", validate="one_to_one", indicator=True)
# _merge väärtus "both" tähendab, et hambale leiti kulumislehe kirje.
teeth["wear_raw"] = teeth["wear_raw"].fillna("")
teeth["excel_cell"] = teeth["excel_cell"].fillna("")
teeth["wear_grade"] = ""

for index, row in teeth.iterrows():
    raw = row["wear_raw"]
    is_molar = row["tooth_position"][2:].startswith("M")
    issue = ""
    if raw != "":
        if raw not in allowed_codes:
            issue = "tundmatu_kulumisaste"
        elif row["preservation_harmonised"] != "1":
            issue = "kulumine_registreeritud_mittesailinud_hambal"
        elif raw == "C" and row["caries"] != "1":
            issue = "C_ilma_registreeritud_kaarieseta"
        elif raw == "C" and not is_molar:
            issue = "C_mittepurihambal"
        elif raw in graded_codes and not is_molar:
            issue = "kulumisaste_mittepurihambal"
        else:
            teeth.loc[index, "wear_grade"] = raw
    elif row["preservation_harmonised"] == "1":
        if row["_merge"] != "both":
            issue = "sailinud_hammas_puudub_kulumise_toolehelt"
        elif not is_molar:
            # Hinnatava mittepurihamba tühi lahter saab kokkulepitud väärtuse 0.
            teeth.loc[index, "wear_grade"] = "0"
        else:
            issue = "sailinud_purihambal_puudub_kulumiskood"

    if issue != "":
        issues.append({
            "cemetery": row["cemetery"], "Nr": row["Nr"], "tooth_position": row["tooth_position"],
            "preservation_harmonised": row["preservation_harmonised"],
            "wear_raw": raw, "excel_cell": row["excel_cell"], "issue": issue,
        })


# 5. Salvestame kontrollfaili. Vastuolude korral hambatabelit ei uuendata.
issue_columns = tooth_columns + ["preservation_harmonised", "wear_raw", "excel_cell", "issue"]
issues = pd.DataFrame(issues, columns=issue_columns)
issues.to_csv(output_folder / "wear_issues_to_validate.csv", index=False, encoding="utf-8-sig")
if not issues.empty:
    raise ValueError("Kulumise andmed vajavad kontrolli. Vaata faili wear_issues_to_validate.csv.")

# Algkirje ja Exceli aadress jäävad abiväljadeks; põhitabelisse lisame ainult wear_grade.
output_columns = tooth_columns + ["preservation_harmonised", "caries", "caries_raw", "wear_grade"]
teeth[output_columns].to_csv(
    output_folder / "tooth_inventory_with_caries_and_wear_preliminary.csv", index=False, encoding="utf-8-sig"
)

for cemetery in files:
    part = teeth.loc[teeth["cemetery"] == cemetery, "wear_grade"]
    print(f"{cemetery}: kulumisaste 1–8: {part.isin(graded_codes).sum()}, "
          f"0: {part.eq('0').sum()}, C: {part.eq('C').sum()}, teadmata: {part.eq('').sum()}")
print("Hambapositsioone:", len(teeth))
print("Kontrollimist vajavaid kirjeid:", len(issues))
print("Salvestatud kausta:", output_folder)
