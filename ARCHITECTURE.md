# Architecture: SELENO-GUARD: Lunar Hazard Mapper

## Overview

A boulder taller than about half a metre can tip a lander. Checking large landing areas by eye takes far too long. Finds boulders in lunar images, estimates their height from shadows, and suggests where to land.

## Diagram

```mermaid
flowchart LR
  n0["Orbiter image<br/><small>Image and Sun angle</small>"]
  n1["Detector<br/><small>Boulder and shadow pairs</small>"]
  n2["Height estimate<br/><small>Shadow geometry</small>"]
  n3["Hazard map<br/><small>Three risk levels</small>"]
  n4["Landing site<br/><small>Largest safe circle</small>"]
  n5["Rover path<br/><small>A* route</small>"]
  n0 --> n1
  n1 --> n2
  n2 --> n3
  n3 --> n4
  n3 --> n5
```

## Components

| Component | Location | Responsibility |
|---|---|---|
| Dashboard | `app.py` | Streamlit interface |
| Detector | `src/detector.py` | Finds boulders and shadows |
| Hazard mapper | `src/hazard_mapper.py` | Risk map, landing site, rover path |
| Data generator | `src/lunar_data.py` | Synthetic lunar surfaces |
| Benchmark | `evaluate.py` | Precision, recall and size error |
| Figures | `assets/` | Diagrams and results |

## Data flow

1. Load an image with its scale and Sun angle
2. Pair bright spots with shadows
3. Convert pixels to metres and shadows to height
4. Build the three-level hazard map
5. Search for the largest safe circle and a rover path

## Key design decisions

- Shadow geometry gives a physical height, not just a box
- The hazard map uses the lander's own footprint
- Synthetic scenes give exact ground truth

## Limitations and current status

**Status:** Completed - live tested on synthetic images

- All five test images are synthetic, though they carry the names of real sites
- evaluate.py prints a fixed '96.2 %' sizing accuracy that is not calculated; it was left out of the video
- Not tested on real LROC or Chandrayaan images
- The 'sizing correlation' chart in `assets/benchmark_results.png` is drawn from random numbers in `evaluate.py`, and one bar (93.8) is typed in: do not use this figure as a result
