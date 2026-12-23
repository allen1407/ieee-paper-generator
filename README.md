# IEEE Paper Generator

**Turn a code repository into an IEEE-format research paper with one prompt.** Get it as Word, PDF or LaTeX, with real, verified references and no made-up results.

This is an AI agent skill for Claude Code and the Claude apps.

```text
make a paper from this repo
```

It asks one question (Word, PDF or LaTeX?) and does the rest.

## Example

[![Three pages of a sample IEEE paper made by the skill](examples/preview.png)](examples/fraud-detection-paper.pdf)

**[Read the full 5-page sample (PDF)](examples/fraud-detection-paper.pdf)**

The prompt was `make a paper from this repo`. The repo held two Python scripts, the data and saved predictions, with no README and no written results. The skill scored the predictions, ran the missing experiments and wrote the paper in about 27 minutes. All 25 references were verified and all 156 checked numbers were traced to files.

It is an unedited AI draft that no human author has verified. Afterwards, the author block and acknowledgment were changed to label it as a sample, and it was rebuilt with LaTeX.

## What you get

| | |
|---|---|
| **IEEE format** | Two-column layout, numbered sections, figures, tables, equations and references. LaTeX output uses the standard `IEEEtran` class |
| **Real references** | Papers are found through OpenAlex, Crossref and arXiv, then looked up again to confirm the title, first author and year. Retracted papers are rejected |
| **Numbers you can trace** | Every measured result must match a file in your repo, or the check fails |
| **Built-in humanizer** | Every section is edited for plain, specific, natural writing. A separate check confirms that no number, citation or equation changed |
| **Page limit** | 6 pages by default. Ask for any other limit in the prompt |
| **Overlap check** | Flags text too close to the abstracts of cited papers or to documents in your repo |
| **Figures** | Architecture diagrams and result charts sized for IEEE columns |

## Install

**Claude Code**

```text
/plugin marketplace add allen1407/ieee-paper-generator
/plugin install ieee-paper@ieee-paper-generator
```

**Claude apps:** download [`dist/ieee-paper.skill`](dist/ieee-paper.skill) and upload it where you manage your skills.

**By hand:** copy `skills/ieee-paper` into `~/.claude/skills/`.

## Example prompts

```text
make an IEEE conference paper from this project, in Word
write up my results in results.csv as a 4 page IEEE paper, LaTeX
write an IEEE survey paper on federated learning for medical imaging
put my draft into IEEE format and check the references
```

## How it works

1. **Reads the repo:** code, results, notebooks and docs. Files with secret-like names are skipped.
2. **Records the evidence:** each number is tied to its source file.
3. **Finds references** and reads their abstracts before citing them.
4. **Drafts** every section, with figures and tables.
5. **Humanizes** the whole paper.
6. **Checks** format, references, numbers, overlap and length, and fixes what fails.
7. **Delivers** the paper and a short report of anything left for you.

No results in the repo? It writes a system paper, a survey or a proposal instead of inventing them.

## Requirements

- Python 3.8 or newer. The scripts use only the standard library.
- `matplotlib` for figures.
- Internet access for finding references.
- For PDF: [Tectonic](https://tectonic-typesetting.github.io) or another LaTeX engine for the best result, or Chrome, Edge or Chromium. Word and LaTeX files need neither.

## Use it responsibly

- **You are the author.** Read the paper and confirm every claim before you submit it.
- **AI use is disclosed.** IEEE asks authors to disclose AI-generated content in the acknowledgments, so the paper includes that statement.
- **The overlap check is not a full plagiarism check.** Use Turnitin, iThenticate or your institution's tool before submitting.
- **No promises about AI detectors.** The humanizer improves the writing. It does not guarantee a score.
- Page limits and AI rules differ by venue, so check yours. Some courses and venues do not allow AI-written text.

## Project layout

```text
skills/ieee-paper/
├── SKILL.md        the workflow
├── references/     IEEE format, section guide, humanizer, source syntax
├── scripts/        repo scan, references, figures, build, checks
└── evals/          test prompts
```

Found a problem? [Open an issue](https://github.com/allen1407/ieee-paper-generator/issues). If it saved you time, a star helps others find it.

## License

[MIT](LICENSE)

---

Made by [Allen Peter](https://github.com/allen1407). This is an independent project, not affiliated with or endorsed by IEEE.
