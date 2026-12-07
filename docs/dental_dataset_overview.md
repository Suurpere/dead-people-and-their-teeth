# Dental Dataset Overview

**Project:** Dental Caries, Tooth Wear, and Periapical Lesions in Medieval Estonia: A Machine Learning Study  
**Data snapshot:** Current processing outputs, reviewed on 29 November 2026
**Documentation updated:** 5 December 2026  
**Role of this document:** Describe which datasets exist, what they contain, and the number of individuals, anatomical positions, preserved teeth, and observations within them. Coding rules belong in `codebook.md`; quality-control evidence belongs in `data_validation.md`.

## 1. Dataset scope and units

The study contains osteological dental observations from **Jakobi (Tartu St Jacob's), Vastseliina, and Kodavere**. The full analytical inventory is organised by **cemetery + individual (`Nr`) + anatomical tooth position**.

An **anatomical tooth-position record is not necessarily a preserved tooth**. A position can indicate a preserved tooth (`1`), an ante-mortem or post-mortem loss (`am` or `pm`), a tooth that had not fully erupted (`X`), or an unknown status. The original source data also do not establish that every recorded position represents a permanent tooth.

The counts below describe the current interim-based processing outputs. The 713-tooth and 1,497-surface severity totals agree with the extraction record. The author's account of the manual corrections and the reported source-version differences are recorded in Section 4 of `data_validation.md`. Computational checks concern the corrected interim-based outputs.

## 2. Included individuals and main datasets

| Cemetery | Individuals included | Anatomical tooth-position records | Preserved teeth (`1`) |
|---|---:|---:|---:|
| Jakobi | 252 | 8,064 | 5,182 |
| Vastseliina | 83 | 2,658 | 1,798 |
| Kodavere | 26 | 832 | 458 |
| **Total** | **361** | **11,554** | **7,438** |

A further **441 individuals** (Jakobi 338, Vastseliina 60, and Kodavere 43) were excluded under the documented rule for individuals without usable tooth-preservation information. This is not evidence that those individuals had no teeth during life. The exclusion procedure and its verification are described in `data_validation.md`.

| Dataset in `data/processed/` | Observations | Individuals | Contents and intended use |
|---|---:|---:|---|
| `teeth_inventory.csv` | **11,554 anatomical positions** | **361** | Eight-column inventory of preserved, lost, not-fully-erupted, and unknown positions; retains `caries_raw` alongside harmonised variables |
| `teeth_ml.csv` | **7,438 preserved teeth** | **358** | Complete-case machine-learning subset with `cemetery`, `Nr`, `tooth_position`, `caries`, `wear_grade`, and `periapical_lesion` |
| `teeth_ml_with_caries_severity.csv` | **7,438 preserved teeth** | **358** | Seven-column source for PA modelling; the six `teeth_ml.csv` columns plus `max_severity` |
| `pa_train.csv` | **5,958 preserved teeth** | **286** | Training rows with identifiers, `wear_category`, `severity_category`, PA target, and five-part `cv_fold` allocation |
| `pa_test.csv` | **1,480 preserved teeth** | **72** | Test rows with the same identifiers, categories, and PA target; no `cv_fold` column |
| `caries_severity_by_tooth.csv` | **713 caries-positive teeth** | Not used as a distinct person-level denominator here | Four columns: `cemetery`, `Nr`, `tooth_position`, and derived `max_severity`; surface detail is stored separately |
| `caries_severity_by_surface.csv` | **1,497 affected-surface records** | Not applicable | One observation per recorded carious tooth surface and its severity |
| `caries_severity_issues_to_validate.csv` | **0 issue records** | Not applicable | Header-only quality-control output in the verified 25 November run |

Three included individuals have no preserved tooth eligible for `teeth_ml.csv`. The machine-learning subset contains **315 PA-positive** and **7,123 PA-negative** preserved teeth. Source-extraction and intermediate CSV files are described in `data_structure.md` rather than enumerated here.

### Current analytical file schemas

- `teeth_inventory.csv` (8 columns): `cemetery`, `Nr`, `tooth_position`, `preservation_harmonised`, `caries`, `caries_raw`, `wear_grade`, `periapical_lesion`.
- `teeth_ml_with_caries_severity.csv` (7 columns): `cemetery`, `Nr`, `tooth_position`, `caries`, `wear_grade`, `periapical_lesion`, `max_severity`.
- `pa_train.csv` (7 columns): `cemetery`, `Nr`, `tooth_position`, `wear_category`, `severity_category`, `periapical_lesion`, `cv_fold`.
- `pa_test.csv` (6 columns): the training columns except `cv_fold`.

`caries_raw` is the only source-pathology text column retained in the final inventory. Original wear and PA cell contents remain traceable to the interim workbooks and, where an issue is detected, their issue files; `wear_raw` and `periapical_raw` are not final inventory columns.

The training/test files retain the two derived predictor categories instead of duplicating their source columns. Cemetery and individual identify the grouping unit, and tooth position identifies the tooth; these are not separate predictors in the current models.

| Modelling subset | PA-positive teeth | PA-negative teeth | PA proportion |
|---|---:|---:|---:|
| Training | 249 | 5,709 | 4.18% |
| Test | 66 | 1,414 | 4.46% |

The person groups are disjoint. All training teeth from one person share one `cv_fold` value. The test rows have no fold assignment. Model comparisons and the existing test evaluation are reported in [pa_modelling_overview.md](pa_modelling_overview.md).


## 3. Tooth preservation and availability

| Cemetery | Preserved `1` | Lost `am` | Lost `pm` | Not fully erupted `X` | Unknown | Total positions |
|---|---:|---:|---:|---:|---:|---:|
| Jakobi | 5,182 | 400 | 405 | 754 | 1,323 | 8,064 |
| Vastseliina | 1,798 | 84 | 168 | 161 | 447 | 2,658 |
| Kodavere | 458 | 16 | 58 | 50 | 250 | 832 |
| **Total** | **7,438** | **500** | **631** | **965** | **2,020** | **11,554** |

`X` denotes a tooth **not fully erupted**, not an absent or unpreserved tooth. Vastseliina's two additional explicitly recorded `M4` positions are included in its `X` count.

The **2,020 unknown positions** include harmonised blanks derived from original `NA`, Jakobi `?`, and genuinely empty source cells. Their original meanings cannot be disaggregated from `teeth_inventory.csv` alone. For these source distinctions, consult the interim workbooks and `codebook.md`.

## 4. Dental caries

| Cemetery | Caries recorded (`1`) | Caries not recorded (`0`) | Unknown | Preserved teeth assessed for caries | Caries-positive among assessed |
|---|---:|---:|---:|---:|---:|
| Jakobi | 562 | 4,620 | 2,882 | 5,182 | 10.85% |
| Vastseliina | 128 | 1,670 | 860 | 1,798 | 7.12% |
| Kodavere | 23 | 435 | 374 | 458 | 5.02% |
| **Total** | **713** | **6,725** | **4,116** | **7,438** | **9.59%** |

The caries percentage is **713 / 7,438**, not 713 / 11,554. Unknown positions are not counted as caries-negative teeth.

### Caries severity and affected surfaces

The validated severity extraction contains **713 caries-positive teeth**, each with matching surface and severity information, and **1,497 affected-surface records**. Its cemetery breakdown is 562 teeth in Jakobi, 128 in Vastseliina, and 23 in Kodavere. All required pairings were complete in the current run, and the quality-control output contained **zero unresolved records**.

The tooth-level **maximum severity** is derived from the individual surfaces. The two positive-case severity files cannot by themselves provide a denominator of caries-free teeth. Script `15` joins the tooth-level maximum to the complete preserved-tooth dataset, producing `teeth_ml_with_caries_severity.csv`. All 713 caries-positive teeth have a grade; the other 6,725 teeth have an empty `max_severity` because no carious lesion is recorded. For modelling, this becomes the explicit `no_caries` category.

## 5. Periapical lesions (PA)

| Cemetery | PA positive (`1`) | PA negative (`0`) | PA unknown | Positions with known PA | PA-positive among known |
|---|---:|---:|---:|---:|---:|
| Jakobi | 330 | 6,412 | 1,322 | 6,742 | 4.89% |
| Vastseliina | 110 | 2,101 | 447 | 2,211 | 4.98% |
| Kodavere | 10 | 572 | 250 | 582 | 1.72% |
| **Total** | **450** | **9,085** | **2,019** | **9,535** | **4.72%** |

**PA has a different assessment population from caries.** Some PA observations are associated with `am` or `pm` tooth-loss positions, where assessable alveolar bone remains. Among **preserved teeth only**, PA occurs in **315 / 7,438 (4.24%)**. One explicitly validated positive PA observation has unknown preservation; therefore, PA-unknown positions total 2,019 rather than 2,020.

## 6. Tooth wear

| Cemetery | Preserved molars | Unworn molars (`0`) | Molars graded `1`–`8` | Crown destroyed by caries (`C`) | Preserved non-molars coded `0` |
|---|---:|---:|---:|---:|---:|
| Jakobi | 1,283 | 157 | 1,049 | 77 | 3,899 |
| Vastseliina | 558 | 28 | 510 | 20 | 1,240 |
| Kodavere | 143 | 20 | 119 | 4 | 315 |
| **Total** | **1,984** | **205** | **1,678** | **101** | **5,454** |

All **1,984 preserved molars** have one of the verified wear categories `0`, `1`–`8`, or `C`. The non-molar value `0` follows the agreed rule for assessable, preserved non-molars with no recorded wear. It is not equivalent to a routinely measured molar wear grade. Wear `C` is a separate non-numeric category linked by definition to caries.

## 7. Interpretation and analytical boundaries

- **Different denominators:** Report whether a percentage uses anatomical positions, positions with known PA, preserved teeth, or preserved molars. These populations are not interchangeable.
- **Within-individual dependence:** Multiple teeth belong to the same person. Analyses and train/test partitioning must take account of the grouped identifier `(cemetery, Nr)` rather than assuming tooth rows are independent individuals.
- **Selection and dentition:** `teeth_ml.csv` includes only preserved, completely coded teeth. The harmonised preserved-tooth indicator does not guarantee permanent dentition.
- **Not-fully-erupted teeth:** `X` positions currently have unknown caries and wear values and are excluded from the machine-learning subset. This is an implemented selection rule, not evidence that caries, calculus, or exceptional wear is osteologically impossible.
- **Caries severity:** Severity tables are restricted to caries-positive teeth; derived maximum tooth severity must not replace the source surface-specific grades.
- **Association versus causality:** Descriptive co-occurrence does not establish that one pathology caused another. Detailed relationship results and figures belong in the EDA outputs under `results/eda/`.

**Cross-reference:** `codebook.md` defines code interpretation; `data_structure.md` documents the sources and mapping; `data_validation.md` records the checks and individually verified exceptions.
