# Skript 14: loeme kaariese tugevuse ja kahjustatud hambapinnad Excelitest.
# Kaariese esinemist ega Exceli lähtefaile ei muudeta.

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string, get_column_letter


# 1. Loeme kontrollitud inventari ja hambapositsioonide kaardi.
project_folder = Path(__file__).resolve().parent.parent
output_folder = project_folder / "data" / "processed"
input_folder = project_folder / "data" / "interim"
teeth = pd.read_csv(output_folder / "teeth_inventory.csv", dtype=str, keep_default_na=False)
mapping = pd.read_csv(output_folder / "tooth_position_mapping.csv", dtype=str, keep_default_na=False)
tooth_columns = ["cemetery", "Nr", "tooth_position"]
files = {
    "Jakobi": input_folder / "Tartu Püha Jakobi kalmistu hambapatoloogiad - Interim.xlsx",
    "Vastseliina": input_folder / "Hambad_Vastseliina alevikalmistu_TÜ 2645 - Interim.xlsx",
    "Kodavere": input_folder / "Hambad_Kodavere_TÜ 2666_Interim.xlsx",
}
last_caries_row = {"Jakobi": 254, "Vastseliina": 147, "Kodavere": 73}
tooth_numbers = {"I1": "1", "I2": "2", "C": "3", "PM1": "4", "PM2": "5", "M1": "6", "M2": "7", "M3": "8"}
severity_codes = {"1": "S", "2": "M", "3": "L"}
severity_rank = {"S": 1, "M": 2, "L": 3}
allowed_surfaces = ["b", "d", "l", "m", "o", "h"]
confirmed_exceptions = [("Jakobi", "1", "ULM1"), ("Kodavere", "30", "LRM2")]


def text(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


# Eemaldame lubatud eraldajad; muid sümboleid ei parandata.
def clean(value):
    result = ""
    for character in value:
        if not character.isspace() and character not in ",;/":
            result += character
    return result


# 2. Loeme lähtekirjed. Jakobi tugevus ja pinnad on eraldi töölehtedel.
sheet_columns = {
    "Kaaries": "source_caries_raw",
    "Kaariese tugevus": "source_severity_raw",
    "Kaariese asukoht": "source_surfaces_raw",
}
sources = {"source_caries_raw": [], "source_severity_raw": [], "source_surfaces_raw": []}

for cemetery in files:
    cemetery_mapping = mapping.loc[
        (mapping["cemetery"] == cemetery) & ~mapping["tooth_position"].str.endswith("M4")
    ].copy()
    cemetery_mapping["column_number"] = cemetery_mapping["excel_column"].map(column_index_from_string)
    cemetery_mapping = cemetery_mapping.sort_values("column_number")
    if len(cemetery_mapping) != 32 or cemetery_mapping["tooth_position"].duplicated().any():
        raise ValueError(f"{cemetery}: kaardis peab olema 32 erinevat põhihambapositsiooni.")

    first_column = 4
    first_row = 5
    header_row = 4
    sheet_names = ["Kaaries"]
    if cemetery == "Jakobi":
        first_column = 5
        first_row = 4
        header_row = 3
        sheet_names = ["Kaaries", "Kaariese tugevus", "Kaariese asukoht"]
    known_people = set(teeth.loc[teeth["cemetery"] == cemetery, "Nr"])
    workbook = load_workbook(files[cemetery], read_only=True, data_only=True)

    for sheet_name in sheet_names:
        sheet = workbook[sheet_name]
        source_column = sheet_columns[sheet_name]
        positions = []
        for offset, position in enumerate(cemetery_mapping["tooth_position"]):
            column = first_column + offset
            positions.append((column, position))
            if text(sheet.cell(header_row, column).value) != tooth_numbers[position[2:]]:
                raise ValueError(f"{cemetery}, {sheet_name}: päis {get_column_letter(column)}{header_row} ei vasta kaardile.")

        last_row = sheet.max_row
        if sheet_name == "Kaaries":
            last_row = last_caries_row[cemetery]
        for cells in sheet.iter_rows(min_row=first_row, max_row=last_row, max_col=first_column + 31):
            nr = text(cells[0].value)
            if nr not in known_people:
                continue
            for column, position in positions:
                sources[source_column].append({
                    "cemetery": cemetery, "Nr": nr, "tooth_position": position,
                    source_column: text(cells[column - 1].value),
                })
    workbook.close()

for column in sources:
    source = pd.DataFrame(sources[column], columns=tooth_columns + [column])
    teeth = teeth.merge(source, on=tooth_columns, how="left", validate="one_to_one")
    teeth[column] = teeth[column].fillna("")

if not teeth["source_caries_raw"].eq(teeth["caries_raw"]).all():
    raise ValueError("Exceli kaariesekirjed ei vasta inventarile. Kontrolli lähtefaile ja käivita varasemad sammud uuesti.")
for cemetery, nr, position in confirmed_exceptions:
    part = teeth.loc[(teeth["cemetery"] == cemetery) & (teeth["Nr"] == nr) & (teeth["tooth_position"] == position)]
    if len(part) != 1:
        raise ValueError(f"Kinnitatud C/M erandi hambakirje puudub või kordub: {cemetery}, {nr}, {position}.")


# 3. Seostame iga kahjustatud pinna tema tugevusega ja leiame hamba suurima tugevuse.
descriptions = {
    "missing_severity": "Kaariesega hambal puudub tugevuse kirje.",
    "invalid_severity_code": "Tugevuse kirjes on tundmatu kood.",
    "missing_surface": "Kaariesega hambal puudub hambapinna kirje.",
    "invalid_surface_code": "Hambapinna kirjes on tundmatu kood.",
    "severity_surface_length_mismatch": "Tugevusastmete ja pindade arv ei vasta teineteisele.",
    "invalid_caries_severity_surface_pairs": "Kaariesekirje ei koosne tugevuse ja pinna paaridest.",
    "repeated_tooth_surface": "Samale hambapinnale on mitu kirjet.",
    "detail_without_caries": "Tugevus või pind on registreeritud kaarieseta positsioonil.",
    "c_wear_severity_not_large": "Kulumise C ja tugevuse S/M kombinatsioon vajab osteoloogilist kinnitust.",
    "confirmed_exception_changed": "Varem kinnitatud C/M erandi andmed on muutunud.",
}
tooth_rows = []
surface_rows = []
issues = []
confirmed_count = 0

for _, row in teeth.iterrows():
    key = (row["cemetery"], row["Nr"], row["tooth_position"])
    problems = []
    pairs = []
    if row["caries"] != "1":
        if key in confirmed_exceptions:
            problems.append("confirmed_exception_changed")
        if row["cemetery"] == "Jakobi" and (row["source_severity_raw"] != "" or row["source_surfaces_raw"] != ""):
            problems.append("detail_without_caries")
    else:
        if row["preservation_harmonised"] != "1" or row["tooth_position"].endswith("M4"):
            raise ValueError(f"Kaariese tugevuse hindamiseks puudub sobiv hambakirje: {key}.")

        if row["cemetery"] == "Jakobi":
            grades = clean(row["source_severity_raw"]).upper()
            surfaces = clean(row["source_surfaces_raw"]).lower()
            if row["source_severity_raw"] == "":
                problems.append("missing_severity")
            elif grades == "" or not set(grades).issubset(severity_rank):
                problems.append("invalid_severity_code")
            if row["source_surfaces_raw"] == "":
                problems.append("missing_surface")
            elif surfaces == "" or not set(surfaces).issubset(allowed_surfaces):
                problems.append("invalid_surface_code")
            if grades != "" and surfaces != "" and len(grades) != len(surfaces):
                problems.append("severity_surface_length_mismatch")
            if not problems:
                for surface, grade in zip(surfaces, grades):
                    pairs.append((surface, grade))
        else:
            code = clean(row["source_caries_raw"]).replace("+", "").lower()
            if code == "" or len(code) % 2 != 0:
                problems.append("invalid_caries_severity_surface_pairs")
            else:
                for index in range(0, len(code), 2):
                    grade, surface = code[index], code[index + 1]
                    if grade not in severity_codes or surface not in allowed_surfaces:
                        problems.append("invalid_caries_severity_surface_pairs")
                        break
                    pairs.append((surface, severity_codes[grade]))

        surface_codes = []
        for surface, grade in pairs:
            surface_codes.append(surface)
        if not problems and len(surface_codes) != len(set(surface_codes)):
            problems.append("repeated_tooth_surface")

        maximum = ""
        if not problems:
            maximum = "S"
            for surface, grade in pairs:
                if severity_rank[grade] > severity_rank[maximum]:
                    maximum = grade

        # Kaks kinnitatud C/M kombinatsiooni säilivad muutmata.
        if key in confirmed_exceptions:
            if problems or row["wear_grade"] != "C" or maximum != "M":
                problems.append("confirmed_exception_changed")
            else:
                confirmed_count += 1
        elif row["wear_grade"] == "C" and maximum in ["S", "M"]:
            problems.append("c_wear_severity_not_large")

        if not problems:
            tooth_rows.append({"cemetery": key[0], "Nr": key[1], "tooth_position": key[2], "max_severity": maximum})
            for surface, grade in pairs:
                surface_rows.append({
                    "cemetery": key[0], "Nr": key[1], "tooth_position": key[2],
                    "tooth_surface": surface, "caries_severity": grade,
                })

    for problem in problems:
        issues.append({
            "cemetery": key[0], "Nr": key[1], "tooth_position": key[2],
            "issue_code": problem, "issue_description": descriptions[problem], "caries": row["caries"],
            "source_caries_raw": row["source_caries_raw"], "source_severity_raw": row["source_severity_raw"],
            "source_surfaces_raw": row["source_surfaces_raw"],
        })


# 4. Salvestame kontrollfaili; lahendamata juhtumid peatavad tugevustabelite uuendamise.
issue_columns = tooth_columns + ["issue_code", "issue_description", "caries", "source_caries_raw", "source_severity_raw", "source_surfaces_raw"]
issues = pd.DataFrame(issues, columns=issue_columns)
issues.to_csv(output_folder / "caries_severity_issues_to_validate.csv", index=False, encoding="utf-8-sig")
if not issues.empty:
    raise ValueError("Kaariese tugevuse andmed vajavad kontrolli. Vaata faili caries_severity_issues_to_validate.csv.")
if len(tooth_rows) != teeth["caries"].eq("1").sum():
    raise ValueError("Kõigile kaariesega hammastele ei leitud tugevust.")

by_tooth = pd.DataFrame(tooth_rows, columns=tooth_columns + ["max_severity"])
by_surface = pd.DataFrame(surface_rows, columns=tooth_columns + ["tooth_surface", "caries_severity"])
by_tooth.to_csv(output_folder / "caries_severity_by_tooth.csv", index=False, encoding="utf-8-sig")
by_surface.to_csv(output_folder / "caries_severity_by_surface.csv", index=False, encoding="utf-8-sig")

print("Kaariesega hambaid jaotatud tugevuse järgi:", len(by_tooth))
for grade in ["S", "M", "L"]:
    print(grade + ":", by_tooth["max_severity"].eq(grade).sum())
print("Kahjustatud hambapindu:", len(by_surface))
print("Kinnitatud C/M erandeid:", confirmed_count)
print("Kontrollimist vajavaid kirjeid:", len(issues))
print("Salvestatud kausta:", output_folder)
