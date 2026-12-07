# PA modelling: results and limitations

**Project:** Dental Caries, Tooth Wear, and Periapical Lesions in Medieval Estonia: A Machine Learning Study  
**Group and author:** B2 – Dental Pathologies; Mari-Anne Suurpere  
**Updated:** 5 December 2026

## 1. Aim

The aim was to predict the presence of periapical lesions (PA) from caries severity and wear category. Models were compared using caries severity alone, wear category alone, and both features together.

The baseline is a decision tree with a maximum depth of 3. The main model is L2 logistic regression with `C=1` and `max_iter=2000`, without class weighting.

## 2. Data and preparation

Each row represents one tooth. The analytical dataset contains 7,438 teeth from 358 individuals, including 315 teeth with PA (4.24%). The target variable is `periapical_lesion`: 1 means recorded PA, and 0 means no recorded PA.

| Subset | Individuals | Teeth | Teeth with PA |
|---|---:|---:|---:|
| Training | 286 | 5,958 | 249 |
| Test | 72 | 1,480 | 66 |

All teeth from the same individual were kept together when splitting the data into training and test subsets. Five cross-validation folds were created within the training data, again keeping each individual's teeth together. The modelling scripts use the saved `cv_fold` assignments.

Two categorical features were used:

- `severity_category`: no recorded caries (`no_caries`), or severity `S`, `M`, or `L`.
- `wear_category`: molar wear codes `0`–`8` and `C`, plus `non_molar_0` for non-molars.

Categories were converted to 0/1 columns. Cemetery, individual number, and tooth position were used to identify teeth and check the data split, but were not separate model inputs.

The project author confirms that all corrections and additions to the interim workbooks were based on re-examination of the skeletal remains or checks against the osteological inventory sheets. The Python workflow starts from these corrected workbooks; it does not repeat the preceding manual checks.

## 3. Models and cross-validation

Experiments covered decision trees, logistic regression, random forests, KNN, histogram-based gradient boosting, and linear, RBF, and polynomial SVMs. Logistic regression experiments also compared regularisation settings and class weighting. In total, 76 settings were evaluated using three feature sets, giving 228 summary rows. The parameter grid was limited; for example, logistic regression did not test `C=0.001` or `C=0.01`, so the results do not establish `C=1` as the best possible setting.

Recall shows how many actual PA cases were found. Precision shows how many predicted PA cases were correct. AP uses the predicted PA scores to summarise how well PA cases can be found with few false alarms; higher values are better. Accuracy is supplementary because most teeth have no recorded PA.

The table shows selected settings using both features. Values are the means ± standard deviations across five folds. Standard deviations describe variation between folds; they are not confidence intervals. For recall and precision, they are expressed in percentage points.

| Model and setting | Recall, % | Precision, % | AP |
|---|---:|---:|---:|
| Decision tree, depth 3 (baseline) | 40.7 ± 6.1 | 66.7 ± 10.3 | 0.3836 ± 0.0937 |
| Logistic regression, C=1 (main model) | 42.4 ± 5.3 | 67.6 ± 9.9 | 0.4498 ± 0.0769 |
| Random forest, 200 trees, depth 4 | 26.8 ± 4.9 | 68.2 ± 12.5 | 0.4520 ± 0.0679 |
| KNN, 100 neighbours* | 42.0 ± 4.7 | 67.3 ± 9.5 | 0.4485 ± 0.0762 |
| HistGradientBoosting, learning_rate=0.01 | 42.0 ± 4.7 | 67.9 ± 9.8 | 0.4410 ± 0.0729 |
| Linear SVM, C=1 | 42.0 ± 4.7 | 67.9 ± 9.8 | 0.3645 ± 0.1082 |
| RBF-SVM, C=10, gamma=auto | 42.0 ± 4.7 | 67.9 ± 9.8 | 0.3622 ± 0.0824 |
| Polynomial SVM, C=10, degree=2 | 42.0 ± 4.7 | 67.9 ± 9.8 | 0.3384 ± 0.0603 |
| Class-weighted L2 logistic regression, C=0.1 | 68.7 ± 6.4 | 27.2 ± 3.6 | 0.4554 ± 0.0696 |

The selected HistGradientBoosting and three SVM settings gave the same PA/no-PA predictions as severity-only logistic regression for all 5,958 cross-validation observations. Their different AP values reflect differences in score ordering, including ties. These comparisons use the same data and are not independent confirmations; other settings can produce different class predictions.

*KNN values are the saved results; see the reproducibility limitation in section 6.*

The main model had slightly higher recall, precision, and AP than the baseline in cross-validation. Other models showed different trade-offs. The class-weighted variant had recall of 68.7% and precision of 27.2%, meaning that most positive predictions were false alarms. The later comparisons did not provide a clear practical reason to replace the main model.

## 4. Feature comparison and test results

For the main logistic regression model, the cross-validation results were:

| Features | Recall, % | Precision, % | AP |
|---|---:|---:|---:|
| Caries severity only | 42.0 ± 4.7 | 67.9 ± 9.8 | 0.3948 ± 0.0773 |
| Wear category only | 23.1 ± 3.3 | 72.5 ± 8.3 | 0.2690 ± 0.0450 |
| Both combined | 42.4 ± 5.3 | 67.6 ± 9.9 | 0.4498 ± 0.0769 |

In cross-validation, caries severity had higher recall and AP than wear category. Combining the features improved AP, while recall changed very little.

At a decision threshold of 0.5, severity-only logistic regression predicted PA for all 155 teeth with caries severity `L` and for no other teeth in the 5,958 cross-validation observations. The main model, using both features, gave a different PA/no-PA prediction for only two teeth.

The following comparison uses both features and the same test set of 1,480 teeth, including 66 PA cases.

| Model | Recall | Precision | AP | Accuracy | TP | FP | FN | TN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Decision tree, depth 3 (baseline) | 31.8% | 70.0% | 0.3645 | 96.35% | 21 | 9 | 45 | 1405 |
| Logistic regression, C=1 (main model) | 33.3% | 71.0% | 0.3919 | 96.42% | 22 | 9 | 44 | 1405 |

TP means a correctly identified PA case; FP is a false alarm; FN is a missed PA case; TN is a tooth correctly predicted to have no PA.

The feature comparison was less clear on the test data. Wear-only logistic regression had higher AP (0.3293) and precision (81.0%) than severity-only regression (0.3129 and 71.0%), but lower recall (25.8% versus 33.3%). Combining both features increased AP to 0.3919, but found the same 22 PA cases as severity alone. Caries severity is therefore not described as better in every evaluation.

## 5. Practical meaning

The main model found 22 of the 66 PA cases and produced 9 false alarms. Of its 31 positive predictions, 22 were correct. However, it missed 44 PA cases, so it identified only one-third of the cases present.

Compared with the baseline, it found one additional PA case with the same number of false alarms. This is a small observed improvement and does not establish general superiority. High accuracy also needs care: always predicting no PA would already give 95.54% accuracy on this test set.

The model can identify some PA cases, but its low recall limits its usefulness for finding all affected teeth.

## 6. Limitations and reproducibility

- **Scope and recording.** Conclusions apply to the included teeth. Missing and lost teeth are not represented in the same way. Preservation and recording practices may affect the observed associations.
- **Few PA cases.** There are 315 PA cases overall and 66 in the test set. Finding one additional test case changes recall by about 1.5 percentage points. Teeth from the same individual are related, and some descriptive groups are very small. Statistical uncertainty was not assessed using confidence intervals or tests.
- **Meaning of the features.** Code `C` means that molar wear could not be assessed because of caries-related crown damage; it is not a wear grade. Non-molars were not graded on the molar scale, and `non_molar_0` identifies their tooth group. Wear category therefore includes caries and tooth-group information. The results describe associations and predictions, not causes.
- **Timing of experiments.** Test results had been seen during development. All 228 preserved summary rows are labelled `additional_cv_after_test`, and the selection of `C=1` and tree depth 3 before testing cannot be verified from the preserved files. Later experiments used cross-validation on the training data only and did not provide a new independent test evaluation.
- **KNN reproducibility.** In a reproduction check using different package versions, 10 summary rows differed, all involving KNN. Equally distant neighbours are a possible explanation, but the cause was not established. KNN remains supplementary and is not used to support model choice or the main conclusions.

The workflow can be repeated from the corrected interim workbooks. The project-root `requirements.txt` records reference package versions, although these do not guarantee exact agreement for KNN.

Full settings and CV results are retained in `results/modelling/pa_experiment_summary.csv`; all six test comparisons are in `results/modelling/pa_final_evaluation_results.csv`. Scripts 16–29 cover preparation, modelling, evaluation, summaries, and figures. Descriptive PA proportions are documented in `docs/eda_summary.md`, and manual data checks are described in `docs/data_validation.md`.
