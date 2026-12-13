# CAD & 3D-printing skills for AI agents

[![CI](https://github.com/FabianSchurig/cad-and-3d-printing-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/FabianSchurig/cad-and-3d-printing-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Lean, low-context-load agent skills and tested Python scripts for designing **support-free FDM 3D-printable models** in **SolidCraft** (`solidcraft-mcp`) and publishing them to **Bambu Studio / MakerWorld** (tuned for **Bambu Lab P2S `256 × 256 × 256 mm`**). Follows the open [Agent Skills](https://agentskills.io) standard.

## How it works

```mermaid
flowchart LR
    I["0 · Ideate<br/>Photos, calipers, or<br/>multi-view concept images"] --> P["1 · Plan & Review<br/>Parts, Bambu palette,<br/>print faces, 3D envelopes"]
    P -->|approved| M["2 · SolidCraft Build<br/>Stage-gated via sc_mcp.py<br/>Native interference & overhang checks"]
    M --> R["3 · Polish & GPU Render<br/>Fillets, snap-fits, blank plugs,<br/>MakerWorld hero render"]
    R --> E["4 · Bambu Studio & MakerWorld<br/>Lay-flat 3MF, project swap,<br/>CLI slice check, BOM & profile"]
    E -. print defect? .-> D["/print-failure-diagnosis<br/>Coupon test loop"]
```

### Environment

```mermaid
flowchart LR
    subgraph win["Windows host"]
        SC["SolidCraft<br/>MCP server (stdio)"]
        SL[Bambu Studio / OrcaSlicer]
    end
    subgraph wsl["WSL2"]
        AG["AI coding agent<br/>2 core + 3 on-demand skills"]
        UV["uv run skill scripts<br/>sc_mcp, check_mesh, update_3mf_project"]
        DF[("Design folders<br/>private, never committed")]
    end
    AG -- "MCP over stdio" --> SC
    AG --> UV
    UV <--> DF
    SC -- "exports via Windows temp" --> DF
    DF -- "3MF / STL" --> SL
```

## Skills (2 core model-invoked + 3 zero-load specialists)

Only the two core workflow skills stay loaded in the agent's context window (~520 chars total); the three specialist skills set `disable-model-invocation: true` so they cost **zero context load** until invoked explicitly.

| Skill | Invoked by | Purpose |
|---|---|---|
| `solidcraft-3d-print` | agent or `/solidcraft-3d-print` | End-to-end support-free parametric CAD workflow in SolidCraft: [multi-view concept generation](.github/skills/solidcraft-3d-print/references/concept-views.md), [Bambu Lab P2S & official filament palette](.github/skills/solidcraft-3d-print/references/bambu-p2s-filaments.md), [unified DfAM patterns](.github/skills/solidcraft-3d-print/references/dfam-patterns.md), verified [SolidCraft MCP reference](.github/skills/solidcraft-3d-print/references/solidcraft-mcp.md), synchronous [`sc_mcp.py`](.github/skills/solidcraft-3d-print/scripts/sc_mcp.py) runner, [GPU studio rendering](.github/skills/solidcraft-3d-print/references/gpu-render.md), and lay-flat `.3mf`/`.step` export |
| `bambu-studio-publish` | agent or `/bambu-studio-publish` | Independent mesh gate with [`check_mesh.py`](.github/skills/bambu-studio-publish/scripts/check_mesh.py), non-destructive Bambu Studio `.3mf` mesh swaps with [`update_3mf_project.py`](.github/skills/bambu-studio-publish/scripts/update_3mf_project.py), [CLI slicing](.github/skills/bambu-studio-publish/references/slicer-cli.md), and MakerWorld release packaging |
| `print-failure-diagnosis` | you (`/print-failure-diagnosis`) | Tight test-coupon diagnosis loop, falsifiable hypotheses, one variable per print, fix encoded in SolidCraft parameters |
| `scan-to-sketch` | you (`/scan-to-sketch`) | Calibrated outlines from flatbed scans or orthographic photos with [`scan_to_outline.py`](.github/skills/scan-to-sketch/scripts/scan_to_outline.py): DXF, SVG, overlay, and JSON manifest |
| `mesh-surface-detail` | you (`/mesh-surface-detail`) | Raised or engraved bitmap logos wrapped onto curved cylinders/cones with [`vector_relief.py`](.github/skills/mesh-surface-detail/scripts/vector_relief.py) |

Every script is a standalone CLI (`uv run <script> --help`) sharing one exit-code contract:

| Code | Meaning |
|---|---|
| `0` | OK |
| `1` | A check or MCP call failed |
| `2` | Usage error (bad arguments or unreadable input) |
| `3` | Nothing was checked |

## Install

**As a plugin.** Use the Copilot CLI, or `/plugin` in a VS Code Copilot session:

```bash
copilot plugin marketplace add FabianSchurig/cad-and-3d-printing-skills
copilot plugin install cad-and-3d-printing-skills@cad-and-3d-printing
```

This installs all skills and registers `solidcraft-mcp`.

**Copy selected skills.** Copy folders from [`.github/skills/`](.github/skills) into your workspace's `.github/skills/` / `.agents/skills/`, or into `~/.copilot/skills/` / `~/.gemini/skills/` to use them everywhere.

### Requirements

- [uv](https://docs.astral.sh/uv/) to run the standalone scripts (each script declares its own PEP 723 dependencies).
- SolidCraft desktop installed (`solidcraft-cli.exe mcp` bridges to the running app); on WSL2, stage exports in a local Windows temp folder via `--allow-path` and copy from `/mnt/c/...`.

## Design principles

- **Multi-view clarity & plan review first.** Lock proportions visually (photos, calipers, or generated multi-view sheets), label every dimension `measured` / `datasheet` / `derived` / `assumed`, and trace full 3D physical envelopes before sketching.
- **Stage-gated native verification.** Build one body or sub-assembly at a time; gate every stage on SolidCraft's native `inspect.interference = 0`, `inspect.overhang.report = 0` (`angle: 45`), and visual multi-angle screenshots.
- **Support-free by design.** Use flat print faces (`body.print_face`), `41–43°` ramps with vertical exit steps, pointed `43°` slot roofs, `0.80 mm` break-away bridge fins (`0.20 mm` air gap), and cantilever snap-fits oriented along XY layer lines.
- **Honest status.** Keep `"slice checked"` strictly separate from `"physically tested"`. Never send a job to a printer unless asked.

## Quality

Every change runs through the same gate locally and in CI:

```mermaid
flowchart LR
    PR[Push / pull request] --> L[ruff format + lint<br/>mypy]
    PR --> T[pytest on Python 3.11 to 3.13<br/>planted-defect tests, coverage at least 85%]
    PR --> S[Each script runs standalone<br/>from its PEP 723 header]
    PR --> V[validate_repo.py<br/>skills, versions, plugin, privacy]
    PR --> D[Mermaid render + link check]
    PR --> Q[CodeQL]
    L & T & S & V & D & Q --> M[Merge to main]
    M --> TAG[Tag vX.Y.Z] --> REL[Release: CI again, version check,<br/>plugin zip, notes from CHANGELOG]
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup and skill-writing conventions.

## References

| Reference | What we use from it |
|---|---|
| [Hydra Research – Design Rules for FFF 3D Printing](https://www.hydraresearch3d.com/design-rules) | Baseline FFF feature & fastener tolerances in `solidcraft-3d-print/references/dfam-patterns.md` |
| [CNCKitchen/ScanRuler](https://github.com/CNCKitchen/ScanRuler) | Explicit scale states, separate X/Y calibration, DXF hand-off ideas for `scan-to-sketch` (no AGPL code copied) |
| [CNCKitchen/stlTexturizer](https://github.com/CNCKitchen/stlTexturizer) (BumpMesh) | Displacement vs. vector-relief guidance in `mesh-surface-detail` (no AGPL code copied) |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Skill-writing discipline (context load vs. cognitive load, progressive disclosure, leading words, checkable completion criteria) |
| [Agent Skills specification](https://agentskills.io/specification) | `SKILL.md` format |
| [Agent Plugins specification](https://github.com/agentplugins/agent-plugins-spec) | `plugin.json` and `mcp.json` packaging |
| [VS Code: Agent Skills](https://code.visualstudio.com/docs/agent-customization/agent-skills) | Skill frontmatter and discovery paths |
| [Copilot plugin and marketplace reference](https://docs.github.com/en/copilot/reference/plugin-and-marketplace-reference) | Plugin and marketplace layout |

## License

[MIT](LICENSE)
