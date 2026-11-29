Create (or, if it already exists, replace) a skill named scout-profile in the category hja, built from the files in /opt/data/materials. Read every file there.

The skill must contain these sections:

1. Who I am: current and past positions, PhD, selected output, citizenship and languages, taken from criteria.md and my CV.
2. Eligibility facts: anything that decides whether I can apply (citizenship, years since PhD, languages).
3. Topics, roles and location priority: copied from criteria.md.
4. Hard exclusions: copied exactly from criteria.md.
5. Scoring rubric and thresholds: copied exactly from criteria.md, including every weight and threshold.
6. CV summary: at most 15 lines, preferring a .tex CV over a .pdf when both exist.
7. Writing style: one line only: "Follow the my-voice skill for anything written in my name; if it doesn't exist yet, write plainly, open with the specific research overlap, at most 400 words." (my-voice is built separately from my writing samples with `make voice`.)
8. Cover-letter content rules: open with the specific overlap between my work and the role; never restate the CV line by line; at most 400 words unless the call asks otherwise; no generic praise of the institution.

Do not include the source lists (sources.md, calls.md in /opt/data/scout/): the scheduled jobs read them separately.
When done, reply with the skill's path and a 5-line summary of the rubric and exclusions.
