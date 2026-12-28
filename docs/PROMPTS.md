# Prompt templates

Copy one, replace the parts in [brackets] and paste it into Claude Code from your project folder.

[Student project](#student-project) · [Results in a file](#results-in-a-file) · [System with no measurements](#system-with-no-measurements) · [Survey paper](#survey-paper) · [Existing draft](#existing-draft) · [Revise a paper](#revise-a-paper) · [Full control](#full-control)

## Student project

For a course project or final-year report.

```text
Make an IEEE conference paper from my project in this folder,
in Word, 6 pages.
Authors: [names, department, college, city, email]
Explain the method clearly and include an architecture
diagram.
```

<p align="right"><a href="#prompt-templates">↑ Back to top</a></p>

## Results in a file

For when you already have measurements to report.

```text
Write up the results in [results.csv] as a [4]-page
IEEE paper in LaTeX.
The main finding is [finding]. Compare it with [baseline].
```

<p align="right"><a href="#prompt-templates">↑ Back to top</a></p>

## System with no measurements

For something you built but never benchmarked.

```text
Make an IEEE system paper from this repo as a PDF.
I have no benchmark results, so focus on the architecture,
design choices and trade-offs.
```

<p align="right"><a href="#prompt-templates">↑ Back to top</a></p>

## Survey paper

For a topic, with no code or data.

```text
Write a [6]-page IEEE survey paper on [topic] in Word.
Focus on work since [2020] and group it by [approach].
```

<p align="right"><a href="#prompt-templates">↑ Back to top</a></p>

## Existing draft

For a paper you've already written.

```text
Put [draft.docx] into IEEE format as a PDF. Keep my argument
and claims.
Check every reference and tell me which ones you can't find.
```

<p align="right"><a href="#prompt-templates">↑ Back to top</a></p>

## Revise a paper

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

<p align="right"><a href="#prompt-templates">↑ Back to top</a></p>

## Full control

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

[← Back to the README](../README.md)
