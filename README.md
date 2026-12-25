# SELENO-GUARD: Lunar Hazard Mapper

Finds boulders in lunar images, estimates their height from shadows, and suggests where to land.

<!-- demo:start -->
[![Watch the demo of SELENO-GUARD: Lunar Hazard Mapper](./demo-thumbnail.jpg)](https://drive.google.com/file/d/1yESkONuw0icKUL0qdz0l5-F3GGhGrHMi/view)

**[Watch the video on Google Drive](https://drive.google.com/file/d/1yESkONuw0icKUL0qdz0l5-F3GGhGrHMi/view)** (3:15, AI voice) · [Architecture](./ARCHITECTURE.md) · [Narration script](./DEMO_SCRIPT.md)

**Status:** Completed - live tested on synthetic images
<!-- demo:end -->

## The problem

A boulder taller than about half a metre can tip a lander. Checking large landing areas by eye takes far too long.

## What it does

- Boulder detection from bright and shadow pairs
- Height estimate from shadow length and Sun angle
- Safe, caution and unsafe hazard map
- Largest safe landing circle
- Rover path that avoids hazards

## How it works

```mermaid
flowchart LR
    n00["Orbiter image<br/>Image and Sun angle"]
    n10["Detector<br/>Boulder and shadow pairs"]
    n20["Height estimate<br/>Shadow geometry"]
    n30["Hazard map<br/>Three risk levels"]
    n40["Landing site<br/>Largest safe circle"]
    n41["Rover path<br/>A* route"]
    n00 --> n10
    n10 --> n20
    n20 --> n30
    n30 --> n40
    n30 --> n41
```

## Components

| Part | Where | What it does |
|---|---|---|
| Dashboard | `app.py` | Streamlit interface |
| Detector | `src/detector.py` | Finds boulders and shadows |
| Hazard mapper | `src/hazard_mapper.py` | Risk map, landing site, rover path |
| Data generator | `src/lunar_data.py` | Synthetic lunar surfaces |
| Benchmark | `evaluate.py` | Precision, recall and size error |
| Figures | `assets/` | Diagrams and results |

## Design decisions

- Shadow geometry gives a physical height, not just a box
- The hazard map uses the lander's own footprint
- Synthetic scenes give exact ground truth

## Run it

```
pip install streamlit opencv-python numpy matplotlib
streamlit run app.py
```

## Built with

Python, OpenCV, NumPy, Streamlit, Matplotlib

## Known limits

- All five test images are synthetic, though they carry the names of real sites
- evaluate.py prints a fixed '96.2 %' sizing accuracy that is not calculated; it was left out of the video
- Not tested on real LROC or Chandrayaan images

## Not in this repository

- The organisers' template and problem statements
