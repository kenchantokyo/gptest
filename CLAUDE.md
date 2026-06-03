# CLAUDE.md

This file provides guidance to Claude Code (and other AI assistants) when working in this repository.

## Repository status

This repository is currently a **bare scaffold**. As of the latest commit it contains only:

- `README.md` — a single-line title (`# gptest`)
- `CLAUDE.md` — this file

There is no application code, build system, dependency manifest, test suite, or CI configuration yet. The sections below describe how to work in the repo today and the conventions to follow as it grows. **Keep this file updated as real structure is added** — replace the placeholder guidance with concrete commands and architecture notes once they exist.

## Working in this repository

Because there is no tooling yet, there are no build/lint/test commands to run. When you add code:

1. Introduce a dependency manifest appropriate to the language (e.g. `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`).
2. Add the standard scripts for that ecosystem (build, test, lint, format).
3. Document those exact commands in this file under a new "Commands" section so future sessions can find them quickly.

## Git workflow & conventions

- **Default branch:** `main`.
- **Do not commit directly to `main`.** Create a feature branch, push it, and open a pull request.
- Write clear, imperative commit messages (e.g. "Add user auth endpoint", not "fixed stuff").
- Keep commits focused; group related changes together.
- After pushing a branch, open a **draft** pull request for it if one does not already exist.

## Conventions for AI assistants

- Match the style and idioms of surrounding code once code exists.
- Prefer the smallest change that satisfies the request; avoid speculative scaffolding.
- Do not invent project structure in documentation — describe only what actually exists in the repo.
- When you add a meaningful new component (a language toolchain, a service, a major module), update this file so it stays an accurate map of the codebase.
- Verify changes with the project's own tooling (tests, linters) before reporting work as complete; if no such tooling exists yet, say so explicitly.
