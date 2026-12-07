# Exploratory Data Analysis – Summary

**Project:** Dental Caries, Tooth Wear, and Periapical Lesions in Medieval Estonia: A Machine Learning Study  
**Updated:** 5 December 2026

This document interprets the descriptive relationships produced by scripts `11`–`13` and the category tables from script `26`. Dataset composition, preservation counts, and baseline pathology frequencies are maintained in [dental_dataset_overview.md](dental_dataset_overview.md). PA classifier results belong in [pa_modelling_overview.md](pa_modelling_overview.md).

## 1. Analytical basis and verification

The descriptive tables use the current interim-based inventory and preserved-tooth subset. Scripts `11`–`13` produce five CSV files and three PNG figures. Script `12` stores cemetery-specific and pooled results in the same three `02_*` CSV files. Pooled rows have `cemetery=Kokku`; they are aggregate rows, not an additional cemetery. Script `13` produces the cemetery-comparison figure. Script `26` adds three category-summary CSV files. Source-version and computational-check limitations are described in `data_validation.md`.

The relationship tables concern **preserved teeth with known harmonised outcomes**. The graded-wear comparisons in Section 3 use **preserved molars only**. The script `26` category summaries in Section 4 cover all 7,438 analytical teeth and therefore also include `non_molar_0`. Unknown pathology values are not counted as negatives. These PA denominators differ from the inventory-wide population with known PA, which includes other preservation categories.

## 2. Caries and periapical lesions

PA was recorded more frequently among caries-positive than caries-negative preserved teeth in each cemetery.

| Cemetery | PA among caries-negative teeth, n/N (%) | PA among caries-positive teeth, n/N (%) |
|---|---:|---:|
| Jakobi – Tartu St Jacob's | 92 / 4,620 (1.99%) | 149 / 562 (26.51%) |
| Vastseliina | 33 / 1,670 (1.98%) | 38 / 128 (29.69%) |
| Kodavere | 0 / 435 (0.00%) | 3 / 23 (13.04%) |
| **Pooled** | **125 / 6,725 (1.86%)** | **190 / 713 (26.65%)** |

The pooled contrast is also visible within cemeteries, particularly Jakobi and Vastseliina. Kodavere has only three PA-positive preserved teeth, so its percentages provide limited evidence for comparisons between cemeteries. Its zero count in the caries-negative group does not establish that PA is absent from that group in the wider population.

Viewed from the PA-positive group, **190 of 315 preserved teeth with PA (60.32%) also had recorded caries**. This percentage uses PA-positive preserved teeth as its denominator. The remaining 125 had no recorded caries, showing that PA and recorded caries do not always co-occur. These results describe co-occurrence and do not establish a causal pathway.

Sources: [02_caries_vs_pa.csv](../results/eda/02_caries_vs_pa.csv), which contains cemetery and pooled rows, and the [cemetery comparison figure](../results/eda/03_pa_by_caries_cemetery.png).

## 3. Molar wear, caries, and periapical lesions

The table combines the pooled wear–PA and wear–caries outputs. Each percentage uses the number of preserved molars in that wear category as its denominator.

| Wear category | Molars (N) | PA positive, n (%) | Caries positive, n (%) |
|---|---:|---:|---:|
| 0 | 205 | 1 (0.49%) | 5 (2.44%) |
| 1 | 114 | 1 (0.88%) | 10 (8.77%) |
| 2 | 455 | 13 (2.86%) | 62 (13.63%) |
| 3 | 241 | 8 (3.32%) | 38 (15.77%) |
| 4 | 293 | 14 (4.78%) | 73 (24.91%) |
| 5 | 238 | 16 (6.72%) | 45 (18.91%) |
| 6 | 156 | 14 (8.97%) | 41 (26.28%) |
| 7 | 114 | 8 (7.02%) | 34 (29.82%) |
| 8 | 67 | 23 (34.33%) | 12 (17.91%) |
| C – wear unassessable due to caries-related crown destruction | 101 | 75 (74.26%) | 101 (100.00%) |

**Wear and PA:** Higher numeric wear grades generally corresponded to higher PA proportions, but the pattern was not strictly monotonic: grade 7 had a lower proportion than grade 6. Grade 8 had the highest PA proportion among numeric grades. Within that grade, PA occurred in 18/57 molars in Jakobi (31.58%), 5/9 in Vastseliina (55.56%), and 0/1 in Kodavere. The small cemetery-specific groups limit interpretation, especially for Vastseliina and Kodavere.

**Wear and caries:** Caries proportions also varied across numeric wear grades without a strictly increasing pattern. The pooled proportion fell from grade 4 to 5 and from grade 7 to 8. These distributions do not establish a simple linear relationship between wear and caries.

**Category C:** Its high PA proportion describes molars with caries-related crown destruction. `C` is a separate, non-numeric category and must not be interpreted as a grade above 8. Caries is required by the coding rule for `C`, so its 100% caries proportion is not independent evidence of a wear–caries association. Non-molar wear values of `0` are excluded from these graded-wear comparisons.

Sources: [02_molar_wear_vs_pa.csv](../results/eda/02_molar_wear_vs_pa.csv) and [02_molar_wear_vs_caries.csv](../results/eda/02_molar_wear_vs_caries.csv), each containing cemetery and pooled rows. The [pooled wear–PA figure](../results/eda/02_pa_by_molar_wear.png) shows the same PA percentages.

## 4. Caries severity and analytical wear categories

Script `26` summarises the same 7,438 analytical teeth and 315 PA cases by maximum caries severity, by `wear_category`, and by their observed combinations. These are descriptive counts for the full analytical dataset, including teeth allocated to testing; they are not model predictions or a new evaluation set.

| Maximum caries severity | Teeth (N) | PA positive (n) | PA proportion |
|---|---:|---:|---:|
| no_caries | 6,725 | 125 | 1.86% |
| S | 405 | 27 | 6.67% |
| M | 122 | 36 | 29.51% |
| L | 186 | 127 | 68.28% |

PA proportions are higher in the more severe caries categories. Viewed from the PA-positive group, 125/315 cases (39.68%) have no recorded caries. Within the no-caries group, grade-8 wear has 17 PA cases among 55 teeth (30.91%). This association is relevant to investigating the information provided by wear beyond recorded caries.

In the full wear-category table, `non_molar_0` contains 5,454 teeth and 142 PA cases (2.60%). It identifies non-molars handled under the agreed recording rule, not teeth measured at grade 0 on the molar wear scale. The numeric molar categories and C match the counts in Section 3.

The joint table contains 39 observed combinations. Of the 101 C-category teeth, 99 have maximum severity L and two have M; 75 have PA (74.26%). The C association therefore includes caries-related information and must not be interpreted as an independent effect of increasing wear. Some joint categories contain only one or two teeth, so their percentages do not support broad generalisation.

Sources: [pa_by_severity.csv](../results/eda/pa_by_severity.csv), [pa_by_wear.csv](../results/eda/pa_by_wear.csv), and [pa_by_severity_and_wear.csv](../results/eda/pa_by_severity_and_wear.csv).

## 5. Interpretation and limitations

- Multiple teeth belong to the same individual. Tooth-level percentages are not individual-level prevalence estimates, and observations cannot be assumed independent.
- Pooled results reflect unequal cemetery contributions. The EDA does not adjust for age, tooth position, or differences in sample composition; cemetery contrasts and wear patterns remain descriptive.
- The relationship analyses concern preserved teeth selected under the current coding rules. They do not measure lifetime disease experience or establish a permanent-dentition-only sample.
- PA-negative labels follow the convention documented in the codebook; they do not demonstrate equal observability of alveolar bone across all positions.
- No statistical significance tests, confidence intervals, or adjusted models were produced by descriptive scripts `11`–`13` or `26`. The observed patterns support further investigation, not causal or population-level conclusions.

**Data provenance:** The data-processing workflow can be repeated using the corrected interim workbooks. The project author confirms that all corrections and additions to these workbooks were based on re-examination of the skeletal remains or checks against the osteological inventory sheets; see Section 4 of `data_validation.md`.
