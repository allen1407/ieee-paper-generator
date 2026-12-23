# Section guide

Rough shares for a 6-page paper of about 4,000 words, references included. Adjust to the material.

| Section | Share | Must answer |
|---|---|---|
| Abstract | 200 words | Problem, gap, what was done, main result with its number, what it means |
| Introduction | 15% | Why it matters, what is missing, what this paper contributes |
| Related Work | 15% | How others approached it, grouped by idea, and where this work differs |
| Method | 25% | What was built, in enough detail to repeat it |
| Experimental Setup | 10% | Data, splits, baselines, metrics, settings, hardware if known |
| Results and Discussion | 25% | What happened, why, and what it does not show |
| Conclusion | 5% | What we now know, limits, one or two concrete next steps |

## Notes

**Introduction.** Open with the specific problem, not the history of the field. End with 2 or 3 contributions, each of which a later section backs up.

**Related Work.** Compare approaches; don't write one sentence per paper in a row. Say what each group cannot do that matters here. Don't claim "no prior work" on the strength of a short search. Write "we found no..." if the search supports it.

**Method.** Take it from the code. Name the algorithm, inputs, outputs, key parameters and design choices, with reasons where the repo shows them. If the reason isn't recorded, state the choice without inventing a motive. Prefer an equation or diagram to a function-by-function tour. File and function names rarely belong in a paper.

**Setup.** State what is known: sample sizes, split, seeds, versions, search ranges. If something was not recorded, say so.

**Results.** Lead with the finding, then the number. Compare against a baseline when one exists. Report spread (folds, seeds) when available, and don't call a difference "significant" without a statistical test. Report results that went against the method too.

**Limitations.** Include them, here or in the discussion. One dataset, a single seed, leakage risk, a missing baseline: a reviewer will find these anyway.

**Conclusion.** Do not repeat the abstract. Claim nothing new.

## Other paper types

**System paper:** Introduction, Related Work, Requirements, Architecture, Implementation, Discussion, Conclusion. Discuss trade-offs instead of performance.

**Survey:** Introduction, Search Method (databases, queries, dates and selection as really done), a taxonomy with one section per theme, Comparison table, Open Problems, Conclusion. Don't claim a systematic review unless its protocol was followed.

**Proposal:** Introduction, Related Work, Proposed Method, Evaluation Plan, Expected Risks, Conclusion. Use future tense for anything not done.
