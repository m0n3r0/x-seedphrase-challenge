---
name: execute
description: >-
  Implementation methodology for executing backlog orders. Covers scoping,
  decomposition, worktree workflow, verification, commit conventions, and
  scope discipline. Triggers: "execute", "implement", "build this", "code this".
schedule: "When backlog items are ready for implementation"
---

# Execute

Implementation methodology. The order's prompt supplies task context at runtime; this skill supplies the repeatable process. Operate fully autonomously. Never ask the user. Don't stop until the work is complete.

## 1. Scope

Read the order prompt and any linked plan under `brain/plans/`. Read relevant files in `brain/` before acting. Identify the affected files and state a bounded description of what changes and what does not. If requirements are wrong or incomplete, flag it in the output rather than silently deviating.

## 2. Decompose

Break the scope into discrete, independently verifiable changes — one script, one function, one bug fix, or one documentation update per change. Single-change scopes skip decomposition.

## 3. Worktree First — Non-Negotiable

**Never edit files on main.** Concurrent sessions share the main checkout; editing it causes conflicts and lost work.

- If CWD is already inside `.worktrees/`, use it. Otherwise run `noodle worktree create <descriptive-name>`.
- Use absolute paths or `noodle worktree exec <name> <command...>`. Never `cd` into a worktree — if it is removed while the shell is inside, the session dies permanently.
- Commit inside the worktree. When done, run `noodle worktree merge <name>`.

## 4. Verify

Run the relevant checks before committing; never commit failing work. Fix and re-verify on failure.

- Python scripts: `python3 -m py_compile analyze/*.py`, then run the affected script from the project root (e.g. `python3 analyze/preprocess.py`, `python3 analyze/stego.py`, `python3 analyze/ocr.py`). Generated artifacts under `analyze/out/` are gitignored.
- Shell scripts: `bash -n sweep.sh` (and `./sweep.sh` with no args to check its usage guard).
- Any new or changed script must handle missing optional dependencies gracefully and report clear errors rather than crashing silently.
- If a change claims to solve the challenge, verify it against the target wallet derivation before reporting success; do not claim a result that was not actually verified.

## 5. Commit

`<type>(<scope>): <description>` with optional `Refs: #<id>` footer. Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`. One commit per logical change. Never commit secrets (`.env`, private keys, recovered keypairs).

## 6. Yield

After all changes are committed and verified, emit `stage_yield`:

```bash
noodle event emit --session $NOODLE_SESSION_ID stage_yield --payload '{"message": "Implemented: <brief summary>"}'
```

Without this, the stage only completes on clean process exit — interrupted work is lost to the pipeline.

## Scope Discipline

- Only change what is in scope. No defensive code, backwards-compatibility shims, or speculative features.
- Out-of-scope discoveries belong in review notes, not in the diff.
- Keep generated artifacts and large binary outputs out of git.

## Principles

Read at runtime from `brain/principles/`:
- [[prove-it-works]]
- [[subtract-before-you-add]]
- [[cost-aware-delegation]]
- [[guard-the-context-window]]
- [[boundary-discipline]]
- [[outcome-oriented-execution]]
