# Python: basic to mastery

Work in order. A module is complete only when you can build its project unaided, explain the core ideas, and write tests for it.

## 1. Foundations (2–3 weeks)

Learn: installing Python, REPL, variables, strings, numbers, booleans, `if`, loops, functions, lists, tuples, dictionaries, sets, imports, and exceptions.

Exercises: temperature converter; number guessing game; word-frequency counter; command-line to-do list.

Checkpoint: write a program that reads a text file, validates input, groups data in a dictionary, and writes a report.

## 2. Core fluency (3–4 weeks)

Learn: comprehensions, slicing, unpacking, scope, modules/packages, `pathlib`, JSON/CSV, `datetime`, `argparse`, type hints, `venv`, `pytest`, and debugging.

Exercises: CSV expense analyzer; file organizer (use a temporary test directory); quiz CLI; contact book persisted as JSON.

Checkpoint: publish a CLI with `--help`, useful error messages, tests, formatting, and a README.

## 3. Object design and data (3–4 weeks)

Learn: classes, dataclasses, composition, inheritance (sparingly), protocols, iterators/generators, context managers, regular expressions, SQLite, and HTTP clients.

Exercises: library inventory backed by SQLite; markdown link checker; weather/API client with caching; log parser.

Checkpoint: separate your app into domain logic, storage, and command/UI layers; test the domain logic without the database/network.

## 4. Web and automation (4–6 weeks)

Choose a track (or alternate):

- Web: FastAPI or Django, request validation, auth concepts, ORM/migrations, templates or a frontend API.
- Automation: APIs, `requests`/`httpx`, browser automation only where permitted, scheduling, structured logging, retries, and idempotency.
- Data: NumPy, pandas, visualization, notebooks, data validation, and reproducible pipelines.

Projects: habit-tracker API; invoice/report generator; data-quality dashboard; webhook consumer.

Checkpoint: deploy a small app or run it as a reproducible local service using documented environment variables.

## 5. Professional engineering (ongoing)

Learn: packaging (`pyproject.toml`), dependency pinning, linting/formatting (Ruff), static types (mypy/pyright), unit/integration tests, mocks, property-based tests, CI, logging/observability, profiling, concurrency, security basics, and code review.

Projects: package one prior project; add GitHub Actions; benchmark a slow routine; build a queue worker using `asyncio`; contribute a focused documentation/test fix upstream.

Checkpoint: maintain a project that passes CI, has clear architecture, a threat-aware configuration model, and release notes.

## 6. Mastery directions

Deepen one or two areas rather than trying to master all at once: CPython/runtime internals; async/distributed systems; scientific computing; ML; web platforms; developer tooling; security; or open-source maintenance.

Build a capstone with a real user, a written design, acceptance tests, monitoring, a migration plan, and a retrospective. Read mature projects for decisions and trade-offs—not just syntax.

## Weekly rhythm

| Day | Work |
|---|---|
| 1–2 | Learn one concept; solve 3–5 small exercises. |
| 3 | Build a focused feature from scratch. |
| 4 | Read a selected repository; trace one feature end to end. |
| 5 | Tests, refactor, and write a short retrospective. |
| Weekend | Ship/extend the module project; revisit weak areas. |
