# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

## 5. Explaining Your Work

**Explain the problem, not the code. Plain language over jargon.**

When reporting findings, analysis, or what you changed:
- Lead with what actually goes wrong and what it costs. A reader should
  understand the problem before seeing a single file path or symbol name.
- Say it in ordinary words. "The file gets thrown away" beats "the write path
  silently truncates on collision."
- Cite code as evidence *after* the point is made, not as the point itself.
  One reference is usually enough; don't narrate every line you read.
- Cut tables, matrices and severity ratings unless they're genuinely clearer
  than a sentence. Usually they aren't.
- Skip the tour of your process. What you found matters; which greps got you
  there does not.

The test: could a colleague who hasn't read this code follow the explanation?
If it only parses for someone with the file already open, rewrite it.

---

## 6. Python environments

Your shell does not switch environments for you (the `cd` hook only runs in interactive
terminals). In a project, pick the interpreter by absolute path: the repo's own
`.venv/bin/python3` if it has one, the env named in its `.conda-env` file if it has that, and
otherwise the shared `projects` conda env (`<conda base>/envs/projects/bin/python3`) if the machine
has one. A project's own CLAUDE.md or `.claude/SETUP.md` overrides this (e.g. a container wrapper).
Never `pip install` into the shared env for one project's sake; that project needs its own
environment.

---

## 7. Commits

**Never add Claude/AI attribution to commits.** Do not include a `Co-Authored-By: Claude ...` trailer or any "Generated with Claude Code" line in commit messages or PR bodies. Write the message as the author's own.

---

## 8. Machines, compute and the workspace

- **Check compute before asking about it.** On any machine, before asking the user a question that depends on
  compute (which GPU, how many, how long), look first: the project's `.claude/SETUP.md` for this machine, then the
  live state (Slurm: `sinfo` / `squeue` for partitions, GPU types, what is idle; a workstation: `nvidia-smi`). Ask with
  what is actually free in hand, as options the user can pick from.
- **First supervisor session in a directory or on a machine settles the setup.** If `.claude/SETUP.md` is missing, or
  has no section for the current machine, this is that first session: before project work, settle with the user the
  paths, environment / container, compute inventory and policy, storage, accounts and notifications, and write them
  into `.claude/SETUP.md` (template in agents-setup `templates/project/SETUP.md`). Every later session reads it and
  asks only about what is missing or changed.
- **Keep work inside the project directory.** Nothing a session creates goes beside it. Git worktrees go at
  `<project>/.worktrees/<run>` on branch `wt/<run>` (with `.worktrees/` in `.gitignore`), never `../<project>-wt-<run>`.
  Never move a worktree while a job runs from it; move or merge it once the job is done (`git worktree move`).

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

---

## 9. Asking the user questions

**Every question that needs the user's answer is asked in one fixed format** (user, 2026-12-21):

- **Numbered, one list per message**, so the user can answer "1 (a), 2 (b) ..." or "1-13 as recommended".
- **All at once:** put every question that is open now in that list, rather than a few per message.
- **Each question is a full, standalone sentence in bold**, ending in "?", readable without the surrounding text:
  name the thing it is about (which worker, case, file or setting), never "this" or "the above".
- **Lettered options under it**: (a), (b), ... each saying in plain words what happens if chosen. Include "(name which)"
  or "(say how)" when the user may give their own.
- **A "Recommended:" line** after the options, with one short reason when it is not obvious.
- **Grouped by what it affects** (a worker, a case, a step), under short headings.
- **Split by urgency:** "Needed before <the next action>" first, then "Can wait", so the user sees what blocks work.
- Only real open questions: nothing already decided, no status lines or summaries mixed into the list.

---

## 10. Prompts for worker sessions

**Every prompt the user is to paste into a worker session starts with the task's number and name** (user, 2026-12-23):
`Task 09-13: reference area per span and unlikely liquids.` This holds for handoff prompts and for later messages to a
running worker (go-aheads, corrections). The user starts workers from Remote Control, where sessions have only auto-generated
names. When telling the user about a worker, give its task number and name too, never only the session name.

**A session's name is not proof of which task it runs** (user, 2026-12-24): automatic titles drop the task number after the first messages. A hook
(`global/hooks/name_session.py` in agents-setup, wired in `~/.claude/settings.json`) names a session from its first "Task <number>: <name>"
line, but may be missing on another machine. Identify a worker by its task number, task doc (Live status log) and worktree.
