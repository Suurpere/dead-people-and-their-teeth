# Skript 05: lisame esialgsele hambatabelile kaariese esinemise ja algkirje.

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string, get_column_letter


# 1. Loeme skriptiga 02 loodud tabelid.
project_folder = Path(__file__).resolve().parent.parent
input_folder = project_folder / "data" / "interim"
output_folder = project_folder / "data" / "processed"

teeth = pd.read_csv(output_folder / "tooth_inventory_preliminary.csv", dtype=str, keep_default_na=False)
mapping = pd.read_csv(output_folder / "tooth_position_mapping.csv", dtype=str, keep_default_na=False)
tooth_columns = ["cemetery", "Nr", "tooth_position"]

files = {
    "Jakobi": input_folder / "Tartu Püha Jakobi kalmistu hambapatoloogiad - Interim.xlsx",
    "Vastseliina": input_folder / "Hambad_Vastseliina alevikalmistu_TÜ 2645 - Interim.xlsx",
    "Kodavere": input_folder / "Hambad_Kodavere_TÜ 2666_Interim.xlsx",
}

# Exceli esimene andmerida, viimane andmerida, esimene hambaveerg ja päiserida.
layout = {"Jakobi": (4, 254, 5, 3), "Vastseliina": (5, 147, 4, 4), "Kodavere": (5, 73, 4, 4)}
tooth_numbers = {"I1": "1", "I2": "2", "C": "3", "PM1": "4", "PM2": "5", "M1": "6", "M2": "7", "M3": "8"}


# Ühtlustame Exceli väärtuste tekstikuju: tühi lahter -> "", arv 1.0 -> "1".
def text(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


# Kodavere ja Vastseliina koodis on tugevus 1/2/3 ja pind b/l/d/m/o/h.
# Näiteks 2m3b või 2m, 3b. Eraldaja võib olla ainult tervete paaride vahel.
def valid_caries_code(code):
    index = 0
    while index < len(code):
        pair = code[index:index + 2].lower()
        if len(pair) != 2 or pair[0] not in "123" or pair[1] not in "bldmoh":
            return False
        index += 2
        if index == len(code):
            return True
        while index < len(code) and (code[index].isspace() or code[index] in ",;/+"):
            index += 1
    return False


# 2. Loeme kaariese algkirjed ning kontrollime hambaveergude päiseid.
source_rows = []
issues = []
for cemetery in files:
    cemetery_mapping = mapping.loc[mapping["cemetery"] == cemetery].copy()
    cemetery_mapping = cemetery_mapping.loc[~cemetery_mapping["tooth_position"].str.endswith("M4")]
    cemetery_mapping["column_number"] = cemetery_mapping["excel_column"].map(column_index_from_string)
    cemetery_mapping = cemetery_mapping.sort_values("column_number")
    positions = cemetery_mapping["tooth_position"].tolist()
    if len(positions) != 32 or cemetery_mapping["tooth_position"].duplicated().any():
        raise ValueError(f"{cemetery}: kaardis peab olema 32 erinevat põhihammast.")

    allowed_people = teeth.loc[teeth["cemetery"] == cemetery, "Nr"].unique()
    first_row, last_row, first_column, header_row = layout[cemetery]
    workbook = load_workbook(files[cemetery], read_only=True, data_only=True)
    sheet = workbook["Kaaries"]

    for offset, position in enumerate(positions):
        column = first_column + offset
        expected = tooth_numbers[position[2:]]
        if text(sheet.cell(header_row, column).value) != expected:
            raise ValueError(f"{cemetery}: hambaveeru päis {get_column_letter(column)}{header_row} ei vasta kaardile.")

    for row_number, cells in enumerate(
        sheet.iter_rows(min_row=first_row, max_row=last_row, max_col=first_column + 31), start=first_row
    ):
        nr = text(cells[0].value)
        if nr != "" and nr not in allowed_people:
            issues.append({
                "cemetery": cemetery, "Nr": nr, "tooth_position": "",
                "preservation_harmonised": "", "caries_raw": "", "excel_cell": f"A{row_number}",
                "issue": "kaariese_toolehe_indiviid_puudub_uldlehel",
            })

        for offset, position in enumerate(positions):
            column = first_column + offset
            raw = text(cells[column - 1].value)
            cell_address = get_column_letter(column) + str(row_number)
            if nr == "":
                if raw != "":
                    issues.append({
                        "cemetery": cemetery, "Nr": "", "tooth_position": position,
                        "preservation_harmonised": "", "caries_raw": raw, "excel_cell": cell_address,
                        "issue": "hambakirjed_ilma_indiviidi_numbrita",
                    })
                continue
            source_rows.append({
                "cemetery": cemetery, "Nr": nr, "tooth_position": position,
                "caries_raw": raw, "excel_cell": cell_address,
            })

    workbook.close()


# 3. Ühendame võtmete järgi. Sama hammas võib kummaski tabelis olla ainult üks kord.
source = pd.DataFrame(source_rows, columns=tooth_columns + ["caries_raw", "excel_cell"])
teeth = teeth.merge(source, on=tooth_columns, how="left", validate="one_to_one", indicator=True)
# _merge väärtus "both" tähendab, et hambale leiti ka kaariese töölehe kirje.
# Puuduva kirje väljad jätame tühjaks; need ei tähenda kaariese puudumist.
teeth["caries_raw"] = teeth["caries_raw"].fillna("")
teeth["excel_cell"] = teeth["excel_cell"].fillna("")
teeth["caries"] = ""


# 4. Määrame kaariese 0/1 väärtuse. Puuduv tööleherida ei tähenda kaariese puudumist.
for index, row in teeth.iterrows():
    raw = row["caries_raw"]
    issue = ""
    if raw != "":
        if row["cemetery"] == "Jakobi":
            valid = raw == "1"
        else:
            valid = valid_caries_code(raw)
        if not valid:
            issue = "tundmatu_kaariesekood"
        elif row["preservation_harmonised"] != "1":
            issue = "kaaries_registreeritud_mittehinnataval_hambal"
        else:
            teeth.loc[index, "caries"] = "1"
    elif row["preservation_harmonised"] == "1":
        if row["_merge"] == "both":
            teeth.loc[index, "caries"] = "0"
        else:
            issue = "kaariese_toolehel_puudub_indiviid_voi_hambapositsioon"

    if issue != "":
        issues.append({
            "cemetery": row["cemetery"], "Nr": row["Nr"], "tooth_position": row["tooth_position"],
            "preservation_harmonised": row["preservation_harmonised"],
            "caries_raw": raw, "excel_cell": row["excel_cell"], "issue": issue,
        })


# 5. Salvestame kontrollfaili. Vastuolude korral peatume enne hambatabeli salvestamist.
issue_columns = tooth_columns + ["preservation_harmonised", "caries_raw", "excel_cell", "issue"]
issues = pd.DataFrame(issues, columns=issue_columns)
issues.to_csv(output_folder / "caries_issues_to_validate.csv", index=False, encoding="utf-8-sig")
if not issues.empty:
    raise ValueError("Kaariese andmed vajavad kontrolli. Vaata faili caries_issues_to_validate.csv.")

output_columns = tooth_columns + ["preservation_harmonised", "caries", "caries_raw"]
teeth[output_columns].to_csv(
    output_folder / "tooth_inventory_with_caries_preliminary.csv", index=False, encoding="utf-8-sig"
)

for cemetery in files:
    part = teeth.loc[teeth["cemetery"] == cemetery, "caries"]
    print(f"{cemetery}: kaaries=1: {part.eq('1').sum()}, kaaries=0: {part.eq('0').sum()}, "
          f"teadmata: {part.eq('').sum()}")
print("Hambapositsioone:", len(teeth))
print("Kontrollimist vajavaid kirjeid:", len(issues))
print("Salvestatud kausta:", output_folder)
