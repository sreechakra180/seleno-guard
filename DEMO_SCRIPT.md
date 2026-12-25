# Demo script: SELENO-GUARD: Lunar Hazard Mapper

Video: [DEMO_VIDEO.mp4](./DEMO_VIDEO.mp4) (51 s, Live Web)

| Time | On screen | Narration |
|---|---|---|
| 0:00-0:08 | Title card | On the Moon, one boulder can tip over a lander. Seleno Guard finds boulders in an image, and suggests a safer place to touch down. |
| 0:08-0:16 | Architecture diagram | A boulder is a bright spot with a shadow beside it. The shadow length and the Sun angle give its height, and those heights become a hazard map. |
| 0:16-0:24 | The hazard dashboard | This is the live dashboard. It analyses a simulated lunar surface, marks each boulder and colours the ground by risk. |
| 0:24-0:32 | Exploring the results | The other tabs show the same scene from different angles, from hazard zones to boulder sizes. |
| 0:32-0:41 | Benchmark on synthetic scenes | I also ran the benchmark. It compares detections with the known boulders in five simulated scenes, so these scores do not show how it performs on real Moon photos. |
| 0:41-0:50 | How to run and status | The scenes are named after real landing sites, but the images are generated. The next step is testing on real orbiter pictures with hand-marked boulders. |

<!-- detailed-video:start -->
## Detailed video

Video: [DEMO_VIDEO_DETAILED.mp4](./DEMO_VIDEO_DETAILED.mp4) (3:15, 1080p)

| Time | On screen | Narration |
|---|---|---|
| 0:00 | No height sensor. Just a shadow | A picture from above shows no height. But the shadow of a rock, and the angle of the Sun, give it away. |
| 0:07 | The problem, on the live dashboard | On the Moon, a rock taller than half a metre can tip over a lander. |
| 0:11 | The problem, on the live dashboard | This tool finds the rocks in a picture, and colours the ground by risk. |
| 0:16 | The problem, on the live dashboard | The other tabs show the zones and the sizes. The surface is simulated, not a real photo. |
| 0:23 | What it can do | These are the main features. Boulder detection from bright and shadow pairs. Height estimate from shadow length and Sun angle. Safe, caution and unsafe hazard map. |
| 0:35 | What it can do | Also: largest safe landing circle. Rover path that avoids hazards. |
| 0:41 | Architecture | The input is a picture from above, with the angle of the Sun. |
| 0:45 | Architecture | A rock is a bright spot with a shadow next to it. |
| 0:48 | Architecture | The shadow gives the height, and the heights become a map with three risk levels. |
| 0:53 | Architecture | From that map, it takes the largest safe circle, and plans a path for a rover. |
| 0:59 | One run, step by step | Here is one run, step by step. Load an image with its scale and Sun angle. Pair bright spots with shadows. Convert pixels to metres and shadows to height. |
| 1:10 | One run, step by step | Then: build the three-level hazard map. Search for the largest safe circle and a rover path. |
| 1:17 | How the code is organised | The code has 6 main parts: dashboard, detector, hazard mapper, data generator, benchmark and figures. |
| 1:25 | How the code is organised | The best place to start reading is the first one. Its job: streamlit interface. |
| 1:31 | Height from a shadow | This is the core idea, and it is school geometry. The shadow length times the tangent of the Sun's angle is the height. |
| 1:39 | Height from a shadow | If there is no shadow, it guesses the height from the width. |
| 1:43 | Risk around each rock | Each rock spreads risk around it, as wide as the lander plus a safety margin. A bigger rock counts more. |
| 1:50 | The safest place | For each safe point, OpenCV measures the distance to the nearest danger. The largest distance is the landing site. |
| 1:58 | Benchmark on synthetic scenes | I ran the benchmark on five simulated scenes. It compares each found rock with the known ones. |
| 2:05 | A chart you must not use | But the figure for the slides has a serious problem. The predicted sizes in this chart are random numbers near the right answer. |
| 2:13 | Design choices | Why is it built this way? Shadow geometry gives a physical height, not just a box. |
| 2:20 | Design choices | Another choice: the hazard map uses the lander's own footprint. |
| 2:24 | Design choices | And one more: synthetic scenes give exact ground truth. |
| 2:28 | Size and tools | It is built with Python, OpenCV, NumPy, Streamlit and Matplotlib. |
| 2:34 | Size and tools | In total, it has about 1,567 lines of code in 12 files. There are no automated tests yet. |
| 2:43 | What a reviewer should know | So do not show that figure to anyone. Draw it again from the real detections. |
| 2:49 | What a reviewer should know | The ninety six percent size accuracy is typed into the code too. |
| 2:53 | What a reviewer should know | And the scenes carry names of real landing sites, but they are all generated. |
| 2:58 | Run it yourself | To run it yourself, there are two commands. You find them in the README. |
| 3:03 | Run it yourself | Its status today: completed, live tested on synthetic images. |
| 3:08 | Closing card | The geometry is sound. Now it needs real pictures and honest figures. |

<!-- detailed-video:end -->
