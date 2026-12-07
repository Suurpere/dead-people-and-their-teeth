# B2 – Dental Pathologies

**Dental Caries, Tooth Wear, and Periapical Lesions in Medieval Estonia: A Machine Learning Study**

An investigation of dental caries, tooth wear, and periapical lesions in medieval Estonian cemetery assemblages.

**Author:** Mari-Anne Suurpere  
**Updated:** 5 December 2026  
**Repository:** [dead-people-and-their-teeth](https://github.com/Suurpere/dead-people-and-their-teeth)

## Project aims

The project investigates associations between dental caries, tooth wear, and periapical lesions (PA) in the Jakobi, Vastseliina, and Kodavere cemetery assemblages. The aims are to combine observations recorded across different Excel worksheets into a single analytical dataset, describe the occurrence of dental pathologies, and assess how well PA presence can be predicted from caries severity and wear category.

| Goal | Description |
|---|---|
| Goal 1 | Produce a checked dataset suitable for machine learning |
| Goal 2 | Describe associations between caries, wear, and PA |
| Goal 3 | Compare models predicting PA presence |

The modelling compares three feature sets: caries severity only, wear category only, and both features combined.

## Data

The analytical dataset contains **7,438 preserved teeth from 358 individuals**. PA is recorded in **315 teeth, representing 4.24% of the dataset**. Each row represents one tooth, identified by cemetery, individual identifier, and tooth position.

| Subset | Teeth | Individuals | Teeth with PA |
|---|---:|---:|---:|
| Training | 5,958 | 286 | 249 |
| Test | 1,480 | 72 | 66 |

All teeth from the same individual are assigned to the same subset. Five-fold cross-validation is used within the training data, keeping all teeth from the same individual in the same fold.

## Files and folders

| File or folder | Contents |
|---|---|
| `data/raw/` | Source workbook copies retained unchanged; the corrected interim workbooks additionally contain the Jakobi and Vastseliina wear sheets and 36 Kodavere wear entries missing from these raw copies |
| `data/interim/` | Checked and corrected Excel workbooks |
| `data/processed/teeth_inventory.csv` | Combined tooth-preservation and pathology inventory, including lost teeth and other tooth-position records |
| `data/processed/teeth_ml_with_caries_severity.csv` | Analytical dataset of preserved teeth, including the maximum recorded caries severity for each tooth |
| `data/processed/pa_train.csv` and `pa_test.csv` | Training and test datasets for modelling |
| `docs/` | Documentation of the data, processing rules, checks, and results |
| `requirements.txt` | Principal package versions specified for reproducing the analysis |
| `scripts/` | Numbered Python scripts for data inspection, processing, analysis, and modelling |
| `results/eda/` | Exploratory analysis tables and figures |
| `results/modelling/` | Cross-validation and test-evaluation results |
| `results/figures/` | Summary figures for the project |

The following documents describe the data and results:

- `docs/codebook.md` – variable definitions and code meanings;
- `docs/data_structure.md` – source-file structure and record matching;
- `docs/data_validation.md` – data checks and corrections;
- `docs/dental_dataset_overview.md` – descriptions of the prepared datasets;
- `docs/eda_summary.md` – summary of the exploratory analysis;
- `docs/pa_modelling_overview.md` – model comparisons, results, and limitations.

## Reproducing the analysis

Use Python 3.13 and the `requirements.txt` file to reproduce the analysis. This file specifies the principal package versions. Pandas 2.2.3 and scikit-learn 1.8.0 are the reference versions recorded in the project; a complete lockfile for the historical environment has not been preserved.

Install the packages using:

```bash
python -m pip install -r requirements.txt
```

Run the commands below from the project root. The scripts locate the data relative to their own file locations. Reproducing the data processing requires the corrected interim workbooks in `data/interim/`, using the filenames listed in `docs/data_structure.md`. Script 01 inspects the source files in `data/raw/`.

Run the scripts in the following order:

| Scripts | Purpose |
|---|---|
| 01–10 | Inspect the source data, combine records, and select teeth eligible for analysis |
| 11–13 | Perform the initial exploratory analysis |
| 14–15 | Extract caries severity and add it to the analytical dataset |
| 16 | Create modelling features and assign individuals to training, test, and cross-validation subsets |
| 17–24 | Compare models and parameter settings using cross-validation on the training data |
| 25 | Evaluate the decision tree and logistic regression on the test data |
| 26 | Calculate PA proportions by caries severity and wear category |
| 27 | Run additional logistic regression experiments on the training data |
| 28 | Compile the model-experiment summary table |
| 29 | Produce the summary figures |

Example command for running one script:

```bash
python scripts/16_prepare_pa_modelling.py
```

**Data preparation and reproducibility:** The project author confirms that all corrections and additions to the interim workbooks were based on re-examination of the skeletal remains or checks against the osteological inventory sheets. The corrected interim workbooks serve as the input data for subsequent processing. The Python scripts reproduce the subsequent data-processing steps, but do not automatically repeat the preceding manual checks. See `docs/data_validation.md`.

Record the installed package versions for each reproduction run using `python -m pip freeze > environment.txt`.

## Main results

The documented test evaluation used a **decision tree with a maximum depth of 3** as the baseline and **logistic regression with `C=1` and `max_iter=2000`** as the main model. Both models used caries severity and wear category together.

| Model | Recall | Precision | AP | Accuracy | TP | FP | FN | TN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Decision tree, depth 3 | 31.8% | 70.0% | 0.3645 | 96.35% | 21 | 9 | 45 | 1405 |
| Logistic regression, C = 1 | 33.3% | 71.0% | 0.3919 | 96.42% | 22 | 9 | 44 | 1405 |

Logistic regression identified **22 of the 66 PA cases** in the test data, missed 44 cases, and produced 9 false-positive predictions. It identified one more PA case than the decision tree.

**In cross-validation**, the model using caries severity alone had higher AP (0.3948 versus 0.2690) and recall (42.0% versus 23.1%) than the model using wear category alone.

At a decision threshold of 0.5, severity-only logistic regression predicted PA for all 155 teeth with caries severity `L` and for no other teeth in the 5,958 cross-validation observations. The main model, using both features, gave a different PA/no-PA prediction for only two teeth.

**On the test data**, however, wear category had higher AP (0.3293 versus 0.3129) and precision (81.0% versus 71.0%), but lower recall (25.8% versus 33.3%). Neither feature was therefore better on every metric.

Using both features together improved test AP compared with using caries severity alone, but did not increase the number of PA cases identified.

## Limitations

The number of teeth with PA was relatively small, particularly in the test data. Individual predictions can therefore noticeably affect the evaluation metrics, and small differences between models do not support firm conclusions.

Wear code `C` means that wear cannot be assessed because of caries-related crown damage. The wear category therefore also contains caries-related information.

The test data had already been examined during development. All 228 retained cross-validation summary rows are labelled `additional_cv_after_test`. The selection of C=1 and decision-tree depth 3 before testing cannot be verified from the preserved files. Later experiments used the training data, and no new independent test evaluation was performed.

The KNN results did not reproduce exactly in another software environment. They are retained as supplementary experiments, but are not used to support the main-model choice or the project's main conclusions.

The results describe associations among the teeth included in the analysis and do not establish causation.
