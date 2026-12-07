# Skript 06: vaatame kulumise töölehtede esimest kaheksat rida.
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
sheet_names = {"Jakobi": "Kulumine", "Vastseliina": "Kulumus", "Kodavere": "Kulumus"}


# 2. Avame iga kalmistu kulumise töölehe.
for cemetery in files:
    workbook = load_workbook(files[cemetery], read_only=True, data_only=True)
    sheet_name = sheet_names[cemetery]
    if sheet_name not in workbook.sheetnames:
        raise ValueError(f"{cemetery}: töölehte {sheet_name!r} ei leitud.")
    sheet = workbook[sheet_name]

    print(f"\n=== {cemetery}: {sheet_name} ===")
    # Mõõtmed näitavad töölehe tehnilist ulatust, mitte isikute arvu.
    print(f"Töölehe suurus: {sheet.max_row} rida, {sheet.max_column} veergu")
    print("Esimesed 8 rida (veerud A–AT):")

    # 3. Kuvame täidetud lahtrid koos nende Exceli veerutähisega.
    for row_number, cells in enumerate(sheet.iter_rows(min_row=1, max_row=8, max_col=46), start=1):
        values = []
        for cell in cells:
            if cell.value is not None:
                value = str(cell.value).strip()
                if value != "":
                    values.append(f"{cell.column_letter}={value}")

        if values:
            print(f"Rida {row_number}: {', '.join(values)}")
        else:
            print(f"Rida {row_number}: (tühi)")

    workbook.close()
