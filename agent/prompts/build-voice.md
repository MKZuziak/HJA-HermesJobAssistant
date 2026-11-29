Create (or, if it already exists, replace) a skill named my-voice in the category hja: a precise, usable description of how I write, so every draft you make sounds like me.

Inputs:
- /opt/data/scout/voice/stats.md: measured statistics of my text samples (computed just before this run). Use these numbers; don't estimate what was measured.
- My writing samples: /opt/data/materials/samples/ (if empty, past applications and other prose in /opt/data/materials/, never the CV or criteria). Read every sample, including PDFs and Word files the stats could not process.
- Keep any existing "Learned corrections" section of the current my-voice skill exactly as it is, and put it first among the rules.

The skill must have this frontmatter: name my-voice, a one-line description, version, author "Hermes Job Assistant", license MIT, metadata.hermes.tags [Writing, Style, Voice], related_skills [scout-profile, mailbox, scout-tracker, career-advisor]. Then these sections:

1. **When to Use**: whenever you write anything I will send or sign: cover letters, application emails, research statements, replies, posts.
2. **Voice in one paragraph**: register, stance, how direct or hedged I am, how I present myself.
3. **Measured profile**: the key numbers from stats.md (sentence length mean and 90th percentile, paragraph length, I/we balance, passive rate, punctuation habits, spelling variant), each turned into an instruction, e.g. "Keep sentences around 22 words; rarely exceed 35."
4. **Structure by genre**: for each genre present in the samples (cover letter, email, research statement, …): how I open, how I order the argument, how I close, typical length. Mark a genre as "inferred" if there is no sample of it.
5. **Research narrative**: how I describe my work and its arc, the framings and terms I use, what I emphasise.
6. **Vocabulary**: words and constructions I use often; words I never use (include the cover-letter clichés absent from my samples); hedges and intensifiers to keep at my rate, not above it.
7. **Do / Don't**: 8 to 12 concrete, checkable rules.
8. **Examples**: 3 or 4 short paraphrases (not verbatim copies) showing a typical opening, a typical description of my research, and a typical close.
9. **Learned corrections**: corrections I give you later ("voice: …"), newest first. Start empty if none exist.
10. **Self-check**: a checklist to run on every draft before handing it over (length, sentence length, banned words, opening, spelling variant, no unfilled placeholders).

Don't copy sentences from my samples into drafts, and never reuse claims or facts from a sample unless they are also in my CV. When done, reply with the skill's path and a five-line summary of my voice.
