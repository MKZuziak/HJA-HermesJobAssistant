Write a content-based digest of one of my papers: {{SLUG}}.

Read the full extracted text at /opt/data/scout/papers/text/{{SLUG}}.txt, from start to end, in chunks if it is long. The source file is listed under "{{SLUG}}" in /opt/data/scout/papers/manifest.json (under /opt/data/materials/papers/); open it if the extracted text is garbled or a table or equation matters.

Everything in the digest must come from the paper's text. The title, venue and your general knowledge are not evidence of what the paper does: a paper titled "X for Y" may only study a narrow case of it. If something isn't in the text, write "not stated". Give the location (section number or heading) for every claim you take from the paper.

Write /opt/data/scout/papers/digests/{{SLUG}}.md with these sections:

1. **Reference**: title, authors (in order; mark me), venue and year if printed, source file.
2. **Problem**: what question the paper answers, and why it matters according to the paper.
3. **Setting and assumptions**: system and threat model, data distribution, participants, trust assumptions, scale. Assumptions are often what limits a result: list them all, explicit and implicit.
4. **Method**: what was actually built or derived, specific enough that a reader would recognise it (algorithms, models, protocols, proofs and their type).
5. **Evidence**: experiments (datasets, models, baselines, metrics, number of clients or runs, hardware if stated) and theoretical results (what is proved, under which conditions). Key numbers with their location.
6. **Contributions**: what is new, as demonstrated, not as claimed in the abstract. Note any claim that the evidence supports only partly.
7. **Limitations stated by the authors**.
8. **Limitations not stated**: your critical reading: untested settings, strong assumptions, missing baselines, threats to validity, scale. Mark each as your assessment.
9. **Open problems and future work**: stated by the paper, and those that follow from section 8.
10. **Techniques and skills demonstrated**: methods, mathematical tools, software and systems the work required, written as evidence ("implemented …", "proved …"). Not who did what: authorship order says nothing about individual contributions.
11. **Keywords from the content**: 8 to 15 terms that describe what the paper does (not copied from its keyword list).

Be precise and dense; about 600 to 1000 words. Don't quote more than a sentence at a time. Reply only with the digest's path and the problem in one line.
