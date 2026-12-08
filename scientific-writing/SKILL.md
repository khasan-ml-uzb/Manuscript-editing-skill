---
name: scientific-writing
description: Plan, draft, revise and pre-submission check a JACS (ACS) research manuscript that combines machine learning with heterogeneous catalysis, such as ML-guided CO2 hydrogenation catalyst discovery. Use for any manuscript section, abstract, TOC graphic text, Supporting Information, cover letter, reviewer-style self-review or submission checklist.
---

# Scientific Writing (JACS, ML + catalysis)

This skill turns verified results into a JACS-ready manuscript. It covers paper structure, what each section must contain, how to report ML and catalysis results, JACS/ACS rules, and a reviewer-style check before submission.

Model paper for structure and tone: Du et al., "Machine Learning-Assisted Development of High-Performance Ethanol Synthesis Catalysts via CO2 Hydrogenation", *J. Am. Chem. Soc.* **2026**, *148*, 31154−31170 (DOI 10.1021/jacs.6c06886). Its outline is summarized in `references/section-guide.md`.

## Precedence

1. The user's explicit instruction in the conversation.
2. The current JACS author guide and ACS rules (`references/jacs-requirements.md`). If something may have changed, say so and ask the user to check the live guide; do not guess.
3. If a separate prose-style skill is also loaded (for example one named **clean-writing**), it wins on prose style and on reference format. This skill then only supplies structure, content, reporting standards and checks. Skip `references/clear-writing.md` in that case.
4. This skill.

## Hard rules

- **Never invent** data, numbers, units, sample sizes, error bars, metrics, catalyst compositions, reaction conditions, instrument models, software versions, hyperparameters, references, DOIs, funding, author details, or repository links. Write `[MISSING: what is needed]` or `[CHECK: why]` and list these at the end of the reply.
- **Every number in prose must match** its table, figure and SI source. When a value appears in the abstract, main text and SI, check all three.
- **Citations:** only cite a work the user supplied or one you verified (title, authors, journal, year, volume, pages, DOI). Mark anything unverified `[CITE-CHECK]`. Never fill a reference from memory.
- **Keep unpublished text local.** Do not send manuscript text, data or figures to any external service (cross-model audits, AI detectors, OpenRouter, Parallel, Exa, OpenAI, translation APIs). Looking up citation metadata (Crossref/DOI) by title or DOI only is fine.
- **Claims stay inside the evidence.** Correlation from SHAP or feature importance is not mechanism; mechanism needs in situ/operando or control experiments. Say "suggests" or "is consistent with" when evidence is indirect.
- Report negative results, failed iterations, outliers removed and limitations of the ML model (data size, selection bias, extrapolation range).
- AI tools cannot be authors. Remind the user that ACS requires AI-assisted writing to be disclosed in the Acknowledgments (and in Methods if substantial).

## Workflow

### 1. Intake (ask once, in one list; mark gaps instead of blocking)
- Manuscript type: Article (default) or Communication (≤2200 words). See `references/jacs-requirements.md`.
- The single main claim, in one sentence, and why a broad chemistry reader should care.
- Data: dataset size (catalysts, data points), target variable and units, reaction conditions, ML model(s), validation scheme, key metrics, best catalyst and its performance, characterization done.
- Figures and tables that exist (numbered list with one-line content).
- Existing draft text, outline, SI, and reference list (or .bib/.ris).
- Code and data location for the availability statement.

### 2. Storyline before prose
Write a short outline: title options, the one-sentence claim, 3−5 key findings each tied to a figure/table, and the logical order of Results subsections. Use the pattern in `references/section-guide.md` (discovery → data/ML analysis → characterization → mechanism → stability/benchmarking). Get the user's agreement or proceed on the most likely reading and say so.

### 3. Draft section by section
Use `references/section-guide.md` for content, `references/acs-template-layout.md` for order and Word styles, `references/ml-reporting.md` and `references/catalysis-reporting.md` for what must be reported. Write Methods and Results first, then Discussion, Introduction, Conclusions, Abstract, Title last. Figure captions must stand alone.

### 4. References
Format in ACS style with CASSI journal abbreviations (`references/acs-references.md`), numbered as superscripts in order of first citation, unless clean-writing is loaded and sets the format.

### 5. Self-review and pre-submission check
When the manuscript exists as a .docx, .md or .txt file and Python 3.9+ is available, run the check scripts first and use their output as evidence (see "Check scripts" below). Then run `references/self-review.md`: a simulated three-reviewer critique (editor for JACS fit, ML reviewer, catalysis reviewer), then the JACS pre-submission checklist. Report issues as CRITICAL / MAJOR / MINOR with location and a concrete fix. Do not rewrite sound text that has no problem. Script flags are prompts to look, not verdicts: read the passage before reporting a flag.

## Check scripts
Standard-library Python, offline unless stated. Run from any folder; pass the manuscript path. Save `.doc` as `.docx` first.

| Script | What it checks |
|---|---|
| `python scripts/audit_manuscript.py paper.docx [--type communication]` | Title rules, abstract length, Communication word count or Article page estimate, leftover `[MISSING]`/`[CHECK]`/`[CITE-CHECK]`/TODO flags, figures/tables/schemes cited vs captioned and in order, undefined abbreviations, back-matter items (SI description, competing interests, funding, AI disclosure, data availability), unit spacing |
| `python scripts/check_references.py paper.docx [--refs refs.txt]` | Citation order of first appearance, uncited or missing references, list numbering, ACS entry format, CASSI abbreviations for common journals, duplicate DOIs/titles |
| `python scripts/check_references.py paper.docx --crossref [--find-doi]` | Optional online check against Crossref. `--crossref` sends only DOIs; `--find-doi` sends the text of reference entries that lack a DOI. Ask the user before using either. |
| `python scripts/check_numbers.py paper.docx [--si si.docx]` | Values in the abstract and conclusions that are missing from, or slightly different to, the main text, tables and SI; text values that disagree with tables |

Add `--json` to any script for machine-readable output.

## Output conventions
- Give drafted text ready to paste into the ACS Word template, with the section heading numbers used in the model paper (1. INTRODUCTION, 2. MATERIALS AND METHODS, 2.1. ..., 3. RESULTS AND DISCUSSION, 4. CONCLUSIONS).
- Use SI units and ACS conventions: space between number and unit (360 °C, 4 MPa, 12 L g_cat^−1 h^−1), minus sign "−" in exponents, "h" not "hr", "wt %", "vol %", "mL min^−1".
- Define each non-common abbreviation at first use in the abstract and again in the main text. JACS does not allow a separate abbreviation list and does not allow abbreviations in the title unless broadly known (e.g., CO2 is fine; ETR, SHAP, STY are not).
- End each drafting reply with a short list of open `[MISSING]`, `[CHECK]` and `[CITE-CHECK]` items.

## Reference files
| File | Use when |
|---|---|
| `references/jacs-requirements.md` | Manuscript type, length, title, abstract, TOC graphic, SI, data policy, graphics specs, cover letter, AI disclosure |
| `references/acs-template-layout.md` | Section order and Word styles of acstemplate_msw2010.dotx |
| `references/section-guide.md` | What goes in each section; model-paper outline and patterns |
| `references/ml-reporting.md` | Data, splits, validation, metrics (mean ± std over seeds/folds), baselines, interpretability, active learning loops, reproducibility |
| `references/catalysis-reporting.md` | Catalyst naming, synthesis, characterization, activity formulas, stability, controls, CO2 hydrogenation specifics |
| `references/acs-references.md` | ACS reference format and citation checks |
| `references/clear-writing.md` | Plain, precise scientific prose; patterns to avoid (skip if clean-writing is loaded) |
| `references/self-review.md` | Reviewer-style critique and JACS pre-submission checklist |
| `assets/manuscript-skeleton.md` | Empty JACS Article skeleton to start a draft |
| `scripts/` | Check scripts (see above); `manuscript_io.py` is their shared reader |
