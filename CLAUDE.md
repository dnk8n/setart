# Notes for AI agents

Read `docs/CONTRIBUTING.md` before changing anything; it defines where code goes and the
determinism rules. Commands: `uv sync`, `uv run pre-commit install` (once per clone),
`uv run pre-commit run --all-files`, `uv run pytest -q`,
`uv run setart render <album> --seed N --scale 0.25`.

Never commit rendered output (`out/`) or any static image, font or texture asset.
