# Self-review and pre-submission check

Run after a full draft or on request ("review my manuscript", "is it ready for JACS?"). Read the whole manuscript and SI first. Keep the review local.

## Part A. Simulated review (three reviewers)
Write each as a short report: summary of the claim (2−3 sentences), strengths, issues tagged CRITICAL / MAJOR / MINOR with location (section, line or figure) and a concrete fix. CRITICAL = would likely cause rejection; MAJOR = must fix for acceptance; MINOR = polish.

**Reviewer 1, JACS editor (fit and significance)**
- Is the advance fundamental and of broad interest, or a routine extension? Is the chemistry insight clear beyond ML accuracy?
- Do the title, abstract and first paragraphs make the case to a non-specialist?
- Is the length within the Article norm (8−10 journal pages)? Is detail that belongs in SI in the main text?
- Is the TOC graphic present and clear?

**Reviewer 2, ML specialist**
- Splits: grouped by catalyst? Leakage from multiple temperatures per catalyst, feature scaling or selection outside folds?
- Metrics: R², RMSE, MAE with units; mean ± SD over folds and seeds; baselines; parity plot.
- Extrapolation claims backed by leave-element-out or similar tests?
- Active learning: acquisition, candidate space, selection criteria, human bias, per-iteration accuracy, failures reported?
- SHAP/feature importance interpreted as model behavior, with correlated features addressed?
- Code, data, versions, seeds available?

**Reviewer 3, catalysis specialist**
- Conversion, selectivity (basis stated), STY, carbon balance defined and reported; conditions complete.
- Reproducibility (replicates, batches), stability (TOS), controls (each component removed, support only, blank).
- Benchmark comparison under comparable conditions.
- Characterization supports the claimed active phases; fresh vs spent; in situ data linked to the mechanism; peak assignments cited.
- Transport limitations or equilibrium limits considered where rates are compared.
- Mechanistic claims stay within evidence.

Then a short synthesis: overall verdict (ready / minor revision needed / major work needed), the top 3 fixes in order.

## Part B. Consistency checks
- Each number in abstract and conclusions matches the main text, figures, tables and SI (composition, STY, conversion, selectivity, conditions, data-set sizes, iteration counts).
- Catalyst names identical everywhere.
- Every figure, table, scheme, equation and SI item is cited in order; no orphan figures.
- Abbreviations defined at first use (abstract and main text separately); none in the title unless common.
- Units, significant figures and decimal places consistent.
- Methods describe every experiment shown in Results, and vice versa.
- Reference list: see `acs-references.md` checks.

## Part C. JACS pre-submission checklist
- [ ] Manuscript type chosen; Communication ≤ 2200 words (abstract to end of main text, incl. captions) or Article within norm
- [ ] Title: no "Novel"/"First", no series number, no uncommon abbreviations
- [ ] Authors: full first names; corresponding author(s) with * and e-mail; affiliations where work was done
- [ ] Abstract one paragraph, ≤ ~250 words, in the manuscript file
- [ ] TOC graphic in the manuscript file, per ACS TOC guidelines
- [ ] Sections labeled (Introduction, Methods/Experimental, Results and Discussion, Conclusions)
- [ ] Safety hazards stated in the Experimental Section if any
- [ ] Figures/tables embedded at first mention; captions stand alone; resolution and size meet Appendix 2; no color-only coding; no logos or web images; permissions for reused graphics
- [ ] No separate abbreviation list; no appendices; no disclaimers
- [ ] Associated Content: non-sentence description of each SI file with file type; SI is a separate, page-numbered file
- [ ] Data and code availability stated with repository DOI
- [ ] Author Information: corresponding author, present addresses, equal-contribution note only, competing-interest statement
- [ ] Funding sources with grant numbers in Acknowledgments and in the Funder Registry
- [ ] AI-tool use disclosed in Acknowledgments (and Methods if substantial)
- [ ] References complete with titles, ACS style, CASSI abbreviations, numbered in order, DOIs; no excessive self-citation
- [ ] Related unpublished/in-press work uploaded as SI for Review Only
- [ ] Track changes off; template styles applied or Times font with 1.5/double spacing; page numbers
- [ ] Cover letter: contact details, not under consideration elsewhere, preprint link and changes, why JACS, 6−8 suggested reviewers without conflicts
- [ ] Title and author list identical across all files and the submission system
