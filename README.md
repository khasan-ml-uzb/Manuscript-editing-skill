# scientific-writing: a Claude skill for JACS manuscripts on ML + catalysis

`scientific-writing` is an [Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for Claude. It helps you plan, draft, revise and check a research manuscript for the *Journal of the American Chemical Society* (JACS) or other ACS journals. It is tuned for papers that combine machine learning with heterogeneous catalysis, such as ML-guided catalyst discovery for CO2 hydrogenation, but most of it applies to any experimental chemistry paper.

## What it does

- **Structure**: JACS Article and Communication formats, section order and Word styles of the ACS manuscript template, and a section-by-section content guide based on a published JACS ML + catalysis paper.
- **ML reporting**: data description, grouped train/test splits to avoid leakage, metrics as mean ± SD over folds and seeds, baselines, active-learning loop reporting, SHAP/feature-importance caveats, applicability domain, and code and data availability.
- **Catalysis reporting**: catalyst naming, synthesis and characterization details, conversion/selectivity/STY/carbon-balance equations, ASF analysis, stability, controls, benchmarking and mechanistic claims.
- **JACS/ACS rules**: title, abstract, TOC graphic, Supporting Information descriptions, data policy, graphics specifications, author information, funding, AI-use disclosure and cover letter.
- **References**: ACS reference format, CASSI abbreviations and citation checks.
- **Self-review**: a simulated three-reviewer critique (JACS editor, ML reviewer, catalysis reviewer) and a JACS pre-submission checklist.
- **Safety rules**: Claude must not invent data, numbers or references. It marks gaps as `[MISSING]`, `[CHECK]` or `[CITE-CHECK]`, and it does not send unpublished text to outside services.

## Repository layout

```
scientific-writing/              the skill folder (install this)
  SKILL.md                       main instructions
  references/
    jacs-requirements.md         JACS author-guide rules
    acs-template-layout.md       ACS Word template order and styles
    section-guide.md             what goes in each section
    ml-reporting.md              ML reporting standards
    catalysis-reporting.md       catalysis reporting standards
    acs-references.md            ACS reference style and checks
    clear-writing.md             plain scientific prose
    self-review.md               reviewer critique and submission checklist
  assets/
    manuscript-skeleton.md       empty JACS Article skeleton
dist/scientific-writing.zip      ready-to-upload zip of the skill folder
```

## Installation

### Option 1: Claude Code, for one project
1. Download this repository (green **Code** button → **Download ZIP**, or `git clone https://github.com/khasan-ml-uzb/manuscript-editing-skill.git`).
2. Copy the `scientific-writing` folder into your project's `.claude/skills/` folder:
   - Windows: `<your project>\.claude\skills\scientific-writing\SKILL.md`
   - macOS/Linux: `<your project>/.claude/skills/scientific-writing/SKILL.md`
3. Start Claude Code in that project. Type `/skills` (or ask "what skills do you have?") to check that it is listed.

### Option 2: Claude Code, for all your projects
Copy the `scientific-writing` folder into your personal skills folder:
- Windows: `%USERPROFILE%\.claude\skills\scientific-writing\`
- macOS/Linux: `~/.claude/skills/scientific-writing/`

macOS/Linux one-liner:
```bash
git clone https://github.com/khasan-ml-uzb/manuscript-editing-skill.git /tmp/mes && mkdir -p ~/.claude/skills && cp -r /tmp/mes/scientific-writing ~/.claude/skills/
```

### Option 3: Claude.ai or the Claude desktop app
1. Download `dist/scientific-writing.zip` from this repository.
2. In Claude, open **Settings → Capabilities** (called **Skills** in some versions) and make sure skills (and code execution, if asked) are turned on.
3. Choose **Upload skill** and select the zip.
4. Turn the skill on. It is then available in your chats.

If you change any file, rebuild the zip so that the `scientific-writing` folder is at the top level of the archive:
```bash
zip -r scientific-writing.zip scientific-writing
```

### Option 4: Claude API / Agent SDK
Upload the skill folder through the Skills API or place it in the skills directory your agent loads. See Anthropic's Agent Skills documentation.

## How to use it

Claude loads the skill on its own when you ask about a manuscript. You can also name it: "Use the scientific-writing skill to ...".

Example requests:
- "Here are my results and figure list. Draft an outline for a JACS Article."
- "Write the Methods section for the ML part. Model: XGBoost, 5-fold grouped CV, 10 seeds. Data: attached CSV."
- "Draft the abstract (max 250 words) from this Results section."
- "Check my Results section against the ML and catalysis reporting standards."
- "Format these references in ACS style." (attach the .bib or .ris)
- "Act as three JACS reviewers and review my manuscript." (attach the .docx or PDF)
- "Run the JACS pre-submission checklist on this manuscript and SI."
- "Write a cover letter for JACS."

Tips:
- Give Claude the real numbers, figure list and references. The skill forbids inventing them, so missing items come back marked `[MISSING]` for you to fill in.
- Verify every reference Claude formats against the publisher page before submission.
- Always check the live JACS author guide before you submit. Journal rules change, and this skill reflects the guide dated 5 October 2026.
- ACS requires you to disclose AI-assisted writing in the Acknowledgments.

### Using it with a prose-style skill
If you also use a separate writing-style skill (for example one named `clean-writing`), that skill wins on prose style and reference format. This skill then supplies structure, reporting standards and checks.

## Adapting it to another journal
Replace `references/jacs-requirements.md` and `references/acs-template-layout.md` with your journal's rules, and update the description and "Output conventions" in `SKILL.md`. The ML, catalysis and self-review files are journal-independent.

## Sources and acknowledgments

- The JACS rules are summarized in our own words from the public JACS author guidelines and the ACS manuscript template. They are not affiliated with or endorsed by the American Chemical Society. No ACS documents are redistributed here.
- The section guide cites, as a structural model, Du, P. et al. Machine Learning-Assisted Development of High-Performance Ethanol Synthesis Catalysts via CO2 Hydrogenation. *J. Am. Chem. Soc.* **2026**, *148*, 31154−31170 (DOI: 10.1021/jacs.6c06886). Only its outline and a few headline figures are described; no text is reproduced.
- Some ideas (no-fabrication rules, evidence checks, simulated multi-reviewer critique, writing-quality checks) were inspired by two open-source skill collections:
  - [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) (MIT licence)
  - [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) (CC BY-NC 4.0)

  No files or text were copied from either project. All text in this repository is original.

## Licence

MIT. See [LICENSE](LICENSE).
