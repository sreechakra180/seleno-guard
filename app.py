"""
app.py - SELENO-GUARD: Autonomous Lunar Boulder Hazard Mapping & Landing Site Feasibility Dashboard.
Space Mission Control Interface built with Streamlit for real-time lunar orbiter image analysis.
"""

import streamlit as st
import numpy as np
import cv2
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image
import io
import os

from src.lunar_data import generate_lunar_surface
from src.detector import LunarBoulderDetector
from src.hazard_mapper import LunarHazardMapper

st.set_page_config(
    page_title="SELENO-GUARD | Lunar Boulder Hazard Mapper",
    page_icon="🌕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Space Theme CSS
st.markdown("""
<style>
    .main { background-color: #0b0f19; color: #f1f5f9; }
    .stMetric { background-color: #1e293b; border-radius: 8px; padding: 12px; border: 1px solid #334155; }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] { background-color: #1e293b; border-radius: 6px; color: #94a3b8; }
    .stTabs [aria-selected="true"] { background-color: #2563eb !important; color: white !important; font-weight: bold; }
    .title-banner { background: linear-gradient(90deg, #1e1b4b 0%, #0f172a 100%); padding: 18px; border-radius: 10px; border-left: 6px solid #38bdf8; margin-bottom: 20px; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="title-banner">
    <h1 style='margin:0; color:#38bdf8;'>🌕 SELENO-GUARD: Lunar Boulder Hazard Mapping Engine</h1>
    <p style='margin:4px 0 0 0; color:#cbd5e1; font-size:15px;'>
        Autonomous Computer Vision & Planetary Surface Hazard Assessment for Lunar Landers & Rovers (Problem Statement: SW-1)
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar Configuration
st.sidebar.image("https://images.unsplash.com/photo-1614728894747-a83421e2b9c9?w=400", caption="StarForge Hackathon - Software Track SW-1")
st.sidebar.header("🛰️ Mission & Sensor Telemetry")

preset = st.sidebar.selectbox(
    "Select Lunar Target Site:",
    [
        "Mare Tranquillitatis (Apollo 11)",
        "South Pole Shackleton (Artemis III)",
        "Shiv Shakti Point (Chandrayaan-3)",
        "Tycho Crater Ejecta Field",
        "Upload Custom Orbiter TIFF/PNG"
    ]
)

gsd = st.sidebar.slider("Ground Sampling Distance (m/px)", min_value=0.10, max_value=1.50, value=0.50, step=0.05,
                        help="LROC NAC standard = 0.50 m/px, Chandrayaan-2 OHRC = 0.25 m/px")

col_sb1, col_sb2 = st.sidebar.columns(2)
with col_sb1:
    sun_az = st.slider("Sun Azimuth (°)", 0, 360, 45, 15)
with col_sb2:
    sun_el = st.slider("Sun Elevation (°)", 10, 60, 25, 5)

st.sidebar.markdown("---")
st.sidebar.header("🛡️ Lander Clearance Specs")
lander_footprint = st.sidebar.slider("Lander Footpad Span (m)", 2.0, 8.0, 4.2, 0.2)
conf_thresh = st.sidebar.slider("Detection Confidence Threshold", 0.20, 0.80, 0.35, 0.05)
critical_diam = st.sidebar.slider("Fatal Boulder Threshold (m)", 0.40, 2.0, 0.80, 0.1)

# Generate or Load Data
@st.cache_data
def get_lunar_patch(site_name, seed):
    boulders_count = 50 if "Artemis" in site_name else (65 if "Tycho" in site_name else 40)
    craters_count = 8 if "Tycho" in site_name else 6
    img, gt_boulders, gt_craters = generate_lunar_surface(
        width=1024, height=1024, gsd=0.5,
        sun_azimuth_deg=45.0, sun_elevation_deg=25.0,
        num_boulders=boulders_count, num_craters=craters_count,
        random_seed=seed
    )
    return img, gt_boulders

if preset == "Upload Custom Orbiter TIFF/PNG":
    uploaded_file = st.sidebar.file_uploader("Upload Grayscale Orbiter Image", type=["png", "jpg", "jpeg", "tif"])
    if uploaded_file is not None:
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        raw_img = cv2.imdecode(file_bytes, cv2.IMREAD_GRAYSCALE)
        raw_img = cv2.resize(raw_img, (1024, 1024))
    else:
        raw_img, _ = get_lunar_patch("Mare Tranquillitatis", 101)
else:
    seed_map = {
        "Mare Tranquillitatis (Apollo 11)": 101,
        "South Pole Shackleton (Artemis III)": 202,
        "Shiv Shakti Point (Chandrayaan-3)": 303,
        "Tycho Crater Ejecta Field": 404
    }
    raw_img, gt_b = get_lunar_patch(preset, seed_map.get(preset, 101))

# Execute Pipeline
detector = LunarBoulderDetector(gsd=gsd, sun_azimuth_deg=sun_az, sun_elevation_deg=sun_el, conf_threshold=conf_thresh)
detections = detector.detect(raw_img)

mapper = LunarHazardMapper(gsd=gsd, lander_footprint_m=lander_footprint, critical_size_m=critical_diam)
hazard_map, risk_score, rgb_overlay = mapper.generate_hazard_map(raw_img.shape, detections)
landing_site = mapper.find_best_landing_site(hazard_map, min_radius_m=12.0)

# Top Metrics Row
m1, m2, m3, m4, m5 = st.columns(5)
total_boulders = len(detections)
critical_count = sum(1 for d in detections if d['risk_category'] == 'CRITICAL')
avg_diam = np.mean([d['diameter_m'] for d in detections]) if detections else 0.0
safe_pct = (np.sum(hazard_map == 0) / hazard_map.size) * 100.0
landing_clearance = landing_site['clearance_radius_m']

m1.metric("Boulders Detected", f"{total_boulders}", delta=f"{critical_count} critical")
m2.metric("Mean Boulder Size", f"{avg_diam:.2f} m", help="Calculated via GSD scaling")
m3.metric("Safe Terrain Area", f"{safe_pct:.1f}%", delta="Landing Feasible" if safe_pct > 65 else "Hazardous")
m4.metric("Landing Clearance", f"±{landing_clearance:.1f} m", delta=landing_site['status'])
m5.metric("GSD Resolution", f"{gsd:.2f} m/px", delta=f"{1024*gsd:.0f}m Field of View")

# Visual Display Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️ Terrain vs Multi-Tier Hazard Map",
    "🎯 Boulder Detections & Sizing Vector",
    "🚀 Optimal Landing Ellipse & Rover Traverse",
    "📊 Cumulative Size-Frequency Distribution (CSFD)"
])

with tab1:
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.subheader("Raw Orbiter Panchromatic Sensor Feed")
        st.image(raw_img, use_container_width=True, caption=f"Region: {preset} (1024x1024 px @ {gsd} m/px)")
        
    with col_t2:
        st.subheader("Autonomous 3-Tier Hazard Map")
        # Blend hazard overlay with grayscale
        blend = cv2.addWeighted(cv2.cvtColor(raw_img, cv2.COLOR_GRAY2RGB), 0.55, rgb_overlay, 0.45, 0)
        st.image(blend, use_container_width=True, caption="Green: Safe | Amber: Caution (Suspension limit) | Red: Critical Danger")

with tab2:
    st.subheader("Identified Boulders with Confidence & Photometric Shadow Sizing")
    det_vis = cv2.cvtColor(raw_img, cv2.COLOR_GRAY2RGB)
    
    for d in detections:
        cx, cy = d['center']
        r = int(d['radius_px'])
        color = (239, 68, 68) if d['risk_category'] == 'CRITICAL' else ((234, 179, 8) if d['risk_category'] == 'MODERATE' else (56, 189, 248))
        
        cv2.circle(det_vis, (cx, cy), max(3, r), color, 2)
        cv2.circle(det_vis, (cx, cy), 2, (255, 255, 255), -1)
        
        label = f"{d['diameter_m']:.1f}m ({int(d['confidence']*100)}%)"
        cv2.putText(det_vis, label, (cx + r + 3, cy + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.38, color, 1, cv2.LINE_AA)
        
    st.image(det_vis, use_container_width=True, caption="Detected Boulders (Bounding radius, physical diameter in meters, confidence score)")

with tab3:
    st.subheader("Automated Safe Landing Site Identification & Rover Traverse Plan")
    site_vis = cv2.cvtColor(raw_img, cv2.COLOR_GRAY2RGB)
    
    # Overlay Hazard map softly
    site_vis = cv2.addWeighted(site_vis, 0.65, rgb_overlay, 0.35, 0)
    
    # Draw Landing Ellipse / Circle
    lx, ly = landing_site['center']
    lr = landing_site['radius_px']
    cv2.circle(site_vis, (lx, ly), lr, (0, 255, 255), 3)
    cv2.circle(site_vis, (lx, ly), 5, (0, 255, 255), -1)
    
    # Crosshair
    cv2.line(site_vis, (lx - 18, ly), (lx + 18, ly), (0, 255, 255), 2)
    cv2.line(site_vis, (lx, ly - 18), (lx, ly + 18), (0, 255, 255), 2)
    
    cv2.putText(site_vis, f"OPTIMAL TOUCHDOWN TARGET (Clearance: {landing_site['clearance_radius_m']}m)",
                (lx - 120, ly - lr - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 2)
                
    # Plan Rover Path from landing site to scientific target
    target_pt = (int(lx + 320) % 950, int(ly + 280) % 950)
    path = mapper.plan_rover_path(hazard_map, (lx, ly), target_pt)
    
    if len(path) > 1:
        for i in range(len(path) - 1):
            cv2.line(site_vis, path[i], path[i+1], (56, 189, 248), 3)
        cv2.circle(site_vis, target_pt, 8, (255, 0, 255), -1)
        cv2.putText(site_vis, "SCIENCE WAYPOINT", (target_pt[0] + 12, target_pt[1] + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 0, 255), 2)
        
    st.image(site_vis, use_container_width=True, caption="Cyan crosshair: Inscribed Safe Landing Zone | Blue curve: A* Collision-Free Rover Route")

with tab4:
    st.subheader("Planetary Geomorphology: Cumulative Size-Frequency Distribution (CSFD)")
    bins, counts = mapper.compute_size_frequency_distribution(detections, area_km2=(1024*gsd*1024*gsd)/1e6)
    
    fig, ax = plt.subplots(figsize=(10, 4), dpi=200)
    fig.patch.set_facecolor('#0b0f19')
    ax.set_facecolor('#1e293b')
    
    ax.plot(bins, counts, marker='s', color='#38bdf8', linewidth=2.5, label='SELENO-GUARD Detections')
    if counts:
        ref_shoemaker = [counts[0] * (b / bins[0])**(-2.2) for b in bins]
        ax.plot(bins, ref_shoemaker, linestyle='--', color='#f59e0b', linewidth=2, label='Shoemaker Lunar Benchmark N(D) ~ D^-2.2')
        
    ax.set_yscale('log')
    ax.set_xlabel("Boulder Diameter D (meters)", color='white', fontsize=11, fontweight='bold')
    ax.set_ylabel("Cumulative Number per km²", color='white', fontsize=11, fontweight='bold')
    ax.tick_params(colors='white')
    ax.grid(True, which="both", linestyle="--", alpha=0.3)
    ax.legend(facecolor='#1e293b', edgecolor='white', labelcolor='white')
    
    st.pyplot(fig)
    plt.close()

# Export Section
st.markdown("---")
st.subheader("📥 Mission Telemetry & Hazard Report Export")
col_exp1, col_exp2 = st.columns(2)

df_report = pd.DataFrame([{
    'Boulder_ID': i + 1,
    'X_Pixel': d['center'][0],
    'Y_Pixel': d['center'][1],
    'Diameter_m': d['diameter_m'],
    'Height_m': d['height_m'],
    'Shadow_px': d['shadow_len_px'],
    'Confidence': d['confidence'],
    'Risk_Class': d['risk_category']
} for i, d in enumerate(detections)])

with col_exp1:
    csv_data = df_report.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📄 Download Boulder Catalog (CSV)",
        data=csv_data,
        file_name=f"lunar_boulder_catalog_{preset.split()[0]}.csv",
        mime="text/csv"
    )

with col_exp2:
    st.dataframe(df_report.head(6), use_container_width=True)
