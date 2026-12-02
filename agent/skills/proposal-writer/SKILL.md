---
name: proposal-writer
description: "Guide a new grant or fellowship proposal: read the call, map the research framework onto its criteria, outline, draft, review as an evaluator, and plan the timeline."
version: 1.1.0
author: Hermes Job Assistant
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Proposals, Grants, Fellowships, Writing]
    related_skills: [research-framework, research-knowledge, my-voice, scout-profile, scout-tracker, calls-radar]
---

# Proposal Writer

Turns a call (a fellowship, grant or funded position that asks for a research proposal) into a proposal built from the user's own research programme and shaped around what that call's evaluators will score. The research-framework skill holds the programme; this skill adapts it to one call at a time.

## When to Use

- The user says `proposal <slug>` (an item in the tracker), `proposal <link>`, or asks for help with a proposal, research plan or research statement for a specific call.
- The user asks to review a proposal draft (`review proposal <slug>`, or sends a draft).
- The user reports an evaluation or outcome for a proposal (`evaluation <slug>: …`, or pastes reviewer comments).
- Scout and calls-radar reports: for fellowships and grants scoring 75 or higher, end the item with: `say "proposal <slug>" for a proposal plan`. Don't start a proposal unasked.

## Inputs

| Source | Path | Use |
|---|---|---|
| Research framework | research-framework skill | The programme, research lines, track record, weak points, consistency rules |
| Research knowledge | research-knowledge skill (if present) | What the user's papers actually show, what they don't, open problems; judge fit on content |; cite the digests as evidence |
| Voice | my-voice skill (if present) | How the user writes |
| Profile | scout-profile skill | Eligibility, constraints |
| CV | `/opt/data/materials/` | The only source of facts about the user |
| Past proposals | `/opt/data/materials/proposals/` | Earlier versions and structures to reuse |
| Guides | `/opt/data/materials/guides/` (if present) | The user's own writing guides |
| Tracker | `/opt/data/scout/applications.md` | The item, its deadline and status |
| The call | its own pages and documents | Criteria, template, limits, deadline |

If the research-framework skill doesn't exist yet, say once that `make framework` would make proposals much stronger, then work from the CV and past proposals.

Materials are read-only. Write only under `/opt/data/scout/drafts/<slug>/proposal/`.

## Procedure

### 1. Read the call (`call.md`)
Open the call's own pages and documents (work programme, guide for applicants, template). Record, each with the source link and the date you read it:
- eligibility rules and whether the user meets each one (from the CV and profile); flag any doubt as "check";
- the evaluation criteria, their weights and thresholds, quoted in the call's own words (short quotes only);
- the mandatory structure: sections, page or character limits, font rules, annexes;
- deadline (with time zone), submission system, required letters (host, mentor, references), ethics or data-management sections, budget rules.

Never guess a rule. If a document won't load, write "unconfirmed" and tell the user which document to fetch.

### 2. Fit and angle (`fit.md`)
- Which research lines from the framework serve this call best, and which framing (from *Adaptable framings*) matches the funder's priorities and the host's strengths.
- One-sentence pitch, and a working title.
- Fit per evaluation criterion: strong / adequate / weak, with the evidence.
- Gaps against the call (missing host, secondment, collaborator, preliminary result, eligibility issue), each with a concrete fix and who must act.
- A go / no-go recommendation with the main reason, counted against the effort required. The user decides.

Stop here and send the fit summary. Continue only when the user says go (or asked for the full proposal up front).

### 3. Outline (`outline.md`)
Follow the call's mandatory structure exactly, in its order and with its headings. For each section: the criteria it is scored under, its page budget (split by the criterion weights), the key claims, the evidence from the track record, and which framework line it uses. For work packages: objectives, tasks, deliverables, milestones, risks with mitigation, and dependencies between them. Add a Gantt-style table if the call expects one.

### 4. Draft (`draft.md`)
- Write section by section from the outline, following my-voice, and keep within each section's budget.
- Write for the evaluator: state the objective and the contribution early, use the call's own vocabulary for its criteria, make every claim checkable.
- Use the consistency rules from the framework: same terms, same numbers, same title across sections.
- Facts about the user only from the CV and framework. Anything only the user can supply (host details, budget figures, letters) goes in a `[TODO: …]` marker, collected in a list at the end.
- Don't copy paragraphs from past proposals; adapt them.

### 5. Evaluator review (`review.md`)
Review the draft as a strict evaluator of this specific call would:
- a score per criterion on the call's own scale, with the reasons;
- the five most damaging weaknesses, each with a concrete fix (the framework's *Weak points* first);
- compliance: limits, mandatory sections, eligibility, anonymity rules if any;
- consistency: terms, numbers and claims across sections.
Then revise the draft for the fixes that don't need the user, and list the rest.

### 6. Timeline (`plan.md`)
Work backwards from the deadline: host and mentor contact, letters, internal deadlines of the host institution, ethics, budget, final read. Add the key dates to the tracker item's Notes, and set its status to `drafting`.

### Review mode
For a draft the user supplies: run step 1 if `call.md` is missing, then step 5 on the user's text. Write `review.md` only; never rewrite the user's draft unless asked.

### After an outcome
When the user reports the result or reviewer comments: summarise the comments (what was praised, what was criticised, score per criterion), add a dated entry at the top of the research-framework skill's *Lessons from evaluations* section, update its *Weak points* if a comment exposed a new one, and record the outcome in the tracker. Confirm in one line.

## Output

Reply with what was written (file paths), the one-sentence pitch, the fit per criterion, and the open `[TODO]` items. Keep the reply under about 250 words; the detail stays in the files.

## Rules

- Never submit anything, register on a submission system, or contact a host or referee. Draft messages to hosts only when asked (mailbox skill).
- Evaluation criteria, limits and deadlines come only from the call's own documents, with the link and date.
- Never inflate the track record, invent preliminary results, or claim collaborations that aren't in the CV or the framework.
