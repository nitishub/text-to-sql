# Text-to-SQL Agent

A text-to-SQL agent built with eval-driven development: every change is measured before it is kept.

**Question:** can a cheap model with a better agent get close to frontier-model accuracy at a fraction of the cost?

> **Status:** planning. No code or results yet.

## Approach

1. Build a single-prompt baseline and check that the scorer matches the official one.
2. Read the failures and group them by root cause.
3. Make one change at a time, and record whether it helped, including the failed ideas.
4. Compare the improved agent with a frontier model on the same questions, scorer and cost rules.

## Benchmark

[BIRD Mini-Dev](https://huggingface.co/datasets/birdsql/bird_mini_dev) on SQLite, October 2026 update: 500 questions across 11 databases. The data is licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and is not included in this repository.

- **Pinned revision:** `5b256b5a9c17478f06ed6912612e9a14d17065c8`
- **Split:** 150 questions for tuning and 350 held out for milestones.

## What gets measured

- **Execution accuracy:** do the query results match the correct ones?
- **Errors:** SQL errors, timeouts and queries that run but return wrong answers.
- **Efficiency:** tokens, cost per correct answer and p95 latency.
- **Regressions:** which questions each change fixed or broke.

## Planned tech stack

Python 3.12, uv, SQLite, sqlglot, LiteLLM, pytest, OpenTelemetry and Langfuse.

## Known limits

- Both splits use the same 11 databases, so results do not show performance on a new database.
- BIRD is public, so models may have seen parts of it during training.
