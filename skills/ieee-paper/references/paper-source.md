# Writing paper.md

One source file builds all three formats.

## Settings

The file opens with JSON between `---` lines:

```
---
{
  "title": "Paper Title in Title Case",
  "authors": [
    {"name": "Asha Rao", "affiliation": "Dept. of Computer Science", "organization": "Example University", "location": "Pune, India", "email": "asha@example.edu"}
  ],
  "keywords": ["gradient boosting", "tabular data"],
  "document_class": "conference",
  "anonymous": false
}
---
```

Unknown author details: use `"name": "[[TODO: author name]]"`. Never guess a name, affiliation or email. `[[TODO: ...]]` works anywhere, is highlighted in the output, and is listed in the report.

## Body

```
## Abstract
One paragraph.

## Introduction {#sec:intro}
Text with *italic*, **bold**, `code`, $x_i$ and citations [@chen2016xgboost; @ke2017lightgbm].
See @fig:pipeline, @tab:results, @eq:loss and @sec:intro.

### A subsection

- bullet
1. numbered item

$$ L = \frac{1}{n}\sum_{i=1}^{n} (y_i - \hat{y}_i)^2 $$ {#eq:loss}

![Processing pipeline.](figs/pipeline.png){#fig:pipeline}

Table: Accuracy on the test set {#tab:results}

| Model | Accuracy |
|---|---|
| Baseline | 0.80 |

## Acknowledgment
...
```

- Cross-references print the whole label: `@fig:x` gives "Fig. 1", `@tab:x` gives "Table I", `@eq:x` gives "(1)", `@sec:x` gives "Section II". Don't write "Fig." yourself.
- Section, figure, table and equation numbers and the reference list are automatic. `Abstract` and `Acknowledgment` are not numbered. Don't write a References section.
- Add ` .wide` in the braces (`{#fig:x .wide}`) to span both columns. Use it for tables with more than about 5 columns.
- Leave a blank line between blocks. A display equation goes on a single line.
- Write a literal dollar sign as `\$`.

## Math

Supported: Greek letters, scripts, `\frac`, `\sqrt`, `\sum`, `\prod`, `\int`, `\left( \right)`, `\hat`, `\bar`, `\tilde`, `\vec`, `\text`, `\mathrm`, `\operatorname`, `\mathbf`, `\mathbb`, `\mathcal`, `\log`-style functions, common relations and arrows, and the `matrix`, `pmatrix`, `bmatrix`, `cases` and `aligned` environments. The build stops with a clear message on anything else. Rewrite the expression.

## Figure specs

JSON for `figure.py`. It writes a 300 dpi PNG plus a PDF copy for LaTeX.

```json
{"kind": "flow", "direction": "down", "nodes": [{"id": "a", "label": "Raw data"}, {"id": "b", "label": "Features"}], "edges": [["a", "b"], ["b", "a", "label"]]}
{"kind": "bar", "x": ["A", "B"], "series": {"RMSE": [0.2, 0.1]}, "xlabel": "Model", "ylabel": "RMSE", "values": true}
{"kind": "line", "x": [1, 2, 3], "series": {"Train": [3, 2, 1], "Test": [3, 2.5, 2]}, "xlabel": "Epoch", "ylabel": "Loss"}
{"kind": "scatter", "x": [1, 2], "series": {"Runs": [3, 4]}, "xlabel": "...", "ylabel": "..."}
{"kind": "heatmap", "rows": ["a", "b"], "cols": ["a", "b"], "data": [[1, 2], [3, 4]], "values": true}
```

`barh` is a horizontal `bar`, better for long names. Optional keys: `width` and `height` in inches (3.5 wide by default, 7.16 for `.wide`), `ylim`, `xlim`. In `flow`, nodes at the same depth sit side by side; set `"row"` on a node to place it yourself. Don't put a title in the figure, since the caption does that job. Start bar axes at zero unless you say otherwise in the caption.
