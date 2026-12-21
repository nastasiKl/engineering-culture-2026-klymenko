# Agent Guide

## Project
Python 3.12 and FastAPI service; application code is in `src/app`, tests in `tests`, documentation in `docs`, and helper scripts in `tools`.

## Commands
Use `make lint`, `make test`, `make run`, `make build`, and `make clean` for the matching tasks. Run `make lint` and `make test` before committing changes.

## Rules
- Changes reach `main` only through a pull request; use Conventional Commit messages.
- Do not disable, skip, or weaken existing tests. Add or change tests only when the task requires coverage for a behavior change.
- Do not edit `.env` or expose secrets. Edit `.github/workflows` only in a dedicated pull request for workflow changes.
- Do not make an AI review workflow a required status check; it comments on pull requests and does not decide whether they can merge.

## How to Work
Start with a short plan and inspect the relevant code and tests. Make the smallest useful diff, ask when a requirement is unclear, then review the diff and run the relevant checks before committing.
