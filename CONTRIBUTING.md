# Contributing

Thanks for helping. You don't need to be a programmer: testing a file in Word or Overleaf and telling us what you saw is just as useful as code.

## Ways to help

| You have... | Start here |
|---|---|
| **10 minutes and Word or Overleaf** | Issues labelled [`good first issue`](https://github.com/allen1407/ieee-paper-generator/labels/good%20first%20issue) |
| **A Windows or Linux computer** | Issues labelled [`testing`](https://github.com/allen1407/ieee-paper-generator/labels/testing) |
| **Some Python** | Issues labelled [`help wanted`](https://github.com/allen1407/ieee-paper-generator/labels/help%20wanted) |
| **A project of your own** | Run the skill on it and [report what went wrong](https://github.com/allen1407/ieee-paper-generator/issues/new/choose) |

## Try it without running the whole skill

`examples/quickstart/paper.md` is a one-page test file with text, an equation, a table and lists. You need Python 3.8 or newer. Word and LaTeX files need nothing else; PDF needs a LaTeX engine or Chrome, Edge or Chromium.

```bash
git clone https://github.com/allen1407/ieee-paper-generator.git
cd ieee-paper-generator
python3 skills/ieee-paper/scripts/build.py examples/quickstart/paper.md --format docx --out out
```

Change `docx` to `latex` or `pdf` for the other formats.

## Where things are

| File in `skills/ieee-paper/` | What it does |
|---|---|
| `SKILL.md` | The steps Claude follows |
| `references/` | IEEE format, section guide, humanizer and file syntax |
| `scripts/build.py` | Makes the Word, PDF and LaTeX files |
| `scripts/mathconv.py` | Converts equations for Word and PDF |
| `scripts/figure.py` | Draws charts and diagrams |
| `scripts/refs.py` | Finds and verifies references |
| `scripts/check.py` | Checks style, numbers, format and overlap |
| `evals/` | Test prompts for the whole skill |

## Making a change

1. Comment on the issue, so two people don't do the same work.
2. Fork the repo and create a branch.
3. Keep the change small, and match the code around it.
4. Build the quickstart paper in all three formats and look at the results.
5. Open a pull request that says what changed and how you checked it.

Please don't edit `dist/ieee-paper.skill`. It is a packaged copy of `skills/ieee-paper/`, and the maintainer rebuilds it.

## Ground rules

- **Scripts use only the Python standard library**, except `matplotlib` for figures. That keeps installing simple.
- **No invented results or references.** Changes must not weaken the checks that catch them.
- **No promises about AI detectors or plagiarism scores.**
- **No private data.** Remove names, unpublished results and keys from anything you attach.
- Be kind and patient with each other.

Your work will be released under the [MIT license](LICENSE).
