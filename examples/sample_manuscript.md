<!-- Fictional manuscript with deliberate errors, for trying the check scripts. Not real data. -->

# Novel Machine Learning-Guided Discovery of Fe-Based Catalysts for CO2 Hydrogenation to C5+ Hydrocarbons

Jane A. Doe, John B. Roe*

## ABSTRACT
Converting CO2 into liquid hydrocarbons needs catalysts that combine reverse water-gas shift (RWGS) and Fischer−Tropsch synthesis (FTS). We trained an extreme gradient boosting (XGBoost) model on 412 data points from 96 catalysts and tested 40 ML-proposed catalysts. The best catalyst, K(2)Fe(20)Mn(5)/ZrO2, gave a C5+ selectivity of 61.2% at a CO2 conversion of 38.5% (320 °C, 3 MPa, H2/CO2 = 3). SHAP analysis linked high C5+ selectivity to K loading.^1

## TOC GRAPHIC
[image]

## 1. INTRODUCTION
CO2 hydrogenation to fuels is studied widely.^1,2^ Fe catalysts are active for RWGS and FTS.^3^ Machine learning (ML) has been used for catalyst design.^5^ Here we use ML with SHAP to find better catalysts (Figure 2). [CITE-CHECK]

## 2. MATERIALS AND METHODS
### 2.1. Catalyst Preparation
Catalysts were made by impregnation and calcined at 500°C for 4 hr. Loadings are given in wt%.

### 2.2. Machine Learning
The XGBoost model was evaluated by 5-fold grouped cross-validation (CV) over 10 seeds; R2 = 0.81 ± 0.04 and RMSE = 6.1 ± 0.5% (Table 1). Hyperparameters are in Table S2. [MISSING: XGBoost version]

## 3. RESULTS AND DISCUSSION
Figure 1 shows the loop. The best catalyst reached a C5+ selectivity of 61.7% at a CO2 conversion of 38.5% (Table 1; Figures 1b,c and 3). The STY of C5+ was 4.2 mmol gcat−1 h−1. TOS stability is in Figure S5.

Figure 1. ML loop and best catalyst performance.

Table 1. Catalytic performance of selected catalysts.

| Catalyst | X_CO2 (%) | S_C5+ (%) | STY (mmol gcat−1 h−1) |
|---|---|---|---|
| K(2)Fe(20)Mn(5)/ZrO2 | 38.5 | 61.7 | 4.2 |
| Fe(20)/ZrO2 | 30.1 | 22.4 | 1.1 |

Figure 2. SHAP summary plot.

Figure 4. Characterization.

## 4. CONCLUSIONS
The ML-identified catalyst reached 61.2% C5+ selectivity and an STY of 4.6 mmol gcat−1 h−1.

## ASSOCIATED CONTENT
Supporting Information: Figures S1−S10.

## AUTHOR INFORMATION
Notes: The authors declare no competing financial interest.

## ABBREVIATIONS
ML, machine learning.

## ACKNOWLEDGMENTS
This work was supported by NRF grant 2024R1A2C1000000.

## REFERENCES
(1) Ye, R. P.; Ding, J.; Gong, W.; Argyle, M. D.; Zhong, Q.; Wang, Y.; Russell, C. K.; Xu, Z.; Russell, A. G.; Li, Q.; Fan, M.; Yao, Y. G. CO2 Hydrogenation to High-Value Products via Heterogeneous Catalysis. Nat. Commun. 2019, 10, 5698.
(2) Pedregosa, F.; Varoquaux, G. Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research 2011, 12, 2825-2830.
(3) Smith, J. Some paper. J. Catal. 2020.
(4) Ye, R. P.; Ding, J. CO2 Hydrogenation to High-Value Products via Heterogeneous Catalysis. Nat. Commun. 2019, 10, 5698. https://doi.org/10.1038/s41467-019-13638-9
(5) Du, P.; Ait El Fakir, A.; Mine, S. Machine Learning-Assisted Development of High-Performance Ethanol Synthesis Catalysts via CO2 Hydrogenation. J. Am. Chem. Soc. 2026, 148, 31154−31170. DOI: 10.1021/jacs.6c06886
