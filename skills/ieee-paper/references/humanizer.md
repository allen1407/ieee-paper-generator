# Humanizer

Read before drafting, then apply to the full draft. The aim is prose that reads as if a careful researcher who did the work wrote it: specific, varied and plain. This is an editing standard, not a way to hide AI use, and the disclosure stays in the paper. No edit can promise a particular detector score, so never chase one by adding errors, odd synonyms or hidden characters. Those make a paper worse and can count as misconduct.

## Never change

Numbers, units, citations, equations, symbols, cross-references, technical terms, and the strength of a claim. "May reduce" must not become "reduces". Keep one name for one thing: swapping "model", "framework" and "system" for variety confuses readers.

## Pass 1: Substance

Generic text is the clearest sign of machine writing, and rewording does not fix it. For each paragraph ask: could this appear unchanged in another paper on the topic? If so, add the detail that ties it to this work (the dataset, the failure case, the actual parameter, the reason for the choice), or delete it.

- Before: "Data preprocessing plays a crucial role in ensuring robust model performance."
- After: "We dropped 212 rows with no price, because the loss is undefined for them."

Use only details that are in the evidence.

## Pass 2: Structure

- Vary paragraph length and shape. Not every paragraph needs a topic sentence, three supports and a summary.
- Cut last sentences that only restate the paragraph.
- Lists of exactly three, over and over, read as a template. Use as many items as there are.
- Turn bullets into prose unless the items are truly parallel. Contributions may stay a list.
- Cut signposting such as "This section discusses...". One roadmap sentence at the end of the introduction is enough, and optional.

## Pass 3: Sentences

- Mix lengths. Follow a long sentence with a short one where the point deserves it.
- Prefer verbs to nouns made from verbs: "we evaluated", not "an evaluation was performed".
- Use "we" for decisions the authors made. Passive is fine when the actor doesn't matter.
- Avoid the "not only X but also Y" and "It is not X, it is Y" patterns.
- Cut trailing "-ing" clauses that add vague importance: ", highlighting the need for...", ", ensuring robust...".
- Don't start sentence after sentence with "Moreover", "Furthermore" or "Additionally". If the logic is clear, no connector is needed.
- Em dashes: at most a couple in the whole paper.

## Pass 4: Words

| Replace | With |
|---|---|
| utilize, leverage | use |
| delve into, explore | study, examine, or the actual action |
| crucial, pivotal, paramount | say why it matters, or cut |
| robust, seamless, cutting-edge, state-of-the-art | the measured property, or cut |
| a myriad of, a plethora of | many, or the number |
| in order to | to |
| due to the fact that | because |
| it is worth noting that | cut |
| in today's rapidly evolving landscape | cut |
| showcase, underscore | show |
| facilitate | help, allow |
| comprehensive | cut, or say what was covered |

Some of these have technical meanings ("robust statistics", "statistical significance"). Keep those.

## Pass 5: Read as a reviewer

Read start to finish. Every claim needs a number, a citation or a hedge. Fix places where the tone shifts between sections. The text should be formal but direct: no contractions, slang, rhetorical questions or sales language.
