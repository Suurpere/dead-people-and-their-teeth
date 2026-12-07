# Skript 10: kontrollime põhiandmeid ja loome analüüsiks vajalikud tabelid.

from pathlib import Path

import pandas as pd


# 1. Loeme skripti 09 tulemuse. Isikutunnused ja koodid säilivad tekstina.
project_folder = Path(__file__).resolve().parent.parent
output_folder = project_folder / "data" / "processed"
person_columns = ["cemetery", "Nr"]
tooth_columns = person_columns + ["tooth_position"]
model_columns = ["caries", "wear_grade", "periapical_lesion"]
inventory_columns = tooth_columns + [
    "preservation_harmonised", "caries", "caries_raw", "wear_grade", "periapical_lesion"
]

teeth = pd.read_csv(
    output_folder / "tooth_inventory_with_caries_wear_periapical_preliminary.csv",
    dtype=str, keep_default_na=False,
)
teeth = teeth[inventory_columns].copy()


# 2. Varasemate sammude kontrollfailides ei tohi olla lahendamata kirjeid.
# Skripti 03 fail kontrollib, kas tühjaks peetud isikutel leidus teisi vaatlusi.
review_files = [
    "blank_individuals_worksheet_details.csv",
    "caries_issues_to_validate.csv",
    "wear_issues_to_validate.csv",
    "periapical_issues_to_validate.csv",
]
for filename in review_files:
    review = pd.read_csv(output_folder / filename, dtype=str, keep_default_na=False)
    if not review.empty:
        raise ValueError(f"Enne lõppandmete loomist lahenda kontrollfaili {filename} kirjed.")


# 3. Kontrollime võtmeid ja lubatud koode ühes kohas enne analüüsiandmete loomist.
if teeth.empty:
    raise ValueError("Sisendtabel on tühi.")
if teeth[tooth_columns].eq("").any().any():
    raise ValueError("Hamba tunnuses on tühi väärtus.")
if teeth.duplicated(tooth_columns).any():
    raise ValueError("Tabelis on korduvaid hambakirjeid.")

allowed_values = {
    "preservation_harmonised": ["", "1", "am", "pm", "X"],
    "caries": ["", "0", "1"],
    "wear_grade": ["", "0", "1", "2", "3", "4", "5", "6", "7", "8", "C"],
    "periapical_lesion": ["", "0", "1"],
}
for column in allowed_values:
    if not teeth[column].isin(allowed_values[column]).all():
        raise ValueError(f"Veerus {column} on ootamatu kood.")

is_preserved = teeth["preservation_harmonised"] == "1"
has_status = teeth["preservation_harmonised"] != ""
is_molar = teeth["tooth_position"].str[2:].str.startswith("M")

if teeth.loc[is_preserved, model_columns].eq("").any().any():
    raise ValueError("Säilinud hambal puudub kaariese, kulumise või PA info.")
if teeth.loc[~is_preserved, ["caries", "wear_grade"]].ne("").any().any():
    raise ValueError("Mittesäilinud hambapositsioonil on kaariese või kulumise väärtus.")
if not teeth.loc[teeth["wear_grade"] == "C", "caries"].eq("1").all():
    raise ValueError("Kulumiskood C eeldab registreeritud kaariest.")
if not teeth.loc[is_preserved & ~is_molar, "wear_grade"].eq("0").all():
    raise ValueError("Mittepurihambal on ootamatu kulumiskood.")
if not teeth.loc[has_status, "periapical_lesion"].isin(["0", "1"]).all():
    raise ValueError("Teadaoleva säilimisstaatusega hambapositsioonil puudub PA info.")


# 4. Kontrollime kolme varem kinnitatud PA erandit.
jakobi_exception = (
    (teeth["cemetery"] == "Jakobi") & (teeth["Nr"] == "506") & (teeth["tooth_position"] == "LLM1")
)
part = teeth.loc[jakobi_exception]
if len(part) != 1 or not part["preservation_harmonised"].eq("").all() or not part["periapical_lesion"].eq("1").all():
    raise ValueError("Jakobi 506 LLM1 kinnitatud PA erand ei vasta oodatule.")
if teeth.loc[~has_status & ~jakobi_exception, "periapical_lesion"].ne("").any():
    raise ValueError("Teadmata säilimisstaatusega positsioonil on kinnitamata PA väärtus.")

m4_exceptions = (
    (teeth["cemetery"] == "Vastseliina") & (teeth["Nr"] == "4")
    & teeth["tooth_position"].isin(["URM4", "ULM4"])
)
part = teeth.loc[m4_exceptions]
if len(part) != 2 or not part["preservation_harmonised"].eq("X").all() or not part["periapical_lesion"].eq("0").all():
    raise ValueError("Vastseliina 4 kahe M4 positsiooni kinnitatud PA erand ei vasta oodatule.")


# 5. Kaasame isikud, kellel on vähemalt üks teadaoleva säilimisstaatusega positsioon.
# transform("any") annab sama isiku igale reale sama kaasamise otsuse.
# has_status on ajutine abiveerg ja seda väljunditesse ei salvestata.
teeth["has_status"] = has_status
keep_person = teeth.groupby(person_columns)["has_status"].transform("any")
if teeth.loc[~keep_person, model_columns].ne("").any().any():
    raise ValueError("Säilimisinfota isikul leidub patoloogia või kulumise andmeid; teda ei saa automaatselt välja jätta.")

inventory = teeth.loc[keep_person, inventory_columns].copy()
excluded_people = teeth.loc[~keep_person, person_columns].drop_duplicates()

# ML-tabelisse valime säilinud hambad, sh kulumiskoodiga C hambad.
# Selle kuue veeruga vahetabeli loeb praegu skript 15.
ml = inventory.loc[inventory["preservation_harmonised"] == "1", tooth_columns + model_columns].copy()


# 6. Salvestame kaks tabelit. Kokkuvõtte kuvame ekraanil.
inventory.to_csv(output_folder / "teeth_inventory.csv", index=False, encoding="utf-8-sig")
ml.to_csv(output_folder / "teeth_ml.csv", index=False, encoding="utf-8-sig")

print("Hambainfota isikuid välja jäetud:", len(excluded_people))
print("teeth_inventory.csv:", len(inventory), "hambapositsiooni,",
      len(inventory[person_columns].drop_duplicates()), "isikut,", len(inventory_columns), "veergu")
print("teeth_ml.csv:", len(ml), "hammast,",
      len(ml[person_columns].drop_duplicates()), "isikut,", len(ml.columns), "veergu")
print("ML-tabelis kaariesega hambaid:", ml["caries"].eq("1").sum())
print("ML-tabelis PA-ga hambaid:", ml["periapical_lesion"].eq("1").sum())
print("ML-tabelis kulumiskoodiga C hambaid:", ml["wear_grade"].eq("C").sum())
print("Salvestatud kausta:", output_folder)
