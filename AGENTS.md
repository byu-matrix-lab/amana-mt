# Instructions for coding agents

- Follow BYU_ORC_AGENTS.md (cluster rules). Never use /tmp; scratch goes under ~/nobackup/archive/<project>/scratch_<task>/.
- This repo reproduces the published AmanaMT paper (WMT 2026) and its corrected v2. Do not restructure the code:
  changes would break reproduction of the published numbers. Code-layout exceptions are in repokit.toml.
- Current state for AmanaMT and its v2 lives in the sibling repo: ../amana-mt-plus-plus/notes/HANDOFF.md. This repo's log: notes/research_log.md.
- Every bug fix gets a regression test. Run `pytest` before committing; run `~/tools/repokit/bin/repokit check .` before ending a session.
- Paper numbers come from the SSOT stats JSON via generated macros, never hand-typed.
- Keep notes/research_log.md (and the sibling HANDOFF) up to date.
- Commit and push; no AI attribution in commits.
