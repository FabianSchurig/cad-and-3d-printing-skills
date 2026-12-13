# Bambu Lab P2S & Official Filament Palette Reference

## Printer Baseline (Bambu Lab P2S)

| Parameter | Default Value | Notes |
|---|---|---|
| Build volume | `256 × 256 × 256 mm` | Keep single-body footprints `≤ 250 mm` for comfortable bed margin |
| Nozzle | `0.4 mm` | Extrusion width `≈ 0.42–0.45 mm`; min printable wall `≥ 0.90 mm` (2 walls) |
| Layer height | `0.20 mm` Standard (`0.16 mm` Optimal) | Match sacrificial bridge air gaps to `1×` layer height (`0.20 mm`) |
| Supports | Disabled (`0` slicer supports) | Orient flat on `body.print_face`; use `≤ 43°` ramps & break-away fins |
| Wall loops / infill | `3` walls / `15%` Gyroid (shells); `4–5` walls / `25%` Gyroid (hooks/load parts); `3` walls / `100%` (small snap clips) | |

## Material Selection (Bambu Lab Official)

- **PETG HF (Primary everyday functional choice):** High flow, semi-gloss satin finish, tough impact resistance, good snap-fit flex, higher heat resistance than PLA (`~69 °C` HDT). Dry before printing if stringing appears.
- **PLA Basic / PLA Matte:** Crisp dimensional detail, zero stringing, huge color range, best for indoor decorative or low-load organizers. Softens in hot cars or direct summer sun.
- **PETG-CF:** Carbon-fiber matte sheen hides layer lines beautifully on accent backplates, trays, and hooks; slightly stiffer than PETG HF (keep cantilever snap arms thin & long).

## Official Bambu Lab Filament Palette & SolidCraft PBR Presets

Use these verified hex codes and PBR finish parameters in `appearance.assign` so SolidCraft viewports and GPU MakerWorld cover renders match real Bambu spools. When designing new multi-color models, suggest cohesive 2–3 color pairings from the official catalog (including colors worth ordering if they elevate contrast).

| Filament Line | Color Name (Code) | Hex | Roughness | Metallic | IOR |
|---|---|---|---|---|---|
| **PETG HF** | Cream (`33401`) | `#F9DFB9` | `0.36` | `0.00` | `1.56` |
| **PETG HF** | White (`33100`) | `#FFFFFF` | `0.36` | `0.00` | `1.56` |
| **PETG HF** | Gray (`33101`) | `#ADB1B2` | `0.36` | `0.00` | `1.56` |
| **PETG HF** | Dark Gray (`33103`) | `#515151` | `0.36` | `0.00` | `1.56` |
| **PETG HF** | Black (`33102`) | `#1E1E1E` | `0.36` | `0.00` | `1.56` |
| **PETG HF** | Lake Blue (`33601`) | `#1F79E5` | `0.36` | `0.00` | `1.56` |
| **PETG HF** | Forest Green (`33501`) | `#39541A` | `0.36` | `0.00` | `1.56` |
| **PETG HF** | Peanut Brown (`33801`) | `#875718` | `0.36` | `0.00` | `1.56` |
| **PETG HF** | Orange (`33300`) | `#F75403` | `0.36` | `0.00` | `1.56` |
| **PETG-CF** | Violet Purple (`31700`) | `#583061` | `0.58` | `0.05` | `1.56` |
| **PETG-CF** | Black (`31100`) | `#2B2B2B` | `0.58` | `0.05` | `1.56` |
| **PETG-CF** | Titan Gray (`31101`) | `#565656` | `0.58` | `0.05` | `1.56` |
| **PETG-CF** | Indigo Blue (`31600`) | `#324585` | `0.58` | `0.05` | `1.56` |
| **PETG-CF** | Malachite Green (`31500`) | `#16B08E` | `0.58` | `0.05` | `1.56` |
| **PLA Matte** | Ivory White (`11100`) | `#FFFFFF` | `0.62` | `0.00` | `1.46` |
| **PLA Matte** | Charcoal (`11101`) | `#2B2B2B` | `0.62` | `0.00` | `1.46` |
| **PLA Matte** | Terracotta (`11203`) | `#B15533` | `0.62` | `0.00` | `1.46` |
| **PLA Matte** | Desert Tan (`11401`) | `#E8DBB7` | `0.62` | `0.00` | `1.46` |
| **PLA Matte** | Dark Green (`11501`) | `#68724D` | `0.62` | `0.00` | `1.46` |
| **PLA Basic** | Jade White / Black / Colors | *(per Bambu swatch)* | `0.32` | `0.00` | `1.46` |

*(For any other official Bambu Lab spool, match its swatch hex from the Bambu Lab Filament Color Guide and use the line's roughness/metallic/IOR row above.)*
