# Source Data Structure

**Project:** Dental Caries, Tooth Wear, and Periapical Lesions in Medieval Estonia: A Machine Learning Study  
**Version:** 5 December 2026  
**Role of this document:** Describe the workbook layout, relevant worksheets, record ranges, tooth-position mappings, and input/output locations. The meanings of source codes are defined in `codebook.md`.

## 1. Source workbooks and processing locations

The study covers three medieval Estonian cemetery assemblages. In the Excel sources, each individual has an identifier (`Nr`), and individual tooth positions appear in columns. Preservation, caries, wear, and periapical lesions are recorded on different worksheets.

| Cemetery | Source filename (`data/raw/`) | Corrected processing filename (`data/interim/`) |
|---|---|---|
| Jakobi – Tartu St Jacob's | `Tartu Püha Jakobi kalmistu hambapatoloogiad.xlsx` | `Tartu Püha Jakobi kalmistu hambapatoloogiad - Interim.xlsx` |
| Vastseliina | `Hambad_Vastseliina alevikalmistu_TÜ 2645.xlsx` | `Hambad_Vastseliina alevikalmistu_TÜ 2645 - Interim.xlsx` |
| Kodavere | `Hambad_Kodavere_TÜ 2666.xlsx` | `Hambad_Kodavere_TÜ 2666_Interim.xlsx` |

The `data/raw/` directory retains the source copies available to the project; scripts must not modify them. These copies do not contain every observation present in the later interim workbooks. Where Excel input is required, the processing scripts use the corrected interim workbooks; later stages read the explicitly named CSV files in `data/processed/`. The current lineage includes scripts `15` and `16` as shown below.

The project author confirms that all corrections and additions to the interim workbooks were based on re-examination of the skeletal remains or checks against the osteological inventory sheets. The corrected interim workbooks are the starting point for the Python workflow, which reproduces subsequent processing but not the preceding manual checks. Script 01 inspects the available raw structure; scripts 02 onwards use the corrected interim workbooks where Excel input is required. The source-version differences reported in the earlier workbook comparison are summarised in Section 4 of data_validation.md.

## 2. General tooth-preservation worksheets

| Cemetery | Worksheet | Individual rows in Excel | Anatomical tooth columns | Mapped positions |
|---|---|---|---|---:|
| Jakobi | `Üld` | 5–594 | `I`–`AN` | 32 |
| Vastseliina | `Üldinfo` | 4–146 | `F`–`AM` | 34 mapped columns, including two additional `M4` columns |
| Kodavere | `Üldinfo` | 4–72 | `E`–`AJ` | 32 |

Ranges are **one-based Excel coordinates**. Some individuals have all tooth-position cells blank. The presence of a nominal tooth-position column does not demonstrate tooth presence or preservation.

### Anatomical order

| Cemetery | Tooth-group sequence from left to right in the source sheet |
|---|---|
| Jakobi | Upper right (`UR`) → upper left (`UL`) → **lower left (`LL`) → lower right (`LR`)** |
| Vastseliina | Upper right (`UR`) → upper left (`UL`) → **lower right (`LR`) → lower left (`LL`)** |
| Kodavere | Upper right (`UR`) → upper left (`UL`) → **lower right (`LR`) → lower left (`LL`)** |

The lower-jaw group order is different for Jakobi. The order and original Excel column letters are captured in `data/processed/tooth_position_mapping.csv` by `02_prepare_tooth_inventory.py`. The mapping must be applied before matching the pathology worksheets.

**Additional `M4` positions:** Vastseliina has two extra upper-jaw fourth-molar columns (`URM4` and `ULM4`). The processed inventory retains the two explicitly recorded `X` positions for individual `4`. `M4` is not another label for `M3`, and an empty additional-molar source cell is not automatically a recorded position.

### Exclusions from the general source ranges

Jakobi row `4` is a section heading. Rows `596`–`615` belong to the separate `Kroonuaia tn 2010` section and are outside this study. In the other workbooks, Kodavere row `73` and Vastseliina row `147` are outside the general individual ranges and must not be added as individuals. Kodavere `PH` and `JH` summary/count columns are not tooth-position columns.

## 3. Pathology worksheets and layouts

| Cemetery | Observation | Worksheet | Individual rows used by merging script | Tooth-position columns |
|---|---|---|---|---|
| Jakobi | Caries presence | `Kaaries` | 4–254 | `E`–`AJ` (32) |
| Jakobi | Caries severity | `Kaariese tugevus` | Matched by `Nr`, with worksheet header and tooth-map checks | `E`–`AJ` (32) |
| Jakobi | Affected surfaces | `Kaariese asukoht` | Matched by `Nr`, with worksheet header and tooth-map checks | `E`–`AJ` (32) |
| Jakobi | Wear | `Kulumine` | 4–255 | `I`–`AN` (32) |
| Jakobi | PA | `Periap. tühimikud` | 4–254 | `F`–`AK` (32) |
| Vastseliina | Caries presence, severity, and surfaces | `Kaaries` | 5–147 | `D`–`AI` (32) |
| Vastseliina | Wear | `Kulumus` | 4–84 | Mapped 34 positions, including two `M4` columns |
| Vastseliina | PA | `PA` | 5–147 | `E`–`AJ` (32) |
| Kodavere | Caries presence, severity, and surfaces | `Kaaries` | 5–73 | `D`–`AI` (32) |
| Kodavere | Wear | `Kulumus` | 5–73 | `E`–`AJ` (32) |
| Kodavere | PA | `PA` | 5–73 | `E`–`AJ` (32) |

The ranges above reflect the active merging scripts. A worksheet's `max_row` may be much larger because of formatting or formula cells; it does **not** define the valid individual range. For example, Vastseliina's wear and PA sheets have large technical worksheet extents.

**Different representation of caries detail:** Jakobi uses separate `Kaariese tugevus` and `Kaariese asukoht` worksheets, whereas Kodavere and Vastseliina encode severity–surface pairs within each `Kaaries` tooth cell. The extraction procedure preserves this distinction without assuming that corresponding individuals occupy identical Excel rows.

**Missing `M4` PA columns:** The Vastseliina `PA` sheet has no separate `M4` columns. The two confirmed `M4` PA values are documented as individual decisions in `data_validation.md`; no general negative value is inferred solely from the missing columns.

## 4. Record matching and data lineage

Each observation is matched across worksheets by:

`cemetery` + `Nr` (text) + harmonised `tooth_position`

Excel row numbers and bare column numbers are **not valid join keys**. Header checks and the cemetery-specific tooth-position mapping protect against apparent one-column shifts between worksheets.

| Stage | Script | Principal derived output (`data/processed/`) |
|---|---|---|
| Preservation and mapping | `02_prepare_tooth_inventory.py` | `tooth_inventory_preliminary.csv`, `tooth_position_mapping.csv`, `blank_individuals_to_validate.csv` |
| All-blank observation inspection | `03_check_blank_individuals.py` | `blank_individuals_worksheet_details.csv` |
| Caries merge | `05_merge_caries.py` | `tooth_inventory_with_caries_preliminary.csv` |
| Wear merge | `07_merge_wear.py` | `tooth_inventory_with_caries_and_wear_preliminary.csv` |
| PA merge | `09_merge_periapical.py` | `tooth_inventory_with_caries_wear_periapical_preliminary.csv` |
| Finalisation and selection | `10_finalize_datasets.py` | `teeth_inventory.csv`, `teeth_ml.csv` |
| Caries severity and surfaces | `14_extract_caries_severity.py` | `caries_severity_by_tooth.csv`, `caries_severity_by_surface.csv`, `caries_severity_issues_to_validate.csv` |
| Severity merge into preserved-tooth data | `15_merge_caries_severity.py` | `teeth_ml_with_caries_severity.csv` |
| Person-based modelling split and CV allocation | `16_prepare_pa_modelling.py` | `pa_train.csv`, `pa_test.csv` |

Scripts `04`, `06`, and `08` inspect workbook structure. Script `03` checks the observation cells of the individuals listed by script `02`; metadata or an identifier appearing elsewhere is not itself a tooth observation. These checks do not modify the merged inventory.

Scripts `11`–`13` produce five EDA CSV files and three PNG figures in `results/eda/`. Script `26` adds three category-summary CSV files in the same directory. Scripts `17`–`24` and `27` read `pa_train.csv`; script `25` reads both `pa_train.csv` and `pa_test.csv`. Script `28` reads model-result CSV files and writes `results/modelling/pa_experiment_summary.csv`. See [eda_summary.md](eda_summary.md) for descriptive results and [pa_modelling_overview.md](pa_modelling_overview.md) for the modelling comparison and evaluation.

**Data boundary:** `data_structure.md` describes *where records are stored and how they are linked*. For code meanings, see `codebook.md`; for verified data-quality decisions, see `data_validation.md`; for counts and compositions of the resulting datasets, see `dental_dataset_overview.md`.

## 5. Execution and environment

Scripts are stored in `scripts/`. All scripts, including `01_data_inspection.py`, resolve project input paths relative to their own file location. Running commands from the project root remains the documented convention. Install the principal package versions using `python -m pip install -r requirements.txt`. These versions are a reference configuration, not a recovered complete lockfile for all historical runs. KNN results have an explicit cross-environment reproducibility limitation; see `pa_modelling_overview.md`.
