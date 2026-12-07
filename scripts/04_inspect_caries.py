# Skript 04: vaatame kaariese töölehtede päiseid ja kahte esimest isikurida.
# See on ülevaatamise abiskript; tulemused kuvatakse ekraanil.

from pathlib import Path

from openpyxl import load_workbook


# 1. Leiame interim-failid. See skript peab asuma scripts-kaustas.
project_folder = Path(__file__).resolve().parent.parent
input_folder = project_folder / "data" / "interim"

files = {
    "Jakobi": input_folder / "Tartu Püha Jakobi kalmistu hambapatoloogiad - Interim.xlsx",
    "Vastseliina": input_folder / "Hambad_Vastseliina alevikalmistu_TÜ 2645 - Interim.xlsx",
    "Kodavere": input_folder / "Hambad_Kodavere_TÜ 2666_Interim.xlsx",
}

first_data_rows = {"Jakobi": 4, "Vastseliina": 5, "Kodavere": 5}


# 2. Avame iga kalmistu kaariese töölehe.
for cemetery in files:
    workbook = load_workbook(files[cemetery], read_only=True, data_only=True)
    sheet = workbook["Kaaries"]
    first_row = first_data_rows[cemetery]

    print(f"\n=== {cemetery} ===")
    print(f"Tööleht: {sheet.title}")
    print(f"Veergude arv: {sheet.max_column}")

    # 3. Kuvame kõik päiseread enne esimest isikurida.
    for row_number in range(1, first_row):
        values = []
        for cell in sheet[row_number]:
            if cell.value is not None:
                values.append(f"{cell.column_letter}={cell.value}")
        print(f"Päiserida {row_number}: {', '.join(values)}")

    # 4. Kuvame kahe esimese isikurea kuni 20 esimest täidetud lahtrit.
    for row_number in range(first_row, first_row + 2):
        values = []
        for cell in sheet[row_number]:
            if cell.value is not None:
                values.append(f"{cell.column_letter}={cell.value}")
        print(f"Andmerida {row_number}: {', '.join(values[:20])}")

    workbook.close()
