---
{
  "title": "A Small Paper for Testing the Build Scripts",
  "authors": [
    {"name": "Test Author", "affiliation": "Example Department", "organization": "Example University", "location": "Example City", "email": "author@example.edu"}
  ],
  "keywords": ["testing", "document generation", "templates"],
  "document_class": "conference"
}
---

## Abstract
This is sample text for contributors, not a research paper. It has text, an equation, a table and lists, so a change to the scripts can be checked in Word, PDF and LaTeX without running the whole skill.

## Introduction {#sec:intro}
This paragraph has *italic*, **bold** and `code` text, and inline math such as $x_i^2$. It points to @tab:sample, @eq:mean and @sec:list. The numbers are made up for layout testing.

$$ \bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i $$ {#eq:mean}

Table: Made-up values for layout testing {#tab:sample}

| Item | First | Second |
|---|---|---|
| Alpha | 1.25 | -0.50 |
| Beta | 2.75 | 0.10 |

## Lists and Subsections {#sec:list}

### Bullets

- The first point.
- The second point, long enough to wrap onto another line in a narrow column.

### Numbers

1. The first step.
2. The second step.

## Conclusion
If this page looks right in all three formats, the main layout still works.

## Acknowledgment
This is a layout test page for the ieee-paper-generator project.
