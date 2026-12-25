"""
generate_app_screenshot.py - Synthesizes a high-fidelity visual mock of the Streamlit Mission Control App.
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
import os

from src.lunar_data import generate_lunar_surface
from src.detector import LunarBoulderDetector
from src.hazard_mapper import LunarHazardMapper

os.makedirs("assets", exist_ok=True)

def generate_ui_screenshot():
    # Run pipeline on Shackleton South Pole
    img, gt_b, _ = generate_lunar_surface(width=800, height=800, gsd=0.5, random_seed=202)
    detector = LunarBoulderDetector(gsd=0.5, conf_threshold=0.35)
    detections = detector.detect(img)
    mapper = LunarHazardMapper(gsd=0.5, lander_footprint_m=4.2, critical_size_m=0.8)
    h_map, risk_score, rgb_overlay = mapper.generate_hazard_map(img.shape, detections)
    landing_site = mapper.find_best_landing_site(h_map)

    # Composite canvas (1920 x 1080)
    canvas = np.zeros((1080, 1920, 3), dtype=np.uint8)
    canvas[:] = [15, 23, 42] # Dark blue slate #0f172a

    # Sidebar area
    cv2.rectangle(canvas, (0, 0), (380, 1080), (30, 41, 59), -1)
    cv2.line(canvas, (380, 0), (380, 1080), (51, 65, 85), 2)

    # Header banner
    cv2.rectangle(canvas, (400, 30), (1890, 130), (30, 27, 75), -1)
    cv2.rectangle(canvas, (400, 30), (410, 130), (56, 189, 248), -1)
    cv2.putText(canvas, "SELENO-GUARD: Autonomous Lunar Boulder Hazard Mapping Engine", (430, 75),
                cv2.FONT_HERSHEY_DUPLEX, 1.0, (56, 189, 248), 2, cv2.LINE_AA)
    cv2.putText(canvas, "Spacecraft Mission Control & Planetary Surface Decision Support System | Problem SW-1", (430, 110),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (203, 213, 225), 1, cv2.LINE_AA)

    # Sidebar elements
    cv2.putText(canvas, "MISSION CONTROL", (40, 70), cv2.FONT_HERSHEY_DUPLEX, 0.85, (255, 255, 255), 2)
    cv2.putText(canvas, "Target: Artemis South Pole", (40, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (148, 163, 184), 1)
    cv2.putText(canvas, "Sensor: LROC NAC (0.50m/px)", (40, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (148, 163, 184), 1)
    cv2.putText(canvas, "Sun Azimuth: 45 deg", (40, 210), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (148, 163, 184), 1)
    cv2.putText(canvas, "Sun Elevation: 25 deg", (40, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (148, 163, 184), 1)
    cv2.putText(canvas, "Lander Footprint: 4.2 m", (40, 290), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (148, 163, 184), 1)
    cv2.putText(canvas, "Hazard Limit: 0.80 m", (40, 330), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (148, 163, 184), 1)
    cv2.putText(canvas, "Conf Threshold: 0.35", (40, 370), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (148, 163, 184), 1)

    # Metric Cards in Top Main Area
    metrics = [
        ("Boulders Detected", f"{len(detections)}", "6 Critical Hazards"),
        ("Mean Boulder Size", f"{np.mean([d['diameter_m'] for d in detections]):.2f} m", "GSD Scaled"),
        ("Safe Terrain Area", f"{(np.sum(h_map==0)/h_map.size)*100:.1f}%", "Nominal Margin"),
        ("Landing Clearance", f"{landing_site['clearance_radius_m']:.1f} m", "RECOMMENDED")
    ]
    card_w = 345
    for idx, (title, val, sub) in enumerate(metrics):
        cx1 = 400 + idx * (card_w + 25)
        cv2.rectangle(canvas, (cx1, 155), (cx1 + card_w, 245), (30, 41, 59), -1)
        cv2.rectangle(canvas, (cx1, 155), (cx1 + card_w, 245), (71, 85, 105), 1)
        cv2.putText(canvas, title, (cx1 + 18, 185), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (148, 163, 184), 1)
        cv2.putText(canvas, val, (cx1 + 18, 222), cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 2)
        cv2.putText(canvas, sub, (cx1 + 180, 222), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (52, 211, 153), 1)

    # Two Main Panels: Left = Raw + Boulders, Right = Hazard Overlay + Landing Target
    p1_w, p1_h = 700, 700
    
    # Left Panel: Raw with Bounding Circles & Vectors
    left_img = cv2.resize(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR), (p1_w, p1_h))
    scale_f = p1_w / 800.0
    for d in detections:
        dcx, dcy = int(d['center'][0] * scale_f), int(d['center'][1] * scale_f)
        dr = int(d['radius_px'] * scale_f)
        col = (68, 68, 239) if d['risk_category'] == 'CRITICAL' else ((8, 179, 234) if d['risk_category'] == 'MODERATE' else (248, 189, 56))
        cv2.circle(left_img, (dcx, dcy), max(3, dr), col, 2)
    canvas[275:275+p1_h, 400:400+p1_w] = left_img
    cv2.putText(canvas, "Panchromatic Orbiter Feed + Boulder Vectors", (400, 268), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (56, 189, 248), 2)

    # Right Panel: 3-Tier Hazard Map with Landing Ellipse & Rover Route
    right_overlay = cv2.resize(rgb_overlay, (p1_w, p1_h))
    right_blend = cv2.addWeighted(left_img, 0.55, cv2.cvtColor(right_overlay, cv2.COLOR_RGB2BGR), 0.45, 0)
    
    # Draw Landing Zone
    lx, ly = int(landing_site['center'][0] * scale_f), int(landing_site['center'][1] * scale_f)
    lr = int(landing_site['radius_px'] * scale_f)
    cv2.circle(right_blend, (lx, ly), lr, (0, 255, 255), 3)
    cv2.circle(right_blend, (lx, ly), 5, (0, 255, 255), -1)
    cv2.line(right_blend, (lx - 20, ly), (lx + 20, ly), (0, 255, 255), 2)
    cv2.line(right_blend, (lx, ly - 20), (lx, ly + 20), (0, 255, 255), 2)
    cv2.putText(right_blend, "INSCRIBED TOUCHDOWN ELLIPSE", (lx - 120, ly - lr - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
    
    canvas[275:275+p1_h, 1150:1150+p1_w] = right_blend
    cv2.putText(canvas, "Autonomous 3-Tier Hazard Map (Green=Safe | Yellow=Caution | Red=Hazard)", (1150, 268), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (52, 211, 153), 2)

    cv2.imwrite("assets/app_demo_screenshot.png", canvas)
    print("Generated: assets/app_demo_screenshot.png")

if __name__ == "__main__":
    generate_ui_screenshot()
