<div align="center">

# IEEE Paper Generator

**Your project in. A finished, referenced paper out.**

An AI research paper writer for Claude Code. It turns a code repo into an IEEE-format paper from one prompt, in Word, PDF or LaTeX.

[![License: MIT](https://img.shields.io/badge/license-MIT-E08A1E.svg)](LICENSE)
![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-B4532A.svg)
![Python](https://img.shields.io/badge/python-3.8+-3776AB.svg)
![Output](https://img.shields.io/badge/output-Word%20%7C%20PDF%20%7C%20LaTeX-1B4F8A.svg)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-16794C.svg)](CONTRIBUTING.md)
[![Good first issues](https://img.shields.io/github/issues/allen1407/ieee-paper-generator/good%20first%20issue?label=good%20first%20issues&color=7057ff)](https://github.com/allen1407/ieee-paper-generator/labels/good%20first%20issue)

[![IEEE Paper Generator promo: one prompt becomes a finished paper with verified references](examples/promo.gif)](examples/fraud-detection-paper.pdf)

<sub>The paper in the animation is a real sample. Click to read it.</sub>

### [Install it](#try-it-in-two-minutes) · [Read a sample paper](examples/fraud-detection-paper.pdf) · [Pick an issue](https://github.com/allen1407/ieee-paper-generator/labels/good%20first%20issue)

<sub>It writes a draft, and you are the author. Read and check every paper before you submit it.</sub>

</div>

---

## Why this exists

Finishing a project is one job. Writing it up is another: two columns, a page limit, numbered references, and figures that fit. Asking a chatbot is quick, but it can invent references and results that look completely real.

This skill **starts from what is actually in your project**. It reads the code and saved results, looks up real papers to cite, and leaves out any measured result it can't trace.

## What is inside

| Part | What it does |
|---|---|
| **Project reader** | Reads your code, data and saved results, and works out what kind of paper they support. |
| **Reference finder** | Looks up real papers and formats them in IEEE style. It never types a citation from memory. |
| **Number check** | Traces each measured number to a file in your project or a run it actually did. |
| **Writer and humanizer** | Drafts every section, then edits the wording so it reads naturally. This runs automatically. |
| **Figures and tables** | Draws architecture diagrams and results charts, and sets tables in IEEE style. |
| **Final checks** | Checks page limit, format, citations and text overlap with the sources it gathered. |

You also get a report listing what was checked, what was added and what you still need to fill in.

## See a real result

[![Three pages of a sample IEEE paper made by the skill](examples/preview.png)](examples/fraud-detection-paper.pdf)

The prompt was `make a paper from this repo`. The repo held two Python scripts, the data and saved predictions, with no README and no written results. About 27 minutes later there was a [5-page paper](examples/fraud-detection-paper.pdf).

| References verified | Numbers traced to files | Failed checks |
|:---:|:---:|:---:|
| **25 of 25** | **156 of 156** | **0** |

<sub>It is an unedited AI draft that no human author has verified. Afterwards, the author block and acknowledgment were changed to label it as a sample, and it was rebuilt with LaTeX.</sub>

## Try it in two minutes

In Claude Code, run these one at a time:

```text
/plugin marketplace add allen1407/ieee-paper-generator
```

```text
/plugin install ieee-paper@ieee-paper-generator
```

Then open your project folder and type:

```text
make a paper from this repo
```

It asks whether you want Word, PDF or LaTeX, then gets to work. Installing takes a couple of minutes; writing the paper takes longer.

<details>
<summary><b>Using the Claude app, or installing by hand?</b></summary>
<br>

- **Claude apps:** download [`ieee-paper.skill`](https://github.com/allen1407/ieee-paper-generator/releases/latest/download/ieee-paper.skill) and upload it where you manage your skills.
- **By hand:** copy the `skills/ieee-paper` folder into `~/.claude/skills/`.

</details>

<details>
<summary><b>What do I need on my computer?</b></summary>
<br>

| For | You need |
|---|---|
| Everything | Python 3.8 or newer, and internet access to find references |
| Charts and diagrams | `matplotlib` |
| PDF | [Tectonic](https://tectonic-typesetting.github.io) or another LaTeX engine for the best result, or Chrome, Edge or Chromium |
| Word or LaTeX files | Nothing extra |

</details>

## Prompt templates

One line is enough. For more control, **click what you're starting from** and copy the prompt.

<p align="center">
  <a href="docs/PROMPTS.md#student-project"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-student-dark.svg"><img src="examples/readme/card-student-light.svg" width="256" alt="Student project"></picture></a>
  <a href="docs/PROMPTS.md#results-in-a-file"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-results-dark.svg"><img src="examples/readme/card-results-light.svg" width="256" alt="Results in a file"></picture></a>
  <a href="docs/PROMPTS.md#system-with-no-measurements"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-system-dark.svg"><img src="examples/readme/card-system-light.svg" width="256" alt="System with no measurements"></picture></a>
  <a href="docs/PROMPTS.md#survey-paper"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-survey-dark.svg"><img src="examples/readme/card-survey-light.svg" width="256" alt="Survey paper"></picture></a>
  <a href="docs/PROMPTS.md#existing-draft"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-draft-dark.svg"><img src="examples/readme/card-draft-light.svg" width="256" alt="Existing draft"></picture></a>
  <a href="docs/PROMPTS.md#revise-a-paper"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-revise-dark.svg"><img src="examples/readme/card-revise-light.svg" width="256" alt="Revise a paper"></picture></a>
</p>

Want to set the venue, page limit and authors yourself? Use the [full template](docs/PROMPTS.md#full-control).

> [!TIP]
> The best thing you can give it is a results file. Even a small `results.csv` or a saved log makes a stronger paper than a long prompt.

## Built with

**Python**, using only the standard library for the scripts, plus **matplotlib** for figures. **IEEEtran** and any LaTeX engine for the best PDF, with **Chrome, Edge or Chromium** as a fallback. One source file builds all three formats, so Word, PDF and LaTeX share the same content.

## An honest status

| Works today | Needs testing | Not built yet |
|---|---|---|
| A full paper from one prompt | [Two-column layout in Microsoft Word](https://github.com/allen1407/ieee-paper-generator/issues/2) | [Pseudocode blocks](https://github.com/allen1407/ieee-paper-generator/issues/8) |
| Word, PDF and LaTeX files from one source | [LaTeX files on Overleaf](https://github.com/allen1407/ieee-paper-generator/issues/1) | [Error bars and box plots](https://github.com/allen1407/ieee-paper-generator/issues/7) |
| Reference lookup and number tracing | [Windows and Linux](https://github.com/allen1407/ieee-paper-generator/issues/4) | [Some LaTeX math commands](https://github.com/allen1407/ieee-paper-generator/issues/6) |
| Plugin install in Claude Code | [The Claude app](https://github.com/allen1407/ieee-paper-generator/issues/3) | [Automated tests](https://github.com/allen1407/ieee-paper-generator/issues/9) |

It has been developed and tested on a Mac. It can't promise a plagiarism score, an AI-detector result or acceptance.

## Questions

<details>
<summary><b>Will it invent results?</b></summary>
<br>

It is built not to. Measured numbers must trace to a file in your project or to something it actually ran, and it tells you which experiments it added. With no results, it writes a system paper, survey or proposal instead.

</details>

<details>
<summary><b>Can it convert my Word paper to IEEE format?</b></summary>
<br>

Yes, it is designed for that too. Put your draft in the folder and ask:

```text
Put [draft.docx] into IEEE format in Word. Keep my argument
and claims.
```

It keeps your claims, looks up your references, and tells you about any it can't find. It also edits the wording, so compare the result with your original.

</details>

<details>
<summary><b>Will it pass Turnitin or an AI detector?</b></summary>
<br>

No tool can promise that, and this one doesn't. Its overlap check covers only the sources it gathered, so run your institution's checker before submitting. The humanizer improves the writing and doesn't aim for a detector score.

</details>

<details>
<summary><b>Can I submit the paper as it is?</b></summary>
<br>

Read it first. You are the author, so confirm every claim, fill in the highlighted details and check your venue's rules. IEEE asks authors to disclose AI-generated content, so the paper includes that statement. Some courses and venues don't allow AI-written text.

</details>

<details>
<summary><b>Does it change or upload my code?</b></summary>
<br>

It doesn't edit your files. Its work goes in a new `ieee-paper-output` folder. Claude reads your project the same way it does in any session, and reference searches are meant to use general topic words, not your unpublished details. Files with secret-like names are skipped by its project scan.

</details>

## Contribute

Help is welcome, especially from **students**, **researchers who review papers** and anyone with **Word, Overleaf or a Windows computer**. Much of it needs no coding.

- Browse the [good first issues](https://github.com/allen1407/ieee-paper-generator/labels/good%20first%20issue) and [help wanted](https://github.com/allen1407/ieee-paper-generator/labels/help%20wanted).
- Read [CONTRIBUTING.md](CONTRIBUTING.md) for setup, checks and how to open a pull request.
- Never include unpublished results, private data or keys in an issue or pull request.

## Project map

```text
skills/ieee-paper/   the skill: SKILL.md, IEEE guides, scripts, test prompts
docs/                prompt templates
examples/            sample paper, promo, quickstart test file
dist/                packaged skill for the Claude app
```

## Credits

Built by [Allen Peter](https://github.com/allen1407). Licensed under the [MIT License](LICENSE).

If it helps you, [star the repo](https://github.com/allen1407/ieee-paper-generator) so others can find it.

<sub>Independent project, not affiliated with or endorsed by IEEE.</sub>

<sub>Keywords: IEEE paper generator, AI research paper writer, IEEE format, IEEEtran, LaTeX, conference paper, journal paper, literature review, citations, academic writing, humanizer, Claude Code skill, final-year project.</sub>
