---
name: scan-to-sketch
description: Convert a flatbed scan or orthographic photo into a calibrated DXF/SVG outline and JSON manifest for CAD remodelling.
disable-model-invocation: true
---

# Scan to Sketch

## Capture

- **Flatbed scan:** highest optical resolution (no interpolation), part flat on the glass, dark matte backing or open lid in a dark room, zero shadows.
- **Photo:** roughly flat parts only; camera perpendicular, zoomed from a distance (minimal perspective), ruler or gauge at the exact same height as the outline.
- Measure at least one caliper dimension per axis on a sharp, flat edge.

## Extract

```bash
uv run scripts/scan_to_outline.py scan.png --calib x1,y1,x2,y2,<mm> [--calib ... along Y] -o out/
```

- Pick calibration points on sharp edges in the original scan (two calibrations, one per axis, separate X/Y sensor scales).
- `--dpi` alone gives a **nominal** scale — calibrate with calipers before modelling.
- Outputs: `*_outline.dxf` (mm, Y up, `OUTLINE`/`HOLES` layers, true circles), `*_outline.svg`, `*_overlay.png` (inspect visually), `*_outline.json` (scale state, edge uncertainty `≈ 2 px`, shapes).
- Flags: `--invert` (light parts on dark background), `--mirror` (part scanned face-down).

## Hand Off to SolidCraft

- Import the calibrated DXF or rebuild clean constrained lines, arcs, and splines from the JSON via `solidcraft-mcp` (`solidcraft-3d-print`).
- Caliper readings override scan dimensions; label every derived value's source and report scale uncertainty (`≈ 2 px`).
- Inspect `*_overlay.png` to confirm shadows were not traced as edges, and list any unseen/hidden features as open questions.
