# Data Validation Report

**Project:** Dental Caries, Tooth Wear, and Periapical Lesions in Medieval Estonia: A Machine Learning Study  
**Original validation:** 25 November 2026  
**Documentation and reproducibility review:** 5 December 2026  
**Scope:** Goal 1 – harmonised inventory, severity extraction and merge, and preparation of person-based PA modelling subsets  
**Status:** The interim-based processing outputs passed the implemented consistency checks; zero unresolved caries severity issues were reported. The computational workflow starts from the corrected interim workbooks.

## 1. Purpose and evidence

This report records **which checks were performed, which source discrepancies required manual review, and which final outputs passed validation**. The meanings of codes are defined in `codebook.md`, source structures in `data_structure.md`, and dataset counts and denominators in `dental_dataset_overview.md`.

Evidence includes execution records from 25 November 2026, the finalisation and extraction checks, and the later CSV consistency checks. The 29 November project review also reports a rerun from the interim files: processing and EDA outputs agreed apart from line endings, and model outputs agreed except for KNN. This report distinguishes these computational checks from the earlier inventory-sheet checks and skeleton re-examinations. It does not claim a new osteological review of every observation.

## 2. Data integrity and consistency checks

| Validation area | Check | Outcome |
|---|---|---|
| Source versions | Keep available raw copies separate; processing uses corrected interim workbooks | Interim-based reproduction is supported; the compared raw copies do not contain all later wear observations |
| Tooth-position mapping | Cemetery-specific tooth groups, `M4` handling, and exclusion of summary/count columns | Mappings implemented and checked by processing scripts |
| Cross-worksheet matching | Use `cemetery`, text-valued `Nr`, and harmonised tooth position – not Excel row number | Join rule implemented and validated |
| Keys and coding | Check non-empty, unique composite identifiers and permitted preservation, caries, wear, and PA values | Finalisation checks passed |
| Inter-variable consistency | Validate preserved-tooth caries/wear completeness, wear `C` with caries, PA rules, and manually confirmed exceptions | Finalisation checks passed |
| Severity and surfaces | Validate caries-positive teeth, ordered severity–surface pairings, duplicate surfaces, and contradictory detail | All **713** caries-positive teeth matched; **0** issues |
| Workbook access | Inspect the current caries, wear, and PA worksheets across all three cemeteries | Diagnostic scripts `03`, `04`, `06`, and `08` completed with exit code `0` |
| Severity merge | Script `15`: match the 713 graded teeth to all caries-positive ML keys and preserve verified C/M cases | `teeth_ml_with_caries_severity.csv`: 7,438 rows, 7 columns; no unmatched positive teeth |
| Modelling subsets | Script `16`: disjoint people, complete tooth allocation, both PA classes, and one CV part per person | Training: 5,958 teeth / 286 people; test: 1,480 teeth / 72 people; five training CV parts |

The diagnostic scripts establish that the expected worksheets could be read and their layouts inspected. Their success does not by itself mean that every source cell underwent a separate osteological review; the more extensive consistency tests are applied in the processing and extraction scripts.

## 3. Inclusion and validated core datasets

**441 individuals** with no usable recorded tooth-preservation entries were reviewed before exclusion: **338 Jakobi, 60 Vastseliina, and 43 Kodavere**. Their keys in `blank_individuals_to_validate.csv` match the individuals excluded from the final inventory. The current simplified script `03` inspects configured observation-cell ranges, excluding sex, age, and automatic count columns. Its supplied `blank_individuals_worksheet_details.csv` contains **0 observation rows**.

An earlier exploratory check reported that **103** of these identifiers appeared on other worksheets. That historical identifier/metadata finding is different from the current check for populated observation cells and must not be reported as 103 current pathology observations. The agreed exclusion rule was retained. Exclusion does not imply that these individuals had no teeth in life.

`10_finalize_datasets.py` passed its implemented key, code, consistency, and verified-exception checks, yielding:

| Validated output | Individuals | Records |
|---|---:|---:|
| `teeth_inventory.csv` | **361** | **11,554 anatomical tooth positions** |
| `teeth_ml.csv` | **358** | **7,438 preserved teeth** |

The comprehensive inventory includes preserved teeth, losses, not-fully-erupted teeth (`X`), and unknown positions. The ML subset is restricted to preserved teeth with complete harmonised caries, wear, and PA observations. Detailed cemetery-level counts and disease distributions are maintained in `dental_dataset_overview.md`.

## 4. Manual source corrections and verified exceptions

The project author confirms that all corrections and additions to the interim workbooks were based on re-examination of the skeletal remains or checks against the osteological inventory sheets. The corrected interim workbooks serve as the input data for subsequent processing. The Python scripts reproduce the subsequent data-processing steps, but do not automatically repeat the preceding manual checks.

| Source case | Confirmed decision |
|---|---|
| **Jakobi – 15 ambiguous `1/X` preservation entries** | Manually resolved as **10 preserved (`1`)** and **5 not fully erupted (`X`)** |
| **Kodavere – `PH` in a tooth cell** | Harmonised as `1`; distinct from `PH` and `JH` summary/count columns |
| **Jakobi `?` and Kodavere/Vastseliina `NA`** | Harmonised to unknown preservation; original distinctions remain inspectable in the interim workbooks |
| **Jakobi individual `506`, `LLM1`** | Retain explicitly confirmed **PA = 1**, although preservation status is unknown |
| **Vastseliina individual `4`, `URM4` and `ULM4`** | Retain `X` with manually confirmed **PA = 0**; the PA worksheet lacks `M4` columns, so the decision must not be generalised |
| **Vastseliina individual `35`, `LLM2`** | The project record states that the earlier combination of `X` and wear `C` was corrected and `C` removed. The compared raw copy lacks the wear sheet, so this individual correction cannot be checked against that raw file |
| **Jakobi individual `1`, `ULM1`; Kodavere individual `30`, `LRM2`** | Both wear `C` and maximum source caries severity `M` were checked and retained; severity was **not** silently changed to `L` |

The current scripts include controls for the specified PA and wear `C`/severity exceptions. Any later disagreement or change to one of these values requires another review of the corresponding interim record and, where needed, an explicit processing-rule update. The code `X` denotes a tooth not fully erupted, **not an absent tooth**; no automatic caries or wear negatives are assigned to `X` positions.

**Reported raw-to-interim differences**

The following summary records differences reported in the earlier workbook comparison.

| Workbook / area | Reported difference |
|---|---|
| Jakobi wear | The compared raw copy has no `Kulumine` sheet. The interim data contain 1,283 molar wear records not found in the raw sheets. |
| Vastseliina wear | The compared raw copy has no `Kulumus` sheet. |
| Jakobi preservation, J94 | Individual `69`, tooth `URM2`: `X` → `1`. |
| Jakobi preservation, R94 | Individual `69`, tooth `ULI2`: `pm` → `X`. |
| Jakobi preservation, Z132 | Individual `104`, tooth `LLM2`: `1` → `pm`. |
| Jakobi preservation, V307 | Individual `280`, tooth `ULM1`: `1` → `am`. |
| Jakobi caries presence | Positive caries entries were added at W15 and S207 on the `Kaaries` sheet. |
| Jakobi caries severity | 45 cells differ on the `Kaariese tugevus` sheet. |
| Jakobi affected surfaces | 10 cells differ on the `Kaariese asukoht` sheet. |
| Vastseliina individual 17 | Cell G21 on the `Kaaries` sheet changed from `m3b3d3l3o` to `3m3b3d3l3o`. |
| Kodavere wear | 36 cells were blank in the raw copy and populated in the interim copy for individuals 22, 23, 25, 28, 30, 37, 49, 50, 57, and 67. |

## 5. Caries severity extraction: original validation and current agreement

On **25 November 2026**, the recorded run of `14_extract_caries_severity.py` used the corrected interim files. The run finished with **exit code `0`** and produced:

| Validation measure | Confirmed result |
|---|---:|
| Caries-positive teeth with fully matched severity and surface entries | **713 / 713** |
| Affected-surface records | **1,497** |
| Incomplete tooth-level extractions | **0** |
| Records requiring further review | **0** |
| Additional review warnings | **0** |
| Previously verified `C`/`M` exceptions retained | **2** |
| Teeth with wear `C` | **101** |

Caries-positive teeth by cemetery: **Jakobi 562**, **Vastseliina 128**, and **Kodavere 23**. The validation issue file, `caries_severity_issues_to_validate.csv`, contains the header but no outstanding issue rows in the confirmed run.

## 6. Current merge, split, and category-table checks

The supplied severity files contain 713 unique tooth keys and 1,497 surface records. The tooth-level file has only the three identifiers and `max_severity`; the surface file has the three identifiers, `tooth_surface`, and `caries_severity`. All 713 positive ML teeth match the tooth-severity keys. The 7,438-row merged analytical table retains the original six ML columns and adds `max_severity`; the 6,725 teeth without recorded caries have an empty grade. The two verified C/M cases remain present.

The current modelling files contain seven columns in training and six in testing. The person-key sets are disjoint, the tooth keys form a complete partition of the analytical table, and the PA-positive counts are 249 in training and 66 in testing. All training teeth have a fold value from 1 to 5, all teeth from a person share one value, and both PA classes are present in each paired fitting and validation part. These are checks on the existing allocation, not a newly drawn split.

| Supplied current control file | Outstanding observation/issue rows |
|---|---:|
| `blank_individuals_worksheet_details.csv` | 0 |
| `caries_issues_to_validate.csv` | 0 |
| `wear_issues_to_validate.csv` | 0 |
| `periapical_issues_to_validate.csv` | 0 |
| `caries_severity_issues_to_validate.csv` | 0 |

The 441-row candidate list is a list of reviewed individuals, not an unresolved-issue file. The script `26` tables have 4 severity rows, 11 wear-category rows, and 39 observed joint categories. Each table accounts for 7,438 teeth and 315 PA cases; the marginal sums of the joint table match the separate tables, and the percentages agree with the counts.

## 7. Current assessment

**Final assessment:** The interim-based inventory and caries severity extraction passed the specified consistency checks. No unresolved severity-extraction rows were reported. These computational checks assess the internal consistency of the processed data. The author's account of the manual corrections and the reported source-version differences are recorded in Section 4.

**Reproducibility note:** Retain the exact corrected interim workbooks, successful execution records, and package-version records. Keep raw copies unchanged by the processing scripts.
