# Skript 09: lisame hambatabelile periapikaalse kahjustuse ehk PA andmed.

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string, get_column_letter


# 1. Loeme skriptide 02 ja 07 tulemused.
project_folder = Path(__file__).resolve().parent.parent
input_folder = project_folder / "data" / "interim"
output_folder = project_folder / "data" / "processed"

teeth = pd.read_csv(
    output_folder / "tooth_inventory_with_caries_and_wear_preliminary.csv", dtype=str, keep_default_na=False
)
mapping = pd.read_csv(output_folder / "tooth_position_mapping.csv", dtype=str, keep_default_na=False)
tooth_columns = ["cemetery", "Nr", "tooth_position"]

files = {
    "Jakobi": input_folder / "Tartu Püha Jakobi kalmistu hambapatoloogiad - Interim.xlsx",
    "Vastseliina": input_folder / "Hambad_Vastseliina alevikalmistu_TÜ 2645 - Interim.xlsx",
    "Kodavere": input_folder / "Hambad_Kodavere_TÜ 2666_Interim.xlsx",
}
if not teeth["cemetery"].isin(files).all():
    raise ValueError("Hambatabelis on tundmatu kalmistu.")

# Tööleht, esimene isikurida, viimane isikurida, esimene hambaveerg ja päiserida.
# Kindlad reapiirid jätavad välja töölehtede kokkuvõtteread.
layout = {
    "Jakobi": ("Periap. tühimikud", 4, 254, 6, 3),
    "Vastseliina": ("PA", 5, 147, 5, 4),
    "Kodavere": ("PA", 5, 73, 5, 4),
}
tooth_numbers = {"I1": "1", "I2": "2", "C": "3", "PM1": "4", "PM2": "5", "M1": "6", "M2": "7", "M3": "8"}


# Ühtlustame Exceli väärtuste tekstikuju: tühi lahter -> "", arv 1.0 -> "1".
def text(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


# 2. Loeme PA algkirjed. PA töölehtedel M4 veerge ei ole.
source_rows = []
issues = []
for cemetery in files:
    cemetery_mapping = mapping.loc[
        (mapping["cemetery"] == cemetery) & ~mapping["tooth_position"].str.endswith("M4")
    ].copy()
    cemetery_mapping["column_number"] = cemetery_mapping["excel_column"].map(column_index_from_string)
    cemetery_mapping = cemetery_mapping.sort_values("column_number")
    if len(cemetery_mapping) != 32 or cemetery_mapping["tooth_position"].duplicated().any():
        raise ValueError(f"{cemetery}: kaardis peab olema 32 erinevat põhihambapositsiooni.")

    sheet_name, first_row, last_row, first_column, header_row = layout[cemetery]
    positions = []
    for offset, position in enumerate(cemetery_mapping["tooth_position"]):
        positions.append((first_column + offset, position))

    workbook = load_workbook(files[cemetery], read_only=True, data_only=True)
    sheet = workbook[sheet_name]
    for column, position in positions:
        expected = tooth_numbers[position[2:]]
        if text(sheet.cell(header_row, column).value) != expected:
            raise ValueError(f"{cemetery}: PA-lehe päis {get_column_letter(column)}{header_row} ei vasta kaardile.")

    last_column = first_column + 31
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
                        "preservation_harmonised": "", "periapical_raw": raw, "excel_cell": cell_address,
                        "issue": "PA_kirje_valjaspool_hambainventari",
                    })
                continue
            source_rows.append({
                "cemetery": cemetery, "Nr": nr, "tooth_position": position,
                "periapical_raw": raw, "excel_cell": cell_address,
            })

    workbook.close()


# 3. Leiame täidetud PA lahtrid, millele hambainventaris vastet ei ole.
source = pd.DataFrame(source_rows, columns=tooth_columns + ["periapical_raw", "excel_cell"])
unmatched = source.merge(teeth[tooth_columns], on=tooth_columns, how="left", indicator=True)
unmatched = unmatched.loc[(unmatched["_merge"] == "left_only") & unmatched["periapical_raw"].ne("")]
for _, row in unmatched.iterrows():
    issues.append({
        "cemetery": row["cemetery"], "Nr": row["Nr"], "tooth_position": row["tooth_position"],
        "preservation_harmonised": "", "periapical_raw": row["periapical_raw"], "excel_cell": row["excel_cell"],
        "issue": "PA_kirje_valjaspool_hambainventari",
    })


# 4. Lisame PA info võtmete järgi; sama hammas võib tabelis olla ainult üks kord.
teeth = teeth.merge(source, on=tooth_columns, how="left", validate="one_to_one", indicator=True)
teeth["periapical_raw"] = teeth["periapical_raw"].fillna("")
teeth["excel_cell"] = teeth["excel_cell"].fillna("")
teeth["periapical_lesion"] = ""

for index, row in teeth.iterrows():
    cemetery, nr, position = row["cemetery"], row["Nr"], row["tooth_position"]
    status = row["preservation_harmonised"]
    raw = row["periapical_raw"]
    issue = ""

    if position.endswith("M4"):
        # Nende kahe M4 positsiooni PA puudumine on inventari põhjal kinnitatud.
        if cemetery == "Vastseliina" and nr == "4" and position in ["URM4", "ULM4"]:
            if status == "X":
                teeth.loc[index, "periapical_lesion"] = "0"
            else:
                issue = "M4_kinnitatud_PA0_aga_sailimisstaatus_ei_ole_X"
        # Muude M4 positsioonide PA jääb teadmata, sest hindamise alus puudub.
    elif raw != "":
        if raw != "1":
            issue = "tundmatu_PA_kood"
        elif status in ["1", "am", "pm", "X"]:
            teeth.loc[index, "periapical_lesion"] = "1"
        elif status == "":
            if cemetery == "Jakobi" and nr == "506" and position == "LLM1":
                # See PA leid on inventari põhjal kinnitatud ka teadmata säilimisstaatuse korral.
                teeth.loc[index, "periapical_lesion"] = "1"
            else:
                issue = "PA_registreeritud_teadmata_sailimisstaatusega"
        else:
            issue = "tundmatu_sailimisstaatus"
    elif status == "1":
        if row["_merge"] == "both":
            teeth.loc[index, "periapical_lesion"] = "0"
        else:
            # Puuduv PA töölehe kirje ei tähenda säilinud hamba puhul automaatselt PA puudumist.
            issue = "sailinud_hammas_puudub_PA_toolehelt"
    elif status in ["am", "pm", "X"]:
        # Kokkulepitud tõlgendus: neil staatustel tähendab registreerimata PA selle puudumist.
        teeth.loc[index, "periapical_lesion"] = "0"
    elif status != "":
        issue = "tundmatu_sailimisstaatus"

    if issue != "":
        issues.append({
            "cemetery": cemetery, "Nr": nr, "tooth_position": position,
            "preservation_harmonised": status, "periapical_raw": raw,
            "excel_cell": row["excel_cell"], "issue": issue,
        })


# 5. Salvestame kontrollfaili. Vastuolude korral hambatabelit ei uuendata.
issue_columns = tooth_columns + ["preservation_harmonised", "periapical_raw", "excel_cell", "issue"]
issues = pd.DataFrame(issues, columns=issue_columns)
issues.to_csv(output_folder / "periapical_issues_to_validate.csv", index=False, encoding="utf-8-sig")
if not issues.empty:
    raise ValueError("PA andmed vajavad kontrolli. Vaata faili periapical_issues_to_validate.csv.")

# Algkirje ja Exceli aadress jäävad abiväljadeks; põhitabelisse lisame ainult periapical_lesion.
output_columns = tooth_columns + ["preservation_harmonised", "caries", "caries_raw", "wear_grade", "periapical_lesion"]
teeth[output_columns].to_csv(
    output_folder / "tooth_inventory_with_caries_wear_periapical_preliminary.csv", index=False, encoding="utf-8-sig"
)

for cemetery in files:
    part = teeth.loc[teeth["cemetery"] == cemetery, "periapical_lesion"]
    print(f"{cemetery}: PA=1: {part.eq('1').sum()}, PA=0: {part.eq('0').sum()}, teadmata: {part.eq('').sum()}")
print("Hambapositsioone:", len(teeth))
print("Kontrollimist vajavaid kirjeid:", len(issues))
print("Salvestatud kausta:", output_folder)
