
from pathlib import Path

import pandas as pd

# 1. Määrame Exceli failide asukohad.

project_folder = Path(__file__).resolve().parent.parent
raw_folder = project_folder / "data" / "raw"

kodavere_fail = raw_folder / "Hambad_Kodavere_TÜ 2666.xlsx"
vastseliina_fail = raw_folder / "Hambad_Vastseliina alevikalmistu_TÜ 2645.xlsx"
jakobi_fail = raw_folder / "Tartu Püha Jakobi kalmistu hambapatoloogiad.xlsx"


# 2. Vaatame, millised töölehed on igas failis.

print("KODAVERE töölehed:")
print(pd.ExcelFile(kodavere_fail).sheet_names)

print("\nVASTSELIINA töölehed:")
print(pd.ExcelFile(vastseliina_fail).sheet_names)

print("\nPÜHA JAKOBI töölehed:")
print(pd.ExcelFile(jakobi_fail).sheet_names)


# 3. Loeme sisse kolme kalmistu üldtabelid.
# header=None: säilitame päiseread.
# keep_default_na=False: eristame NA ja tühje lahtreid.

kodavere = pd.read_excel(
    kodavere_fail,
    sheet_name="Üldinfo",
    header=None,
    keep_default_na=False
)

vastseliina = pd.read_excel(
    vastseliina_fail,
    sheet_name="Üldinfo",
    header=None,
    keep_default_na=False
)

jakobi = pd.read_excel(
    jakobi_fail,
    sheet_name="Üld",
    header=None,
    keep_default_na=False
)


# 4. Kontrollime tabelite mõõtmeid ja esimesi ridu.

print("\nKODAVERE mõõtmed:", kodavere.shape)
print(kodavere.iloc[:4, :12].to_string(index=True, header=False))

print("\nVASTSELIINA mõõtmed:", vastseliina.shape)
print(vastseliina.iloc[:4, :12].to_string(index=True, header=False))

print("\nPÜHA JAKOBI mõõtmed:", jakobi.shape)
print(jakobi.iloc[:5, :12].to_string(index=True, header=False))


# 5. Eraldame indiviidide andmeread.
# Pandase indeksid algavad nullist.

kodavere_indiviidid = kodavere.iloc[3:72]       # Exceli read 4–72
vastseliina_indiviidid = vastseliina.iloc[3:146] # Exceli read 4–146
jakobi_indiviidid = jakobi.iloc[4:594]          # Exceli read 5–594

print("\nIndiviidide andmeridade arv:")
print("Kodavere:", len(kodavere_indiviidid))
print("Vastseliina:", len(vastseliina_indiviidid))
print("Püha Jakobi:", len(jakobi_indiviidid))


# 6. Kontrollime NA ja tühjade lahtrite eristamist.
# Loendame kõiki andmeploki veerge, mitte ainult hambaid.

print("\nNA väärtusi:")
print("Kodavere:", (kodavere_indiviidid == "NA").sum().sum())
print("Vastseliina:", (vastseliina_indiviidid == "NA").sum().sum())
print("Püha Jakobi:", (jakobi_indiviidid == "NA").sum().sum())

kodavere_hambad = kodavere_indiviidid.iloc[:, 4:36]
vastseliina_hambad = vastseliina_indiviidid.iloc[:, 5:39]
jakobi_hambad = jakobi_indiviidid.iloc[:, 8:40]

print("\nHambapositsioone, mille kohta on info registreeritud:")
print("Kodavere:", (kodavere_hambad != "").sum().sum())
print("Vastseliina:", (vastseliina_hambad != "").sum().sum())
print("Püha Jakobi:", (jakobi_hambad != "").sum().sum())

