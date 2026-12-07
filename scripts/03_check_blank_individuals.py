# Skript 03: kontrollime üldlehel tühjade hambalahtritega isikuid teistel lehtedel.

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook


# 1. Loeme skriptiga 02 koostatud isikute loendi.
project_folder = Path(__file__).resolve().parent.parent
input_folder = project_folder / "data" / "interim"
output_folder = project_folder / "data" / "processed"

candidates = pd.read_csv(
    output_folder / "blank_individuals_to_validate.csv",
    dtype={"Nr": str}, keep_default_na=False
)

files = {
    "Jakobi": input_folder / "Tartu Püha Jakobi kalmistu hambapatoloogiad - Interim.xlsx",
    "Vastseliina": input_folder / "Hambad_Vastseliina alevikalmistu_TÜ 2645 - Interim.xlsx",
    "Kodavere": input_folder / "Hambad_Kodavere_TÜ 2666_Interim.xlsx",
}

# 2. Määrame kontrollitavad andmeread ja vaatlusveerud.
# Igas reas: tööleht, esimene rida, viimane rida, esimene veerg, viimane veerg.
# Numbrid on Exceli järgi: A = 1, B = 2 jne.
# Soo, vanuse ja automaatsete loenduste veerge ei kontrollita.
# DC ja kaariese AJ veerg sisaldab isikupõhist esinemismärget.
sheet_ranges = {
    "Jakobi": [
        ("Kulumine", 4, 255, 9, 40),
        ("Kaaries", 4, 254, 5, 36),
        ("Hambakivi", 4, 254, 6, 37),
        ("AM-kaotatud", 4, 254, 6, 37),
        ("Periap. tühimikud", 4, 254, 6, 37),
        ("Taandumine", 2, 252, 5, 7),
        ("Hammaste hüpoplaasia (HH)", 4, 254, 6, 37),
        ("Patoloogiate esinemine", 2, 253, 6, 11),
        ("Kaariese tugevus", 4, 129, 5, 36),
        ("Kaariese asukoht", 4, 254, 5, 36),
        ("Hambakivi asukoht", 4, 254, 5, 36),
    ],
    "Vastseliina": [
        ("Kulumus", 4, 84, 6, 39),
        ("DC", 5, 147, 4, 36),
        ("Kaaries", 5, 147, 4, 36),
        ("DEH", 5, 147, 4, 35),
        ("PA", 5, 147, 5, 36),
        ("AM", 5, 147, 5, 36),
        ("Reduktsioon", 3, 145, 4, 4),
    ],
    "Kodavere": [
        ("Kulumus", 5, 73, 5, 36),
        ("DC", 5, 73, 4, 36),
        ("Kaaries", 5, 73, 4, 36),
        ("DEH", 5, 73, 4, 35),
        ("PA", 5, 73, 5, 36),
        ("AM", 5, 73, 5, 36),
        ("Reduktsioon", 3, 71, 4, 4),
    ],
}


# 3. Kogume ainult need vaatluslahtrid, kus kontrollitava isiku kohta on sisu.
records = []
for cemetery in files:
    person_numbers = candidates.loc[candidates["cemetery"] == cemetery, "Nr"].tolist()
    # Isikunumber võib tulla üldlehe viitevalemist; loeme selle salvestatud väärtuse.
    workbook = load_workbook(files[cemetery], read_only=True, data_only=True)

    for sheet_name, first_row, last_row, first_column, last_column in sheet_ranges[cemetery]:
        sheet = workbook[sheet_name]
        for cells in sheet.iter_rows(min_row=first_row, max_row=last_row, max_col=last_column):
            nr = cells[0].value
            if isinstance(nr, float) and nr.is_integer():
                nr = int(nr)
            nr = str(nr).strip()
            if nr not in person_numbers:
                continue

            for cell in cells[first_column - 1:last_column]:
                if cell.value is not None and str(cell.value).strip() != "":
                    records.append({
                        "cemetery": cemetery, "Nr": nr,
                        "worksheet": sheet_name, "excel_cell": cell.coordinate,
                        "source_value": str(cell.value).strip(),
                    })

    workbook.close()


# 4. Salvestame ühe kontrollfaili. Iga rida tähistab üht täidetud vaatluslahtrit.
details = pd.DataFrame(
    records, columns=["cemetery", "Nr", "worksheet", "excel_cell", "source_value"]
)
output_file = output_folder / "blank_individuals_worksheet_details.csv"
details.to_csv(output_file, index=False, encoding="utf-8-sig")

for cemetery in files:
    checked = candidates.loc[candidates["cemetery"] == cemetery]
    found = details.loc[details["cemetery"] == cemetery]
    print(f"{cemetery}: kontrollitud {len(checked)} isikut; "
          f"vaatluskirjeid leidus {found['Nr'].nunique()} isikul.")

print("Kontrollfail:", output_file)
if not details.empty:
    raise ValueError("Tühjade hambalahtritega isikutel leidus teistel lehtedel vaatluskirjeid. "
                     "Kontrolli neid enne isikute väljajätmist.")

print("Kontrollitud vaatlusveergudes neile isikutele kirjeid ei leitud.")
