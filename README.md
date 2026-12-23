<p align="center">
  <img src="examples/banner.svg" alt="IEEE Paper Generator: the prompt 'make a paper from this repo' becomes a finished two-column IEEE paper" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-1b4f8a"></a>
  <img alt="Output: Word, PDF, LaTeX" src="https://img.shields.io/badge/output-Word%20%7C%20PDF%20%7C%20LaTeX-1b4f8a">
  <a href="https://github.com/allen1407/ieee-paper-generator/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/allen1407/ieee-paper-generator?color=d98324"></a>
</p>

<p align="center">
  <b><a href="#install">Install</a></b> &nbsp;·&nbsp;
  <b><a href="#prompt-templates">Prompt templates</a></b> &nbsp;·&nbsp;
  <b><a href="#see-a-real-result">Sample paper</a></b> &nbsp;·&nbsp;
  <b><a href="#how-it-works">How it works</a></b> &nbsp;·&nbsp;
  <b><a href="#questions">Questions</a></b>
</p>

**IEEE Paper Generator is an AI skill for Claude that turns a code repository into an IEEE-format research paper from one prompt.** It reads your project, finds and verifies real references, writes every section and checks the result. If a measured result isn't in your project, it doesn't make one up.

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

One line is enough. For more control, copy the template, fill in what you know and **delete the lines you don't need**.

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
Authors: Asha Rao, Dept. of Computer Science, Example University, Pune, India, asha@example.edu
Main point: our small model detects leaf disease almost as well as ResNet-50 but runs on a phone
Results are in: results/metrics.json
Compare against: ResNet-50
Must mention: the PlantVillage dataset
Leave out: the unfinished mobile app
```

</details>

**Pick the one that fits you:**

<details>
<summary>🎓 <b>Student project or final-year report</b></summary>
<br>

```text
Make an IEEE conference paper from my project in this folder, in Word, 6 pages.
Authors: [names, department, college, city, email]
Explain the method clearly and include an architecture diagram.
```

</details>

<details>
<summary>📊 <b>I have results in a file</b></summary>
<br>

```text
Write up the results in [results.csv] as a [4]-page IEEE paper in LaTeX.
The main finding is [finding]. Compare it with [baseline].
```

</details>

<details>
<summary>🛠️ <b>I built a system but never measured it</b></summary>
<br>

```text
Make an IEEE system paper from this repo as a PDF.
I have no benchmark results, so focus on the architecture, design choices and trade-offs.
```

</details>

<details>
<summary>📚 <b>Survey paper, no code</b></summary>
<br>

```text
Write a [6]-page IEEE survey paper on [topic] in Word.
Focus on work since [2020] and group it by [approach].
```

</details>

<details>
<summary>✏️ <b>I already have a draft</b></summary>
<br>

```text
Put [draft.docx] into IEEE format as a PDF. Keep my argument and claims.
Check every reference and tell me which ones you can't find.
```

</details>

<details>
<summary>🔁 <b>Change a paper it already made</b></summary>
<br>

```text
Shorten the paper to [4] pages without losing the main result.
```

```text
Give me the same paper in LaTeX.
```

```text
A reviewer said: "[comment]". Revise the paper to address it, using only results we have.
```

</details>

> [!TIP]
> The best thing you can give it is a results file. Even a small `results.csv` or a saved log makes a stronger paper than a long prompt.

## See a real result

[![Three pages of a sample IEEE paper made by the skill](examples/preview.png)](examples/fraud-detection-paper.pdf)

<p align="center"><b><a href="examples/fraud-detection-paper.pdf">Read the full 5-page sample (PDF)</a></b></p>

The prompt was `make a paper from this repo`. The repo held two Python scripts, the data and saved predictions, with no README and no written results. The skill scored the predictions, ran the missing experiments and wrote the paper in about 27 minutes.

| References verified | Numbers traced to files | Failed checks |
|:---:|:---:|:---:|
| **25 of 25** | **156 of 156** | **0** |

<sub>It is an unedited AI draft that no human author has verified. Afterwards, the author block and acknowledgment were changed to label it as a sample, and it was rebuilt with LaTeX.</sub>

## How it works

```mermaid
flowchart LR
    A[Read the repo] --> B[Record evidence]
    B --> C[Find references]
    C --> D[Draft]
    D --> E[Humanize]
    E --> F{Checks pass?}
    F -- no --> D
    F -- yes --> G[Word, PDF or LaTeX]
```

| | |
|---|---|
| **Real references** | Found through OpenAlex, Crossref and arXiv, then looked up again to confirm title, first author and year. Papers marked as retracted are rejected |
| **Traceable numbers** | Every measured result must match a file in your project, or the check fails |
| **IEEE format** | Two columns, numbered sections, figures, tables, equations and references. LaTeX uses the standard `IEEEtran` class |
| **Humanizer** | Edits every section for plain, specific writing, then confirms no number, citation or equation changed |
| **Length** | 6 pages by default, or the limit you give |
| **Overlap check** | Flags text too close to cited abstracts or your own project documents |

## Questions

<details>
<summary><b>Will it invent results?</b></summary>
<br>

It is built not to. Measured numbers must trace to a file in your project or to something it actually ran, and it tells you which experiments it added. With no results, it writes a system paper, survey or proposal instead.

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

---

<p align="center">
  <b>Made a paper with it?</b> <a href="https://github.com/allen1407/ieee-paper-generator">Star the repo</a> so others can find it, or <a href="https://github.com/allen1407/ieee-paper-generator/issues">report a problem</a>.
</p>

<p align="center"><sub>Made by <a href="https://github.com/allen1407">Allen Peter</a> · <a href="LICENSE">MIT license</a> · Independent project, not affiliated with or endorsed by IEEE.</sub></p>
