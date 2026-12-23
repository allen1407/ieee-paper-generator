# IEEE format

The build script applies the layout. This file is for decisions the script can't make.

## Layout applied by the build

US Letter; margins 0.75 in top, 1 in bottom, 0.625 in sides; two 3.5 in columns with a 0.25 in gap; Times. Title 24 pt, body 10 pt, abstract 9 pt bold, captions and references 8 pt. LaTeX output uses the standard `IEEEtran` class.

## Content rules

- **Title:** specific, under about 15 words, no undefined abbreviations.
- **Abstract:** one paragraph, 150 to 250 words, with no citations, equations, footnotes or cross-references.
- **Index Terms:** 3 to 10, alphabetical.
- **Headings:** numbered by the build. Never type numbers yourself. A section has either no subsections or at least two.
- **Abbreviations:** define at first use in the abstract and again in the body.
- **Equations:** numbered; define every symbol near its first use.
- **Figures:** caption below. **Tables:** caption above. Refer to each in the text, before or near where it appears.
- **Units:** SI, with a leading zero (0.25, not .25) and a space between number and unit.
- **Citations:** bracketed numbers in order of first use, inside the sentence punctuation. Write "as shown in [3]", not "as shown in reference [3]".
- **Significant digits:** no more than the experiment supports, and consistent within a table.

## Page limits

There is no single IEEE limit. Many conferences allow around 6 pages, some allow 4, 8 or more, some exclude references, and some charge for extra pages. Journals and letters set their own. When the user names a venue, find its current author instructions, then pass the limit with `--limit`. If you can't confirm it, use 6 and say so in the report.

Double-blind venue: set `"anonymous": true` in the paper settings and remove self-identifying text and repository links.

Journal: set `"document_class": "journal"`. This affects the LaTeX output only; Word and browser-made PDF keep the conference layout, so prefer LaTeX for journals.

## AI disclosure

IEEE asks authors to disclose AI-generated content (text, figures, images, code) in the acknowledgments, naming the system, the sections that used it, and how far it was used. Write it truthfully for what happened. For a paper drafted by this skill:

> The authors used [system name] to draft the text of all sections, prepare the figures and assist with the literature search. The authors reviewed the content and take responsibility for it.

The second sentence is a commitment that only the user can make true, so tell them it is there. Some venues have stricter rules or bar AI-written text. Check when a venue is named, and tell the user before going further if it does. Do not remove the disclosure to make a paper look human-written; if the user asks for that, explain IEEE's rule and leave the choice of editing their own file to them.

AI systems are not listed as authors.

Sources to recheck, since policies change: conferences.ieeeauthorcenter.ieee.org and journals.ieeeauthorcenter.ieee.org.
