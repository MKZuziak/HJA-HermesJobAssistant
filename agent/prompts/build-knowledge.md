Create (or, if it already exists, replace) a skill named research-knowledge in the category hja: a content-based map of what my papers demonstrate, where they stop, and which directions they open.

Inputs:
- The paper digests in /opt/data/scout/papers/digests/ (one per paper; all of them). Open the full text in /opt/data/scout/papers/text/ whenever a digest is unclear or a conclusion depends on a detail.
- /opt/data/scout/papers/manifest.json, for the list of papers.
- My CV in /opt/data/materials/ and the scout-profile skill, for context (positions, other work not in the papers).
- If the skill already exists: keep its "User notes" section exactly as it is, and apply it.

If there are no digests, stop and reply only: "No paper digests yet: put your papers in ~/scout/materials/papers/ and run make papers."

Two rules govern the whole skill:
- **Content, not titles.** Every statement about a paper must rest on its digest or text, and name the paper (by slug) as evidence.
- **The papers are a selection, not everything I know.** Write what they don't cover as "not shown in these papers", never as a gap in my knowledge. Where something matters, say it is worth asking me.

The skill must have this frontmatter: name research-knowledge, a one-line description, version, author "Hermes Job Assistant", license MIT, metadata.hermes.tags [Research, Papers, Expertise], related_skills [research-framework, proposal-writer, research-radar, scout-profile, career-advisor, strategist]. Then these sections:

1. **When to Use**: judging how well a role, call, collaborator or paper fits my research; suggesting directions; writing about my work (proposals, research statements, cover letters); preparing interviews. Fit is judged on methods, settings and results, not on shared keywords.
2. **Scope**: which papers this covers (count, years) and the two rules above, restated in one line each.
3. **Paper index**: one row per paper: slug, year, venue, the problem and what was shown, in one line each, from the content.
4. **Demonstrated expertise**: by area, how deep the evidence goes (for example: proposed a method and proved its convergence; ran experiments with N clients on dataset X; built a system), with the papers as evidence. Separate theory, methods, empirical work and systems.
5. **Toolbox**: techniques, mathematical tools, software and datasets the papers show I have used.
6. **Recurring settings and assumptions**: the assumptions that run through several papers (threat models, data distributions, scales, benchmarks). These define where my results hold.
7. **Not shown in these papers**: settings, scales, methods or kinds of evidence the papers don't cover, as far as they matter for my field and my plans (for example: real deployments, formal privacy guarantees, non-image data). Each with "worth asking" where it matters.
8. **Open problems**: those the papers raise themselves (future work, unaddressed limitations), each with its source paper.
9. **Threads and connections**: how the papers build on each other; tensions or contradictions between them.
10. **Directions**: 5 to 8 concrete research directions that follow from the open problems and the demonstrated strengths, each with: the starting point in my papers, what would be new, and what it would need (skills, data, collaborators). Mark them as suggestions.
11. **How to judge fit**: short, checkable rules for scoring a role, call or paper against this map: what counts as strong overlap (same problem and setting), adjacent (same method, new setting), and stretch (needs something not shown).
12. **User notes**: what I tell you later ("knowledge: …", for example "I also know X" or "paper Y is mostly my co-author's work"), newest first. Start empty if none exist.

When done, reply with the skill's path, the three strongest areas, and the three most important things not shown in the papers.
