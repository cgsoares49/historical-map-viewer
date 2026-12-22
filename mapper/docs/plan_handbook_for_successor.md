# Handbook for a successor (draft plan)

## Reader
- Programmer from an earlier era, not current on today's languages and tools.
- History enthusiast, ideally inside an organization like WHE.
- Cannot ask you what you meant, and cannot read my private memory notes.

## Principles
- Plain language; every rule comes with its reason.
- Explain the old formats (PAR, POL, CST, CIT) like a spec, not like trivia.
- Show one real worked example per step, from an actual year.
- Every tool gets a README: what it does, inputs, outputs, how to check it.
- Judgment stays human: the handbook says where the expert decides.

## Parts
1. Start here: what the project is, what exists, what a first week looks like.
2. The data model: tiles, PAR/POL/CST/CIT, dates, colors, the sheets, draw order.
3. The pipeline: research, draft, apply, verify, rebuild, deploy.
4. The conventions with reasons: .5 dates, carve not overlay, transients last, and more.
5. Research sources: which to trust, how to read them, how to settle conflicts.
6. Working with an AI assistant: starting a session, what to hand over, failure modes.
7. Tools catalog: every script, one paragraph each, grouped by job.
8. Maintenance: backups, the overnight script, deploy traps, what breaks over time.
9. Honest limits: hardcoded paths, data outside the repo, the API key, licenses.

## Build order (useful early)
- Layer 1: Start here + conventions with reasons. About one session.
- Layer 2: Pipeline walkthrough built from the -232 packages. One or two sessions.
- Layer 3: Data model and tools catalog, largely mined from existing code and notes.
- Layer 4: Research sources, AI-assistant guide, maintenance, limits.
- Update it as we work, one small addition per session, so it never goes stale.

## Where it lives
- A docs folder in the repo (Markdown), so it travels with the code.
- Optionally one HTML page for browsing and printing.
- My memory notes remain private; nothing in the handbook depends on them.

## Risks and checks
- Secrets: scrub the WHE key and any machine paths from anything published.
- Licenses: Cliopatria needs CC BY credit; Histodome and Linn frames likely not redistributable.
- Accuracy: you review each layer; I mark anything I inferred rather than verified.
- Test: ask a fresh session, with no memory, to follow Layer 1 and report gaps.

## Open questions for you
- Public or private repo for the handbook? Who else should see drafts?
- Should the handbook name you and the project history, or stay anonymous?
- Is there a WHE contact (Jan?) who should shape the hand-off needs?
