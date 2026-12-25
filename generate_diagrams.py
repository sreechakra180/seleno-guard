"""
generate_diagrams.py - High-Resolution Visual Diagram Generator for Hackathon PPT Submission.
Generates Architecture Diagrams, Process Flowcharts, Feature Showcase, and System UI Visuals.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import cv2

os.makedirs("assets", exist_ok=True)

def generate_architecture_diagram():
    fig, ax = plt.subplots(figsize=(16, 9), dpi=300)
    fig.patch.set_facecolor('#0f172a')
    ax.set_facecolor('#0f172a')
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis('off')
    
    # Title
    ax.text(8.0, 8.5, "SELENO-GUARD: SYSTEM ARCHITECTURE PIPELINE",
            ha='center', va='center', color='#38bdf8', fontsize=18, fontweight='bold', family='sans-serif')
    ax.text(8.0, 8.1, "Autonomous Lunar Orbiter Ingestion, Multi-Scale Boulder Sizing & Real-Time Hazard Mapping",
            ha='center', va='center', color='#94a3b8', fontsize=11, family='sans-serif')
            
    # Columns / Layers
    layers = [
        {"title": "1. INGESTION & SENSOR LAYER", "x": 0.5, "w": 2.7, "color": "#1e293b", "border": "#3b82f6"},
        {"title": "2. PREPROCESSING & OPTICS", "x": 3.6, "w": 2.7, "color": "#1e293b", "border": "#6366f1"},
        {"title": "3. DETECTION & PHYSICS CORE", "x": 6.7, "w": 2.7, "color": "#1e293b", "border": "#8b5cf6"},
        {"title": "4. HAZARD & PATH PLANNING", "x": 9.8, "w": 2.7, "color": "#1e293b", "border": "#ec4899"},
        {"title": "5. MISSION CONTROL & OUTPUT", "x": 12.9, "w": 2.6, "color": "#1e293b", "border": "#10b981"}
    ]
    
    for l in layers:
        # Container box
        rect = patches.FancyBboxPatch((l['x'], 0.8), l['w'], 6.9, boxstyle="round,pad=0.15",
                                      facecolor=l['color'], edgecolor=l['border'], linewidth=2.0)
        ax.add_patch(rect)
        # Header banner
        header = patches.FancyBboxPatch((l['x'], 7.1), l['w'], 0.6, boxstyle="round,pad=0.08",
                                        facecolor=l['border'], edgecolor=l['border'])
        ax.add_patch(header)
        ax.text(l['x'] + l['w']/2, 7.4, l['title'], ha='center', va='center', color='white',
                fontsize=8.5, fontweight='bold')

    # Content Boxes for Layer 1
    cards_l1 = [
        ("LROC NAC Imagery", "0.5m/px high-res lunar orbit feeds (PDS NASA)", 6.0),
        ("Chandrayaan-2 OHRC", "0.25m ultra-sharp optical patches (ISRO ISSDC)", 4.5),
        ("Ephemeris & Telemetry", "Sun Azimuth, Solar Elevation & Spacecraft GSD", 3.0),
        ("User / Mission Upload", "Custom GeoTIFF & PNG panchromatic tiles", 1.5)
    ]
    for title, desc, y in cards_l1:
        box = patches.FancyBboxPatch((0.65, y - 0.5), 2.4, 0.9, boxstyle="round,pad=0.05",
                                    facecolor="#0b0f19", edgecolor="#475569", linewidth=1.2)
        ax.add_patch(box)
        ax.text(1.85, y + 0.12, title, ha='center', va='center', color='#60a5fa', fontsize=9.5, fontweight='bold')
        ax.text(1.85, y - 0.22, desc, ha='center', va='center', color='#94a3b8', fontsize=7.5, wrap=True)

    # Content Boxes for Layer 2
    cards_l2 = [
        ("Photometric CLAHE", "Adaptive regolith micro-contrast enhancement", 6.0),
        ("Shadow-Light Separation", "Morphological Top-Hat & Black-Hat filters", 4.5),
        ("Noise & Cosmic Ray Filter", "Gaussian bilateral regolith smoothing", 3.0),
        ("GSD Spatial Calibration", "Physical meter-to-pixel projection matrix", 1.5)
    ]
    for title, desc, y in cards_l2:
        box = patches.FancyBboxPatch((3.75, y - 0.5), 2.4, 0.9, boxstyle="round,pad=0.05",
                                    facecolor="#0b0f19", edgecolor="#475569", linewidth=1.2)
        ax.add_patch(box)
        ax.text(4.95, y + 0.12, title, ha='center', va='center', color='#818cf8', fontsize=9.5, fontweight='bold')
        ax.text(4.95, y - 0.22, desc, ha='center', va='center', color='#94a3b8', fontsize=7.5)

    # Content Boxes for Layer 3
    cards_l3 = [
        ("Contour & Dipole Engine", "Sun-facing facet & cast shadow pairing", 6.0),
        ("Shadow Height Raytracer", "H = L_shadow * tan(θ_sun) 3D height solver", 4.5),
        ("Sub-Meter Diameter Deriver", "D_meters = D_pixels * GSD calculation", 3.0),
        ("False-Positive Veto", "Circularity & contrast Bayesian confidence", 1.5)
    ]
    for title, desc, y in cards_l3:
        box = patches.FancyBboxPatch((6.85, y - 0.5), 2.4, 0.9, boxstyle="round,pad=0.05",
                                    facecolor="#0b0f19", edgecolor="#475569", linewidth=1.2)
        ax.add_patch(box)
        ax.text(8.05, y + 0.12, title, ha='center', va='center', color='#c084fc', fontsize=9.5, fontweight='bold')
        ax.text(8.05, y - 0.22, desc, ha='center', va='center', color='#94a3b8', fontsize=7.5)

    # Content Boxes for Layer 4
    cards_l4 = [
        ("Spatial Risk Density", "Gaussian spatial risk splatting per boulder", 6.0),
        ("3-Tier Hazard Classifier", "Green (Safe) | Yellow (Caution) | Red (Fatal)", 4.5),
        ("Landing Ellipse Finder", "Distance transform largest safe circle search", 3.0),
        ("A* Rover Traverse Planner", "Obstacle-avoidance optimal path routing", 1.5)
    ]
    for title, desc, y in cards_l4:
        box = patches.FancyBboxPatch((9.95, y - 0.5), 2.4, 0.9, boxstyle="round,pad=0.05",
                                    facecolor="#0b0f19", edgecolor="#475569", linewidth=1.2)
        ax.add_patch(box)
        ax.text(11.15, y + 0.12, title, ha='center', va='center', color='#f472b6', fontsize=9.5, fontweight='bold')
        ax.text(11.15, y - 0.22, desc, ha='center', va='center', color='#94a3b8', fontsize=7.5)

    # Content Boxes for Layer 5
    cards_l5 = [
        ("Interactive Mission UI", "Real-time Streamlit mission control visualizer", 6.0),
        ("CSFD Science Analyzer", "Cumulative size-frequency power-law plots", 4.5),
        ("Catalog & GeoTIFF Export", "Physical coordinates, size & risk CSV logs", 3.0),
        ("Onboard Descent API", "Low-latency C++ / ONNX real-time inference", 1.5)
    ]
    for title, desc, y in cards_l5:
        box = patches.FancyBboxPatch((13.0, y - 0.5), 2.4, 0.9, boxstyle="round,pad=0.05",
                                    facecolor="#0b0f19", edgecolor="#475569", linewidth=1.2)
        ax.add_patch(box)
        ax.text(14.2, y + 0.12, title, ha='center', va='center', color='#34d399', fontsize=9.5, fontweight='bold')
        ax.text(14.2, y - 0.22, desc, ha='center', va='center', color='#94a3b8', fontsize=7.5)

    # Connecting Arrows
    for x_conn in [3.2, 6.3, 9.4, 12.5]:
        ax.annotate('', xy=(x_conn + 0.4, 4.2), xytext=(x_conn, 4.2),
                    arrowprops=dict(facecolor='#38bdf8', edgecolor='#38bdf8', width=2.5, headwidth=8))

    plt.tight_layout()
    plt.savefig("assets/architecture_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated: assets/architecture_diagram.png")

def generate_process_flow_diagram():
    fig, ax = plt.subplots(figsize=(16, 7), dpi=300)
    fig.patch.set_facecolor('#0f172a')
    ax.set_facecolor('#0f172a')
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 7)
    ax.axis('off')
    
    ax.text(8.0, 6.5, "END-TO-END OPERATIONAL PROCESS FLOW & DECISION LIFECYCLE",
            ha='center', va='center', color='#38bdf8', fontsize=17, fontweight='bold')
            
    steps = [
        ("Step 1: Ingestion", "LROC / OHRC Image\n+ GSD & Sun Angles", 1.5, "#1e3a8a", "#60a5fa"),
        ("Step 2: Preprocess", "CLAHE Enhancement\n& Shadow/Light Split", 4.1, "#312e81", "#818cf8"),
        ("Step 3: Detection", "Contour Extraction\n& Shadow Pair Match", 6.7, "#581c87", "#c084fc"),
        ("Step 4: Physics Sizing", "D = D_px * GSD\nH = L_s * tan(θ)", 9.3, "#831843", "#f472b6"),
        ("Step 5: Hazard Map", "Safe (Green), Caution\n& Unsafe (Red) Tiers", 11.9, "#14532d", "#4ade80"),
        ("Step 6: Target Pick", "Landing Ellipse Crosshair\n& A* Rover Traverse", 14.5, "#78350f", "#f59e0b")
    ]
    
    for title, desc, x, bg_col, border_col in steps:
        box = patches.FancyBboxPatch((x - 1.15, 2.2), 2.3, 3.2, boxstyle="round,pad=0.15",
                                    facecolor=bg_col, edgecolor=border_col, linewidth=2.2)
        ax.add_patch(box)
        # Step Number Badge
        badge = patches.Circle((x, 5.0), 0.42, facecolor=border_col, edgecolor='white', linewidth=1.5)
        ax.add_patch(badge)
        step_num = title.split()[1].replace(':', '')
        ax.text(x, 5.0, step_num, ha='center', va='center', color='black', fontsize=11, fontweight='bold')
        
        ax.text(x, 4.1, title, ha='center', va='center', color='white', fontsize=10.5, fontweight='bold')
        ax.text(x, 3.0, desc, ha='center', va='center', color='#e2e8f0', fontsize=8.8, multialignment='center')

    # Forward Pipeline Arrows
    for x_arr in [2.75, 5.35, 7.95, 10.55, 13.15]:
        ax.annotate('', xy=(x_arr + 0.45, 3.8), xytext=(x_arr, 3.8),
                    arrowprops=dict(facecolor='#38bdf8', edgecolor='#38bdf8', width=3.0, headwidth=9))
                    
    # Bottom Operational Use-Case Callout Box
    callout = patches.FancyBboxPatch((0.5, 0.4), 15.0, 1.2, boxstyle="round,pad=0.1",
                                    facecolor="#1e293b", edgecolor="#38bdf8", linewidth=1.5)
    ax.add_patch(callout)
    ax.text(8.0, 1.15, "OPERATIONAL USE CASES SERVED", ha='center', va='center', color='#38bdf8', fontsize=10.5, fontweight='bold')
    use_cases = "1. Pre-Flight Landing Site Selection (Artemis/ISRO)  •  2. Autonomous Hazard Detection & Avoidance (HDA) Descent Guidance  •  3. Rover Surface Traverse Navigation"
    ax.text(8.0, 0.72, use_cases, ha='center', va='center', color='#e2e8f0', fontsize=9.5)

    plt.tight_layout()
    plt.savefig("assets/process_flow_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated: assets/process_flow_diagram.png")

def generate_feature_showcase():
    from src.lunar_data import generate_lunar_surface
    from src.detector import LunarBoulderDetector
    from src.hazard_mapper import LunarHazardMapper
    
    img, gt_b, _ = generate_lunar_surface(width=800, height=800, gsd=0.5, random_seed=101)
    detector = LunarBoulderDetector(gsd=0.5, conf_threshold=0.35)
    detections = detector.detect(img)
    mapper = LunarHazardMapper(gsd=0.5, lander_footprint_m=4.0, critical_size_m=0.8)
    h_map, risk_score, rgb_overlay = mapper.generate_hazard_map(img.shape, detections)
    landing_site = mapper.find_best_landing_site(h_map)
    
    fig, axes = plt.subplots(1, 4, figsize=(20, 5), dpi=300)
    fig.patch.set_facecolor('#0f172a')
    
    # 1. Raw Orbiter Ingestion
    axes[0].imshow(img, cmap='gray')
    axes[0].set_title("1. Raw Lunar Orbiter Ingest\n(LROC NAC 0.5m/px)", color='#38bdf8', fontsize=12, fontweight='bold', pad=10)
    axes[0].axis('off')
    
    # 2. Boulder Detection Vector
    det_vis = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
    for d in detections:
        cx, cy = d['center']
        r = int(d['radius_px'])
        color = (239, 68, 68) if d['risk_category'] == 'CRITICAL' else ((234, 179, 8) if d['risk_category'] == 'MODERATE' else (56, 189, 248))
        cv2.circle(det_vis, (cx, cy), max(3, r), color, 2)
    axes[1].imshow(det_vis)
    axes[1].set_title(f"2. Sub-Meter Boulder Vector\n({len(detections)} Found, Conf > 35%)", color='#818cf8', fontsize=12, fontweight='bold', pad=10)
    axes[1].axis('off')
    
    # 3. 3-Tier Hazard Map
    blend = cv2.addWeighted(cv2.cvtColor(img, cv2.COLOR_GRAY2RGB), 0.5, rgb_overlay, 0.5, 0)
    axes[2].imshow(blend)
    axes[2].set_title("3. Autonomous 3-Tier Hazard Map\n(Green=Safe, Yellow=Caution, Red=Fatal)", color='#34d399', fontsize=12, fontweight='bold', pad=10)
    axes[2].axis('off')
    
    # 4. Landing Target & Rover Path
    site_vis = blend.copy()
    lx, ly = landing_site['center']
    lr = landing_site['radius_px']
    cv2.circle(site_vis, (lx, ly), lr, (255, 255, 0), 3)
    cv2.circle(site_vis, (lx, ly), 5, (255, 255, 0), -1)
    
    target_pt = (int(lx + 240) % 750, int(ly + 200) % 750)
    path = mapper.plan_rover_path(h_map, (lx, ly), target_pt)
    if len(path) > 1:
        for i in range(len(path) - 1):
            cv2.line(site_vis, path[i], path[i+1], (0, 255, 255), 3)
    axes[3].imshow(site_vis)
    axes[3].set_title(f"4. Safe Touchdown & Rover A*\n(Clearance: ±{landing_site['clearance_radius_m']}m)", color='#f59e0b', fontsize=12, fontweight='bold', pad=10)
    axes[3].axis('off')
    
    plt.tight_layout()
    plt.savefig("assets/feature_showcase.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated: assets/feature_showcase.png")

if __name__ == "__main__":
    generate_architecture_diagram()
    generate_process_flow_diagram()
    generate_feature_showcase()
    print("All diagrams generated successfully!")
