"""
lunar_data.py - High-Fidelity Lunar Surface Image Generation & LROC/OHRC Patch Simulation.
Simulates realistic lunar regolith, impact craters, and boulders with solar shadow geometry.
"""

import numpy as np
import cv2
import os

def generate_lunar_surface(
    width=1024,
    height=1024,
    gsd=0.5, # meters per pixel (LROC NAC resolution)
    sun_azimuth_deg=45.0,
    sun_elevation_deg=25.0,
    num_boulders=45,
    num_craters=8,
    random_seed=42
):
    """
    Generates a photorealistic synthetic lunar orbiter image patch with accurate
    solar illumination, crater morphology, boulder distributions, and shadow casting.
    
    Returns:
        image: uint8 grayscale lunar image (H, W)
        boulders: list of dicts with boulder ground truth (x, y, radius_px, diameter_m, height_m, shadow_length_px)
        craters: list of dicts with crater ground truth
    """
    np.random.seed(random_seed)
    
    # 1. Base Regolith Fractal Texture (Perlin/Fractal Brownian Motion approximation)
    base = np.zeros((height, width), dtype=np.float32)
    scales = [256, 128, 64, 32, 16, 8, 4]
    weights = [0.4, 0.25, 0.15, 0.1, 0.05, 0.03, 0.02]
    
    for s, w in zip(scales, weights):
        rand_grid = np.random.randn(height // s + 2, width // s + 2).astype(np.float32)
        resized = cv2.resize(rand_grid, (width, height), interpolation=cv2.INTER_CUBIC)
        base += w * resized
        
    # Normalize base regolith albedo to lunar grey range (approx DN 90 - 160)
    base = (base - base.min()) / (base.max() - base.min() + 1e-6)
    regolith = (base * 50 + 110).astype(np.float32)
    
    # Sun direction vector
    sun_az_rad = np.radians(sun_azimuth_deg)
    sun_el_rad = np.radians(sun_elevation_deg)
    dx_shadow = np.cos(sun_az_rad)
    dy_shadow = np.sin(sun_az_rad)
    tan_el = np.tan(sun_el_rad) # shadow_len = height / tan_el
    
    # 2. Add Craters
    craters = []
    for _ in range(num_craters):
        cx = np.random.randint(int(width * 0.1), int(width * 0.9))
        cy = np.random.randint(int(height * 0.1), int(height * 0.9))
        cr = np.random.uniform(20, 110) # crater radius in pixels
        craters.append({'x': cx, 'y': cy, 'radius': cr})
        
        # Crater bowl and raised rim
        y_coords, x_coords = np.ogrid[:height, :width]
        dist_sq = (x_coords - cx)**2 + (y_coords - cy)**2
        dist = np.sqrt(dist_sq)
        
        # Depression inside crater
        inside_mask = dist <= cr
        depth_factor = np.clip(1.0 - (dist / cr)**2, 0, 1)
        regolith[inside_mask] -= depth_factor[inside_mask] * 40.0
        
        # Shadow on inner illuminated wall
        shadow_dist = (x_coords - cx) * dx_shadow + (y_coords - cy) * dy_shadow
        inner_shadow = inside_mask & (shadow_dist < 0)
        regolith[inner_shadow] -= 35.0
        
        # Bright illuminated rim
        rim_mask = (dist > cr * 0.85) & (dist < cr * 1.25) & (shadow_dist > 0)
        regolith[rim_mask] += 30.0

    # 3. Add Boulders following Cumulative Size-Frequency Distribution (Power-law)
    # Most boulders are small, few are large
    boulders = []
    # Diameters follow power law distribution D ~ Pareto/Zipf
    diameters_m = np.random.pareto(a=1.8, size=num_boulders * 3) + 0.3
    diameters_m = diameters_m[diameters_m < 8.0][:num_boulders]
    diameters_m = np.sort(diameters_m)[::-1] # Largest to smallest
    
    for d_m in diameters_m:
        d_px = d_m / gsd
        r_px = max(2.0, d_px / 2.0)
        
        bx = np.random.randint(int(width * 0.08), int(width * 0.92))
        by = np.random.randint(int(height * 0.08), int(height * 0.92))
        
        # Boulder height (typically 0.4 to 0.7 of diameter for lunar boulders)
        height_m = d_m * np.random.uniform(0.45, 0.65)
        height_px = height_m / gsd
        shadow_len_px = height_px / tan_el
        
        boulders.append({
            'x': float(bx),
            'y': float(by),
            'radius_px': float(r_px),
            'diameter_m': float(d_m),
            'height_m': float(height_m),
            'shadow_len_px': float(shadow_len_px)
        })
        
        # Draw cast shadow (elongated dark polygon in opposite direction of sun)
        # Shadow starts at boulder center and extends along (dx_shadow, dy_shadow)
        shadow_tip_x = int(bx + shadow_len_px * dx_shadow)
        shadow_tip_y = int(by + shadow_len_px * dy_shadow)
        
        # Perpendicular vector for shadow width
        perp_x = -dy_shadow * r_px * 0.9
        perp_y = dx_shadow * r_px * 0.9
        
        shadow_pts = np.array([
            [bx + perp_x, by + perp_y],
            [bx - perp_x, by - perp_y],
            [shadow_tip_x - perp_x * 0.5, shadow_tip_y - perp_y * 0.5],
            [shadow_tip_x + perp_x * 0.5, shadow_tip_y + perp_y * 0.5]
        ], dtype=np.int32)
        
        cv2.fillConvexPoly(regolith, shadow_pts, color=20.0) # Deep shadow
        
        # Draw boulder body (bright illuminated sun-facing facet + core)
        y_b, x_b = np.ogrid[:height, :width]
        b_dist = np.sqrt((x_b - bx)**2 + (y_b - by)**2)
        b_mask = b_dist <= r_px
        
        # Boulder albedo is slightly brighter than background regolith + high reflectance on illuminated side
        regolith[b_mask] = 160.0
        
        # Sun-facing highlight
        sun_facing = b_mask & (((x_b - bx) * (-dx_shadow) + (y_b - by) * (-dy_shadow)) > 0)
        regolith[sun_facing] = 230.0

    # 4. Add sensor shot noise and micro-crater blur
    regolith = np.clip(regolith, 5, 250)
    noise = np.random.normal(0, 3.5, (height, width))
    image = np.clip(regolith + noise, 0, 255).astype(np.uint8)
    
    return image, boulders, craters

if __name__ == "__main__":
    os.makedirs("data/samples", exist_ok=True)
    for site, seed in [("Apollo11_MareTranquillitatis", 101), ("Artemis_SouthPole_Shackleton", 202), ("Chandrayaan3_ShivShakti", 303)]:
        img, b_list, c_list = generate_lunar_surface(random_seed=seed, num_boulders=50)
        cv2.imwrite(f"data/samples/{site}.png", img)
        print(f"Generated sample dataset: {site} ({len(b_list)} boulders, {len(c_list)} craters)")
