# Copilot instructions – CAD & 3D-printing workspace

This repository provides a lean set of agent skills (`.github/skills/`), an Agent Plugin manifest (`.github/plugin.json`), SolidCraft MCP config, and tested Python helpers for designing support-free FDM 3D-printable parts in **SolidCraft** and publishing to **Bambu Studio / MakerWorld**.

## Privacy

- Never commit designs, models, scans, photos, or print files. Keep `.gitignore`'s allow-list intact and never use `git add -f`.
- Tracked content stays generic: no specific designs, personal paths, or private measurements (`tools/validate_repo.py` enforces this).

## Working on designs

- Primary CAD back end: **SolidCraft** via `solidcraft-mcp` (`solidcraft-cli.exe mcp`; on WSL, stage exports in a local Windows temp folder via `--allow-path`, then copy into the design's `exports/` folder).
- Follow `solidcraft-3d-print` from concept/multi-view images and build-plan review through stage-gated SolidCraft modeling (`inspect.interference = 0`, `inspect.overhang.report = 0`, visual screenshots), GPU studio rendering, and lay-flat `.3mf`/`.step` export.
- Use `bambu-studio-publish` for independent mesh gating, non-destructive Bambu Studio `.3mf` mesh swaps, CLI slicing, and MakerWorld release packaging.
- Never send a job to a printer unless asked. Keep `"slice checked"` strictly apart from `"physically tested"`.

## Working on this repository

- Python ≥ 3.11, managed with `uv`. Setup: `uv sync`. Gate before every commit:
  `uv run ruff format --check . && uv run ruff check . && uv run mypy && uv run pytest && uv run tools/validate_repo.py`
- Skill scripts are standalone CLIs with a PEP 723 header (`uv run <script> --help`), typed pure functions, `main(argv) -> int`, and shared exit codes `0` OK, `1` FAILED, `2` usage error, `3` nothing checked. Skills never import each other.
- Every script gets a test with planted defects that it must catch (`≥ 85%` coverage).
- Release: bump the version in `pyproject.toml`, `.github/plugin.json`, and `.github/plugin/marketplace.json`, add a `CHANGELOG.md` section, and tag `vX.Y.Z`. See `CONTRIBUTING.md`.
