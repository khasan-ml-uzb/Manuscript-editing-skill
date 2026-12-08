# Section guide (JACS Article, ML + catalysis)

## Model paper outline
Du et al., *J. Am. Chem. Soc.* 2026, 148, 31154 (ML-assisted ethanol synthesis catalysts via CO2 hydrogenation).

- **Abstract** (~230 words): field need → gap (ML rarely finds truly new catalysts) → approach (ML beyond the training element pool) → scale (58 initial catalysts/274 points → 24 closed-loop iterations → 555 catalysts/2477 points) → outcome (>50 better catalysts) → best catalyst with full composition and wt % defined → key numbers with full conditions (STY 8.2 mmol g_cat^−1 h^−1, 57.6% conversion, 23.2% selectivity at 360 °C, 4 MPa, 12 L g_cat^−1 h^−1, H2/CO2 = 3) → characterization methods (abbreviations defined) → insight (role of each element).
- **1. INTRODUCTION** (5 paragraphs): (1) why the reaction matters and why it is hard (side reactions, mechanistic complexity), with citations; (2) earlier approaches and their limits; (3) ML in catalysis and its open gap (finding genuinely new elements); (4) the authors' prior method and what it achieved; (5) "Building on this foundation, we..." → what was done, headline numbers, what the mechanistic work showed.
- **2. MATERIALS AND METHODS**: 2.1 Preparation of the Catalysts (naming convention, element pools, sequential impregnation steps, chemicals table in SI); 2.2 Catalysts Characterization (each technique: instrument, conditions, pretreatment, scans/resolution, beamline and proposal number); 2.3 Catalytic CO2 Hydrogenation (reactor, catalyst mass, pretreatment, feed composition with internal standard, pressure, WHSV, aging test, GC detectors, temperature range, numbered equations for conversion and selectivity); 2.4 Catalyst Representations for ML (feature schemes, descriptors table, DFT settings for computed descriptors, search grid); 2.5 Procedure of ML-Assisted Discovery (model and library version, acquisition function, initial data, loop steps, CV scheme, hyperparameter search, human-in-the-loop selection and its possible bias).
- **3. RESULTS AND DISCUSSION**: 3.1 ML-driven discovery (search space, loop results, best catalyst vs prior benchmark, CV accuracy over iterations, control catalysts dropping each element, long-term stability); 3.2 Visualization of the data set and ML-based post hoc analysis (histograms by element/support/temperature, feature importance, SHAP summary and waterfall plots); 3.3 Catalyst characterization (XRD, STEM-EDS, H2-TPR, XAS/XPS of fresh and spent); 3.4 Mechanistic studies (in situ/operando DRIFTS, AP-XPS, XAS; role of each element; controls at closer-to-reaction pressure).
- **4. CONCLUSIONS** (1−2 paragraphs): what the approach did, the best catalyst and number, insight on element roles, wider value. No new data.
- Back matter: Associated Content (SI PDF + data/code repository), Author Information, Acknowledgments (grants, beamtime), References (~100).

## Patterns worth copying
- Define the catalyst naming convention once in Methods, then use the simplified name consistently (e.g., `Pd(0.8)Au(0.3)/K(2.5)Sr(1)Fe(20).../CeO2(25%)-ZrO2_550`, numbers = wt %, suffix = calcination temperature in °C).
- Give the closed-loop scale in the same form everywhere: initial set (catalysts/data points) → iterations → total catalysts/data points.
- Compare the best catalyst with a named benchmark from the initial set or literature, under the same conditions.
- Validate ML picks experimentally with control catalysts that each drop one component.
- Admit design choices and their costs (standardized conditions, human selection bias, small data set) in the text where they occur.
- Tie interpretability (SHAP) to chemistry, then test it with characterization; do not stop at the plot.

## Per-section checklist
**Title**: states the result and system, ≤ ~15 words, no uncommon abbreviations, no "Novel/First".

**Abstract**: problem, gap, approach, scale, main quantitative result with conditions and uncertainty where available, main insight. Define abbreviations. No citations. ≤ 250 words.

**Introduction**: ends with a clear statement of what this work does and finds. Each claim about prior work cited. Gap must be specific (what exactly could not be done before), not "remains a challenge" alone. Keep to the literature the reader needs.

**Methods**: enough for another lab to repeat. Every instrument, setting, pretreatment, condition and software version. Equations numbered. ML details per `ml-reporting.md`; catalysis details per `catalysis-reporting.md`. Long procedures go to SI with a pointer.

**Results and Discussion**: one claim per subsection, led by a topic sentence that states the finding. Each paragraph points to its figure/table. Give numbers with units and conditions. Separate what was observed from what it means. Address alternative explanations. Compare with literature values under stated conditions.

**Conclusions**: restate the contribution and the main numbers briefly; one sentence on limits or next steps; no hype, no new claims.

**Figure captions**: title phrase first ("Figure 3. SHAP analysis of ..."), then panel descriptions (a), (b), then conditions (T, P, WHSV, feed, pretreatment, time on stream), then what error bars/shading mean and n.

**SI**: Synthesis details, chemicals and supports tables, all characterization data, full ML settings, CV results per iteration, hyperparameter grids, descriptor definitions, extended data tables, DFT details/coordinates, reproducibility runs. Page-numbered; Figures S1.., Tables S1...

## Communication variant
No headings; ≤2200 words; first sentences give the main finding; ~5 graphics; methods mostly in SI.
