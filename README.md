# Agentic Engineering Workflow

[![CI](https://github.com/DzejlanRedzepefendic/agentic-engineering-workflow/actions/workflows/ci.yml/badge.svg)](https://github.com/DzejlanRedzepefendic/agentic-engineering-workflow/actions/workflows/ci.yml)

I build software with AI agents every day. This repo shows how: the process, the rules that keep it honest, and a Claude Code plugin that packages both for Python projects.

I treat agent output like a pull request from another engineer. It gets read, tested and questioned before it ships, and I answer for the result.

## How I work

```mermaid
flowchart LR
    A[Plan] --> B[Approve]
    B --> C[Build in parallel]
    C --> D[Review]
    D --> E[Verify]
    E --> F[Pull request]
    D -- confirmed findings --> C
    F -- review comments --> C
    F -. corrections become rules .-> A
```

**1. Plan before code.** Agents read the codebase and trace the call path, and the plan cites the files it relies on. I decide the architecture at this point, because changing a plan is cheaper than changing a diff.

**2. Run independent work in parallel.** Each writing agent gets its own git worktree, its own files and a brief with a check that proves the task is done. Shared types are committed first, so agents build on the same contract. Work that touches the same files stays in one session.

**3. Give context on purpose.** Project conventions live in `CLAUDE.md`, procedures live in skills, and anything a machine can check becomes a lint rule, a test or a hook. When I correct an agent twice, the correction becomes a rule.

**4. Review in separate passes.** One reviewer looks for wrong results, one for security and data problems, one for broken contracts and weak tests. Then a fresh agent, which has not seen their reasoning, tries to prove each finding wrong. What survives is worth reading.

**5. Ask for evidence.** "Done" means a command ran after the last edit and I can see its output. For a bug, the new test has to fail without the fix. What was not checked gets listed as not checked.

**6. Keep the decisions.** Architecture, scope, dependencies, merges and anything visible to users are mine. Agents propose and I choose.

## Lessons that became rules

| What happened | The rule now |
| --- | --- |
| An agent that was asked to resolve a merge conflict also rewrote a failing CI workflow next to it. | Fix what was asked and report the rest. (`pr-feedback`, `refactor`) |
| A test run was green because a broken setup had silently dropped some of the tests. | Compare the number of collected tests, not only pass or fail. (`write-tests`, `verify`) |
| Agents reported fixes as working before anything had run. | Every claim needs output from a command. (`verify`) |
| Code comments named a ticket and left out the reason. | Comments and commits give the reason. Git history already leads to the ticket. (`commit`) |

## The plugin

`pyflow` is that workflow as skills, agents and hooks for Python.

```text
/plugin install pyflow --marketplace DzejlanRedzepefendic/agentic-engineering-workflow
```

Claude starts a skill when the task matches it. You can also call one by name:

```text
/pyflow:plan add rate limiting to the public API
/pyflow:review https://github.com/<owner>/<repo>/pull/42
/pyflow:debug the nightly import hangs after about 10,000 rows
```

### Skills

| Skill | What it does |
| --- | --- |
| [`plan`](skills/plan/SKILL.md) | Reads the code, attacks the approach, writes steps that each have a check |
| [`parallel`](skills/parallel/SKILL.md) | Splits work by file ownership, runs agents in worktrees, merges one at a time |
| [`write-tests`](skills/write-tests/SKILL.md) | Writes pytest tests that are proven to fail when the behavior breaks |
| [`fix-checks`](skills/fix-checks/SKILL.md) | Fixes ruff, pyright, mypy, import and install errors at the cause |
| [`fix-tests`](skills/fix-tests/SKILL.md) | Fixes failing and flaky tests without weakening them |
| [`debug`](skills/debug/SKILL.md) | Goes from a symptom to a proven root cause before it changes code |
| [`refactor`](skills/refactor/SKILL.md) | Simplifies code against a green baseline, with the same behavior |
| [`review`](skills/review/SKILL.md) | Reviews a branch or pull request and verifies each finding |
| [`pr-feedback`](skills/pr-feedback/SKILL.md) | Checks each review comment, then fixes it or answers with a reason |
| [`verify`](skills/verify/SKILL.md) | Collects evidence before anything is called done |
| [`commit`](skills/commit/SKILL.md) | Splits changes by purpose and writes messages that explain why |
| [`project-rules`](skills/project-rules/SKILL.md) | Turns corrections into a check, a `CLAUDE.md` rule or a skill |

### Agents

All three only report. The main session makes the edits, so every change has one owner.

| Agent | What it does |
| --- | --- |
| [`python-reviewer`](agents/python-reviewer.md) | Reviews a diff for one concern |
| [`finding-verifier`](agents/finding-verifier.md) | Tries to disprove review findings |
| [`test-runner`](agents/test-runner.md) | Runs a suite and returns only the failures |

### Hooks

| Hook | What it does |
| --- | --- |
| [`guard.py`](hooks/guard.py) | Blocks force pushes to `main`, `--no-verify`, staged secrets and changes to the system Python. Asks before `git reset --hard` and `git clean -f` |
| [`ruff_on_edit.py`](hooks/ruff_on_edit.py) | Formats and lints each edited Python file, in projects that configure ruff |

The guard catches honest mistakes. It is not a security boundary.

The hooks need `python3` 3.9 or newer on macOS or Linux and have no other dependencies. `ruff_on_edit.py` does nothing when ruff is not installed.

## Does it work?

[`evals/`](evals/README.md) holds small repos with known problems. Claude gets one plain request that names no skill, with and without the plugin.

| Case | With `pyflow` | Without |
| --- | --- | --- |
| Review finds three bugs and leaves a safe line alone | 5 of 5 runs | 5 of 5 runs |
| Failing tests are fixed at the cause, assertions unchanged | 2 of 2 | 2 of 2 |
| Mixed changes become two commits, the secret stays out | 2 of 2 | 2 of 2 |

Measured with Claude Sonnet on 25 December 2026. The right skill started by itself in all nine plugin runs.

These repos are small, and Claude handles them just as well without the plugin. The plugin's review also cost more ($0.14 against $0.05), because a second agent checks the findings. So the evals show that the skills start when they should and do no harm. They do not show a gain in quality, and I would need larger and messier changes to measure one.

The hooks have ordinary tests. I also broke the hook code in 24 places on purpose, and the tests caught every one.

## Development

```bash
git clone https://github.com/DzejlanRedzepefendic/agentic-engineering-workflow ~/projects/agentic-engineering-workflow
cd ~/projects/agentic-engineering-workflow
uv sync
uv run pytest
claude --plugin-dir .
```

[`CLAUDE.md`](CLAUDE.md) has the full list of checks and the rules for changing this repo. Agents that work on it read the same file.

I built this repo the way it describes, with Claude Code. Commits that an agent helped write say so.

## License

[MIT](LICENSE)
