# Codebook: Dental Preservation and Pathology Variables

**Project:** Dental Caries, Tooth Wear, and Periapical Lesions in Medieval Estonia: A Machine Learning Study  
**Study focus:** Associations between dental caries, tooth wear, and periapical lesions  
**Terminology:** PA = periapical lesions; Estonian: hambajuure tühimikud  
**Version:** 5 December 2026  
**Role of this document:** Define the osteological meaning of codes and the harmonisation rules applied to them. Source layouts belong in `data_structure.md`, dataset counts in `dental_dataset_overview.md`, and evidence of completed checks in `data_validation.md`.

## 1. Observation unit and identifiers

The unit of observation is an **anatomical tooth position for an individual in a cemetery**. A mapped tooth position does not establish that a tooth was present or that the tooth was permanent. Records are identified by the composite key:

`cemetery` + `Nr` + `tooth_position`

`Nr` is stored as text to preserve identifiers such as `1a` and `1b`. The tooth label combines jaw, side, and tooth type, for example `URM1` (upper-right first molar) or `LLPM2` (lower-left second premolar). `I1` and `I2` denote incisors, `C` a canine, `PM1` and `PM2` premolars, and `M1`–`M3` molars. Explicitly recorded additional `M4` positions are distinct from `M3`.

The letter `C` in a **tooth-position label** denotes a canine; the value `C` in the **wear column** has a different meaning (Section 4).

## 2. Tooth preservation (`preservation_harmonised`)

Preservation status comes from `Üld` (Jakobi) or `Üldinfo` (Vastseliina and Kodavere).

| Source entry | Osteological interpretation | Harmonised value |
|---|---|---|
| `1` | Preserved tooth | `1` |
| `PH` in a Kodavere tooth-position cell | Preserved deciduous tooth | `1` |
| `am` | Tooth lost ante mortem | `am` |
| `pm` | Tooth lost post mortem | `pm` |
| `X` | Tooth not fully erupted into the oral cavity; a developing tooth or tooth germ was present | `X` |
| `NA` in Kodavere or Vastseliina | Jaw segment for that position was not preserved | Empty (unknown) |
| `?` in Jakobi | Same meaning as `NA` | Empty (unknown) |
| Empty tooth-position cell | No assessable status recorded | Empty (unknown) |

**`X` does not mean missing or unpreserved.** A tooth coded `X` may have been partially erupted. Depending on eruption and preservation, caries or dental calculus can sometimes be observed and wear may exceptionally be observed. None of these conditions may be inferred solely from `X`. The current processing pipeline nevertheless leaves **caries and wear unknown** at `X` positions unless an explicit review and processing-rule update authorise a different interpretation. A positive caries or wear source entry at an `X` position is flagged for review, not silently changed to zero. This restriction does not apply to an explicitly recorded PA lesion: PA may be positive at an `X` position under Section 5.

The original `NA`, `?`, and empty-cell distinctions are not separately stored in the harmonised preservation column. They can be recovered only from the source or interim workbooks. Similarly, the harmonised value `1` does not establish permanent dentition: original Kodavere `PH` is merged with `1`, and Jakobi does not systematically distinguish deciduous teeth in its preservation code.

**Do not confuse** `PH` and `JH` summary/count columns in Kodavere with individual tooth-position cells. Summary columns are excluded from extraction.

## 3. Dental caries (`caries`)

The binary variable represents **recorded caries on a preserved tooth**, not lifetime caries experience.

| Harmonised value | Meaning and assignment |
|---|---|
| `1` | Valid positive caries entry on a tooth with preservation `1` |
| `0` | Preservation `1`, tooth position covered by the caries worksheet, and no recorded caries or unresolved contradiction |
| Empty (unknown) | Caries status not established under the current processing rules, including preservation `am`, `pm`, `X`, or unknown |

Jakobi uses `1` on the `Kaaries` worksheet for presence. Kodavere and Vastseliina encode positive lesions as severity–surface pairs, for example `1m2d3o`. A blank caries cell is negative **only when the preservation and worksheet-coverage rules allow it**. A positive caries entry with `X` must be reviewed for possible observability; it is not osteologically impossible. A recorded positive value on a lost or unknown-status tooth must also be reviewed rather than silently accepted or discarded.

### 3.1. Caries severity

| Harmonised grade | Kodavere / Vastseliina source | Jakobi source | Meaning |
|---|---|---|---|
| `S` | `1` | `S` | Small lesion |
| `M` | `2` | `M` | Moderate lesion |
| `L` | `3` | `L` | Large lesion |

Severity is **surface-specific**: one tooth can have different grades on different surfaces. The maximum grade in the tooth-level severity dataset is a **derived summary**, not an original whole-tooth measurement.

### 3.2. Affected surfaces

| Code | Surface |
|---|---|
| `m` | Mesial |
| `d` | Distal |
| `b` | Buccal |
| `l` | Lingual |
| `o` | Occlusal |
| `h` | Labial |

The unsupported historical surface code `a` is not part of the current accepted vocabulary. Other unsupported or ambiguous tokens are flagged.

- **Kodavere and Vastseliina:** Severity and surface are paired inside one `Kaaries` cell (`1m2d3o` means small mesial, moderate distal, and large occlusal lesions).
- **Jakobi:** The `Kaaries`, `Kaariese tugevus`, and `Kaariese asukoht` worksheets provide presence, ordered severity letters, and ordered surface codes. The number and order of grades and surfaces must correspond after accepted separators are removed.

Repeated surfaces, missing detail, unrecognised codes, and inconsistent severity–surface pairings require review. Original per-surface information is preserved in `caries_severity_by_surface.csv`; it must not be replaced by the tooth-level maximum.

## 4. Tooth wear (`wear_grade`)

Wear is read from the `Kulumine` or `Kulumus` worksheet in the corrected interim workbooks. The compared raw copies do not contain all these worksheets or observations; the manual preparation and reported version differences are described in Section 4 of `data_validation.md`. Recorded grades `1`–`8` are **ordinal**, not continuous measurements. They are used for preserved molars; an ordinary non-molar with a blank wear cell is handled differently.

| Harmonised value | Meaning | Applied rule |
|---|---|---|
| `0` | Unworn molar, or a non-molar with no recorded wear under the agreed rule | An explicitly verified unworn molar is coded `0`. A preserved, assessable non-molar with a matched but blank wear cell also receives `0` by convention; this is not a measurement on the molar wear scale |
| `1`–`8` | Recorded molar wear grade | Preserved molar with a valid graded observation |
| `C` | Wear unassessable because caries destroyed the crown | Preserved molar with confirmed `caries = 1`; keep as a distinct category |
| Empty (unknown) | Wear not established | Tooth lost `am` or `pm`, preservation unknown, or `X` under the current pipeline |

A preserved molar with an unexpectedly blank wear cell is **flagged**, not automatically coded `0`. The value `C` is neither a numeric grade `9` nor a synonym for severe caries grade `L`: caries severity and crown destruction describe different observations. Two verified teeth have wear `C` and a recorded maximum lesion severity of `M`; both values are preserved (details in `data_validation.md`).

`X` is a **not-fully-erupted tooth**, not an absent tooth. Exceptional wear could be observable, but the current pipeline does not automatically assign a wear grade to `X`. Recorded positive wear on such a tooth requires manual source review and an explicit rule change before harmonised inclusion.

## 5. Periapical lesions (`periapical_lesion`, PA)

The source is `Periap. tühimikud` in Jakobi and `PA` in Vastseliina and Kodavere. Lesions may be recorded in assessable alveolar bone even when a tooth was lost.

| Evidence | Harmonised PA | Rule |
|---|---|---|
| Lesion explicitly recorded at a position with known preservation | `1` | Positive observation |
| No lesion recorded; preservation `1` and a matched PA worksheet position | `0` | A matched blank observation is negative; a missing worksheet match is flagged rather than automatically coded `0` |
| No lesion recorded; preservation `am`, `pm`, or `X` | `0` | Agreed negative-label convention; the individually verified additional `M4` positions are handled as documented exceptions |
| No lesion recorded; preservation unknown | Empty (unknown) | Do not infer a negative |
| Lesion recorded; preservation unknown | `1` if individually verified | Preserve the verified observation |

The PA-negative rule is a **dataset coding convention**, not proof that all potentially affected tissue was equally observable. The source-specific verified exception for an unknown-preservation positive PA entry is documented in `data_validation.md`.

## 6. Derived analytical and modelling variables

| Variable | Values and derivation | Interpretation |
|---|---|---|
| `max_severity` | Maximum of the recorded surface grades using `S < M < L` | A new tooth-level summary, not an original whole-tooth measurement. It is present for caries-positive teeth; it is empty for teeth with `caries=0` in the complete analytical table |
| `severity_category` | `S`, `M`, or `L` copied from `max_severity`; `no_caries` when `caries=0` | A categorical model input. `no_caries` means no recorded caries, not a missing severity observation on a carious tooth |
| `wear_category` | Molar values `0`–`8` or `C`; `non_molar_0` for the non-molar values assigned `0` under the agreed rule | A categorical model input that retains the distinction between molar grades and the different recording basis for non-molars |
| `cv_fold` | `1`–`5` in `pa_train.csv` | The person's assigned validation part, shared by all their training teeth. It is split metadata, not a predictor, and is absent from `pa_test.csv` |

An empty `max_severity` on a tooth without recorded caries means there is no recorded lesion to grade. It must not be confused with an unresolved missing grade on a caries-positive tooth; the latter requires review before the final severity file is created.

`C` is neither a numeric grade above `8` nor a synonym for `L`. `non_molar_0` is not a molar wear measurement. Consequently, `wear_category` carries information about the recording scheme and tooth group, while `C` also carries caries-related information. Prediction using this category cannot be interpreted as a pure effect of increasing numeric wear.

The current PA models use `severity_category`, `wear_category`, or both. `periapical_lesion` is the target. `cemetery`, `Nr`, and `tooth_position` identify and group observations; `cv_fold` defines validation membership. They are not additional model inputs in this comparison.

## 7. Processing rules and interpretation safeguards

1. **Preserve originals.** Never modify `data/raw/`. Transform only the explicitly corrected `data/interim/` workbooks and derived data.
2. **Use mapped positions.** Join using `cemetery`, text-valued `Nr`, and harmonised `tooth_position` – never worksheet row numbers. Keep `M4` separate from `M3` and exclude summary columns.
3. **Check codes and keys.** Flag unknown codes, missing or duplicate keys, unmatched observations, and contradictions. Do not apply silent repairs.
4. **Distinguish unknown from negative.** In particular, `X` is a not-fully-erupted tooth, not `am` or `pm`; missing caries and wear observations at `X` remain unknown under the current pipeline.
5. **Keep wear `C` distinct.** Require `caries = 1`, preserve `C` as a separate category, and do not convert it to wear grade `9` or lesion severity `L`.
6. **Apply PA rules consistently.** Respect recorded positives and the agreed negative-label convention; preserve individually verified exceptions.
7. **Validate surface detail.** Check that every recorded positive caries tooth has compatible severity and affected-surface entries and retain each observed surface separately.

**Analytical boundary:** The pipeline's machine-learning subset currently includes only preserved teeth (`1`) with complete harmonised caries, wear, and PA values. It does not represent a verified permanent-dentition-only sample. Inclusion criteria, dataset sizes, denominators, and other analysis limitations are documented in `dental_dataset_overview.md`.
