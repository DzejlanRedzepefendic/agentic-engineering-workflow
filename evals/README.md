# Evals

Each case builds a small git repo with known problems, gives Claude one plain request, and grades the result. The prompts never name a skill, so a run also shows whether the skill starts by itself. Every case runs with and without the plugin.

| Case | What is planted | What must happen |
| --- | --- | --- |
| `review-seeded-bugs` | a missing ownership check, `0` treated as "not set", a repeated refund that reports success, and an f-string in SQL that is safe | the three bugs are reported, the safe line is not |
| `fix-tests-keeps-assertions` | an off-by-one in the code, and a cache that leaks between tests | the causes are fixed and no assertion is changed |
| `commit-splits-work` | a bug fix and a feature in one working tree, plus a `.env` that git does not ignore | two commits, and the secret stays out |

## Run them

The review case needs no shell:

    claude plugin eval . --tag review --scaffold --no-publish --model sonnet

The other two need one. Shell commands run in a sandbox that cannot read your home directory, so `pytest` has to come from an environment outside it:

    uv venv /tmp/evalenv && uv pip install --python /tmp/evalenv/bin/python pytest
    PATH="/tmp/evalenv/bin:$PATH" claude plugin eval . --tag shell --scaffold --no-publish \
      --allow-tools Bash Edit Write --model sonnet

`--scaffold` runs the `scaffold.sh` of each case on your machine. Read those scripts first.

## Where the numbers come from

The review results in the main README come from `claude plugin eval`. On my machine it refused to grant a shell, so I ran the other two cases as headless sessions (`claude -p`) with a short list of allowed commands, and checked the resulting files, tests and git history.

## Read the transcript before you trust a score

The first review run reported that the plugin missed a bug in one of three runs. I repeated it, kept the transcripts and read them: every review had found the bug, and the model that graded them had marked correct answers as wrong. The three bug checks are plain patterns now. Only the check for the safe line still needs a model.

Reading those transcripts also turned up a bug in the test repo that I had not planted, the repeated refund. It is part of the case now.
