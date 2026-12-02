Create (or, if it already exists, replace) a skill named research-framework in the category hja: the stable core of my research programme, distilled from my proposals, so every new proposal starts from it instead of from a blank page.

Inputs:
- My proposals and research statements: /opt/data/materials/proposals/ (all files, including PDFs and Word files; ignore README.md). Newer documents outweigh older ones where they disagree.
- If it exists, the research-knowledge skill and the paper digests in /opt/data/scout/papers/digests/: what my papers actually show. Build the research lines and the track record from them (content, not titles).
- My CV in /opt/data/materials/ (the only source of facts about my publications, positions, grants and skills) and the scout-profile skill.
- If they exist: /opt/data/scout/radar/digests/ (latest 4) and /opt/data/scout/radar/labs.md, for how the field is moving.
- If the skill already exists: keep its "User notes" and "Lessons from evaluations" sections exactly as they are.

If /opt/data/materials/proposals/ has no documents, stop and reply only: "No proposals found: put them in ~/scout/materials/proposals/ and run make framework again."

The skill must have this frontmatter: name research-framework, a one-line description, version, author "Hermes Job Assistant", license MIT, metadata.hermes.tags [Research, Proposals, Grants, Fellowships], related_skills [proposal-writer, my-voice, scout-profile, strategist]. Then these sections:

1. **When to Use**: whenever you write or assess anything about my research: proposals, research statements, fit analyses, cover letters' research paragraphs, interview preparation.
2. **Programme in one paragraph**: the problem I work on, why it matters, my angle on it.
3. **Core thesis and research questions**: the central claim, and 3 to 5 research questions in their strongest current form.
4. **Research lines**: for each line (typically 2 to 4): objective, methods, what I have already shown (cite the CV entries), what is next, and which other lines it depends on. These are the building blocks of work packages.
5. **Track record to cite**: the papers, results, code, datasets and collaborations from my CV that support each line, mapped to the line.
6. **Positioning**: the neighbouring approaches and groups (named only if they appear in my documents or the radar), and what differs in mine. Mark anything you inferred as "inferred".
7. **Impact pathways**: scientific, societal, policy, industrial, as I have argued them; reusable for "impact" sections.
8. **Five-year agenda**: where the programme goes next, as described in the proposals.
9. **Adaptable framings**: how the same programme reads with different emphasis (for example methodological, applied, interdisciplinary, policy-facing), each with the research lines it foregrounds.
10. **Weak points**: gaps a reviewer could attack (missing preliminary results, thin track record in a line, unclear feasibility, missing collaborators or infrastructure), each with what would fix it. Be candid.
11. **Consistency rules**: terms I use and their definitions, numbers and claims that must stay identical across proposals, claims I must never make (nothing beyond the CV and these documents).
12. **Lessons from evaluations**: reviewer feedback and outcomes, newest first. Start empty if none exist.
13. **User notes**: corrections I give you later ("framework: …"), newest first. Start empty if none exist.

Don't copy paragraphs from my proposals into the skill; summarise them. When done, reply with the skill's path, the programme paragraph, and the three weakest points.
