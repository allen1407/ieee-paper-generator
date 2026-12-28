<p align="center">
  <img src="examples/banner.svg" alt="IEEE Paper Generator: the prompt 'make a paper from this repo' becomes a finished two-column IEEE paper" width="100%">
</p>

<p align="center">
  <a href="#install"><img src="examples/readme/btn-install.svg" height="44" alt="Install it"></a>
  <a href="#prompt-templates"><img src="examples/readme/btn-prompt.svg" height="44" alt="Pick a prompt"></a>
  <a href="#look-inside-a-real-paper"><img src="examples/readme/btn-sample.svg" height="44" alt="Read a sample paper"></a>
</p>

# IEEE Paper Generator: AI research paper writer for Claude Code

**IEEE Paper Generator is an AI skill for Claude that turns a code repository into an IEEE-format research paper from one prompt.** It reads your project, finds and verifies real references, writes every section and checks the result. If a measured result isn't in your project, it doesn't make one up.

You get **Word, PDF or LaTeX**, in two-column IEEE format. &nbsp;[Questions](#questions) · [Contribute](#contribute) · [MIT license](LICENSE)

## Install

**1.** In Claude Code, run these one at a time:

```text
/plugin marketplace add allen1407/ieee-paper-generator
```

```text
/plugin install ieee-paper@ieee-paper-generator
```

**2.** Open your project folder and type:

```text
make a paper from this repo
```

**3.** Choose Word, PDF or LaTeX. That's the only thing it normally asks.

<details>
<summary><b>Using the Claude app, or installing by hand?</b></summary>
<br>

- **Claude apps:** download [`ieee-paper.skill`](dist/ieee-paper.skill) and upload it where you manage your skills.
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

**What are you starting from?** Click a card to jump to a prompt you can copy.

<p align="center">
  <a href="#student-project"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-student-dark.svg"><img src="examples/readme/card-student-light.svg" width="256" alt="Student project"></picture></a>
  <a href="#results-in-a-file"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-results-dark.svg"><img src="examples/readme/card-results-light.svg" width="256" alt="Results in a file"></picture></a>
  <a href="#system-with-no-measurements"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-system-dark.svg"><img src="examples/readme/card-system-light.svg" width="256" alt="System with no measurements"></picture></a>
  <a href="#survey-paper"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-survey-dark.svg"><img src="examples/readme/card-survey-light.svg" width="256" alt="Survey paper"></picture></a>
  <a href="#existing-draft"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-draft-dark.svg"><img src="examples/readme/card-draft-light.svg" width="256" alt="Existing draft"></picture></a>
  <a href="#revise-a-paper"><picture><source media="(prefers-color-scheme: dark)" srcset="examples/readme/card-revise-dark.svg"><img src="examples/readme/card-revise-light.svg" width="256" alt="Revise a paper"></picture></a>
</p>

### Student project

For a course project or final-year report.

```text
Make an IEEE conference paper from my project in this folder,
in Word, 6 pages.
Authors: [names, department, college, city, email]
Explain the method clearly and include an architecture
diagram.
```

<p align="right"><a href="#prompt-templates">↑ All prompts</a></p>

### Results in a file

For when you already have measurements to report.

```text
Write up the results in [results.csv] as a [4]-page
IEEE paper in LaTeX.
The main finding is [finding]. Compare it with [baseline].
```

<p align="right"><a href="#prompt-templates">↑ All prompts</a></p>

### System with no measurements

For something you built but never benchmarked.

```text
Make an IEEE system paper from this repo as a PDF.
I have no benchmark results, so focus on the architecture,
design choices and trade-offs.
```

<p align="right"><a href="#prompt-templates">↑ All prompts</a></p>

### Survey paper

For a topic, with no code or data.

```text
Write a [6]-page IEEE survey paper on [topic] in Word.
Focus on work since [2020] and group it by [approach].
```

<p align="right"><a href="#prompt-templates">↑ All prompts</a></p>

### Existing draft

For a paper you've already written.

```text
Put [draft.docx] into IEEE format as a PDF. Keep my argument
and claims.
Check every reference and tell me which ones you can't find.
```

<p align="right"><a href="#prompt-templates">↑ All prompts</a></p>

### Revise a paper

For changing a paper it already made. Use any of these:

```text
Shorten the paper to [4] pages without losing the main
result.
```

```text
Give me the same paper in LaTeX.
```

```text
A reviewer said: "[comment]". Revise the paper to address it,
using only results we have.
```

<p align="right"><a href="#prompt-templates">↑ All prompts</a></p>

### Full control

Copy this, fill in what you know and **delete the lines you don't need**.

```text
Make an IEEE paper from this repo.

Format: [Word / PDF / LaTeX]
Type: [conference / journal / survey]
Venue: [name, or "none yet"]
Page limit: [6]
Title idea: [optional]
Authors: [name, department, university, city, country, email]
Main point: [the one thing the paper should show]
Results are in: [file or folder]
Compare against: [baseline or earlier method]
Must mention: [dataset, funding, supervisor]
Leave out: [anything private or unfinished]
```

<details>
<summary><b>See the template filled in</b></summary>
<br>

```text
Make an IEEE paper from this repo.

Format: Word
Type: conference
Page limit: 6
Authors: Asha Rao, Dept. of Computer Science, Example
University, Pune, India, asha@example.edu
Main point: our small model detects leaf disease almost as
well as ResNet-50 but runs on a phone
Results are in: results/metrics.json
Compare against: ResNet-50
Must mention: the PlantVillage dataset
Leave out: the unfinished mobile app
```

</details>

> [!TIP]
> The best thing you can give it is a results file. Even a small `results.csv` or a saved log makes a stronger paper than a long prompt.

## Look inside a real paper

[![Three pages of a sample IEEE paper made by the skill](examples/preview.png)](examples/fraud-detection-paper.pdf)

The prompt was `make a paper from this repo`. The repo held two Python scripts, the data and saved predictions, with no README and no written results. The skill scored the predictions, ran the missing experiments and wrote the paper in about 27 minutes.

| References verified | Numbers traced to files | Failed checks |
|:---:|:---:|:---:|
| **25 of 25** | **156 of 156** | **0** |

**Open a page to read it:**

<details>
<summary><b>Page 1: title, abstract and introduction</b></summary>
<br>

The abstract gives the finding with its numbers, and the introduction lists the contributions.

<a href="examples/fraud-detection-paper.pdf"><img src="examples/readme/page-1.png" alt="Page 1: title, abstract and introduction of the sample paper" width="100%"></a>

</details>

<details>
<summary><b>Page 2: method diagram, equation and setup tables</b></summary>
<br>

It drew the diagram and typeset the equation and both tables.

<a href="examples/fraud-detection-paper.pdf"><img src="examples/readme/page-2.png" alt="Page 2: method diagram, equation and setup tables of the sample paper" width="100%"></a>

</details>

<details>
<summary><b>Page 3: results charts</b></summary>
<br>

Two charts, and text that explains what they show.

<a href="examples/fraud-detection-paper.pdf"><img src="examples/readme/page-3.png" alt="Page 3: results charts of the sample paper" width="100%"></a>

</details>

<details>
<summary><b>Page 4: result tables, limitations and conclusion</b></summary>
<br>

It includes confidence intervals and a section on what the study can't show.

<a href="examples/fraud-detection-paper.pdf"><img src="examples/readme/page-4.png" alt="Page 4: result tables, limitations and conclusion of the sample paper" width="100%"></a>

</details>

**[Read all 5 pages as a PDF](examples/fraud-detection-paper.pdf)**, including the 25 references.

<sub>It is an unedited AI draft that no human author has verified. Afterwards, the author block and acknowledgment were changed to label it as a sample, and it was rebuilt with LaTeX.</sub>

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

<details>
<summary><b>What's inside the skill?</b></summary>
<br>

```text
skills/ieee-paper/
├── SKILL.md        the workflow
├── references/     IEEE format, section guide, humanizer, source syntax
├── scripts/        repo scan, references, figures, build, checks
└── evals/          test prompts
```

</details>

## Contribute

Help is welcome, and much of it needs no coding: open a file in Word or Overleaf, try the skill on your own project, or test it on Windows.

- **New here?** Pick a [good first issue](https://github.com/allen1407/ieee-paper-generator/labels/good%20first%20issue).
- **Know some Python?** See [help wanted](https://github.com/allen1407/ieee-paper-generator/labels/help%20wanted).
- **Setup and rules** are in [CONTRIBUTING.md](CONTRIBUTING.md).

---

<p align="center">
  <b>Made a paper with it?</b> <a href="https://github.com/allen1407/ieee-paper-generator">Star the repo</a> so others can find it, or <a href="https://github.com/allen1407/ieee-paper-generator/issues">report a problem</a>.
</p>

<p align="center"><sub>Made by <a href="https://github.com/allen1407">Allen Peter</a> · <a href="LICENSE">MIT license</a> · Independent project, not affiliated with or endorsed by IEEE.</sub></p>
