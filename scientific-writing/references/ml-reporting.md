# Reporting machine learning results

Goal: a reviewer can judge whether the model is valid and another group can rerun it.

## Data
- Source of every data point (own experiments, literature with refs, database with version and access date).
- Size: catalysts, data points, and how they relate (e.g., 555 catalysts × several temperatures = 2477 points).
- Target variable with units and how it was measured (link to the equation in Methods). Say if it was transformed (log, scaled).
- Input features: list or table of descriptors with units and source (tabulated, DFT, measured). Composition encoding (one-hot/fraction vector, composition-weighted descriptors). Process variables (calcination T, reaction T, P, WHSV).
- Cleaning: duplicates, outliers removed and why, missing values handling, how repeated measurements were combined.
- Distribution of the data (histograms by element, support, temperature, target). State imbalance and coverage gaps.

## Splits and leakage
- Say exactly how train/validation/test were formed. With several temperatures per catalyst, split **by catalyst (group k-fold)**, not by data point; otherwise the same catalyst appears in train and test and scores are inflated. If random splitting was used, say so and report a grouped split as well.
- For extrapolation claims, add a test that leaves out whole elements, supports or composition regions (leave-one-element-out or leave-cluster-out) and report it separately.
- Feature scaling and selection must be fitted inside each training fold.
- Hyperparameter tuning: nested CV, or a held-out set not used in tuning. Give the search space and the chosen values.

## Metrics and uncertainty
- Regression: R², RMSE and MAE (with units); parity plot of predicted vs measured with the y = x line. Classification: confusion matrix, precision/recall/F1, ROC-AUC.
- Report **mean ± standard deviation over folds and over random seeds** (state n folds × n seeds, e.g., 10-fold CV × 5 seeds). Never report the best seed alone.
- Compare models with the same splits. Show a simple baseline (mean predictor, linear/ridge regression, and a standard tree model such as RF/GBR) and, where relevant, a composition-only (naive) representation vs a descriptor representation.
- Say what error bars show (SD, SEM, 95% CI) and over what.
- Do not round away differences then claim one model is better; say whether a difference exceeds the spread.

## Active learning / closed-loop discovery
- Initial data set and how it was built.
- Surrogate model, acquisition function (EI, UCB, etc.) and its parameters, candidate space (grid ranges and step sizes) and its size.
- Per iteration: number of candidates proposed, how many tested, how they were chosen (top-k, clustering for diversity, human selection). Human-in-the-loop choices are a source of bias: state the criteria.
- Model accuracy at each iteration (prior to that iteration's experiments), best value found per iteration, and how many new catalysts beat the benchmark.
- Explain any change of model, representation or settings during the campaign and why.
- Report how many proposed catalysts did not perform as predicted.

## Interpretability
- Feature importance (impurity- or permutation-based) and SHAP: state the model and data they were computed on, and that they explain the model, not the chemistry. Correlated descriptors split importance; say how correlation was handled (correlation matrix in SI).
- Follow interpretation with experiments (control catalysts, characterization) before claiming a chemical role.

## Applicability domain
- State the region where predictions are trusted (element pool, loading ranges, temperatures). Flag predictions outside it.

## Reproducibility and availability
- Software and versions (Python, scikit-learn, XGBoost, SHAP, pymatgen, matminer, VASP...), random seeds, hardware if run time matters.
- Code and data: repository with DOI; data in a machine-readable table (CSV/XLSX) with column definitions. Put a Data and Code Availability sentence in Associated Content or a dedicated statement.
- Cite every library used (scikit-learn: Pedregosa et al. *J. Mach. Learn. Res.* 2011, 12, 2825−2830, after you verify).

## Wording
- "The model predicted ...", "SHAP attributes higher predicted STY to ...". Avoid "the model discovered/understood".
- Do not call R² = 0.85 "excellent" without context; compare with similar experimental catalysis studies, cited.
- Small data: say so plainly and explain why the approach still helps (guiding experiments, not replacing them).
