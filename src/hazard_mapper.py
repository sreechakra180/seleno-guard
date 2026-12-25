"""
hazard_mapper.py - Multi-Tier Lunar Surface Hazard Mapping, Landing Site Evaluation, and Rover Pathfinding.
Generates Safe/Caution/Unsafe classification based on lander footpad clearance and spatial density.
"""

import numpy as np
import cv2
import heapq

class LunarHazardMapper:
    def __init__(self, gsd=0.5, lander_footprint_m=4.0, critical_size_m=0.8, caution_size_m=0.35):
        """
        Parameters:
            gsd (float): Ground Sampling Distance (m/pixel)
            lander_footprint_m (float): Diameter of lander footpad perimeter (e.g. 4.0m for Chandrayaan-3 / CLPS)
            critical_size_m (float): Boulder height/diameter fatal to lander leg (Unsafe threshold)
            caution_size_m (float): Boulder size causing rover clearance/suspension issues (Caution threshold)
        """
        self.gsd = gsd
        self.lander_footprint_m = lander_footprint_m
        self.critical_size_m = critical_size_m
        self.caution_size_m = caution_size_m
        self.footprint_px = int(lander_footprint_m / gsd)
        
    def generate_hazard_map(self, image_shape, detections, safety_margin=1.5):
        """
        Builds a continuous risk score map and discrete 3-tier classification:
        0: SAFE (Green)
        1: CAUTION (Yellow)
        2: UNSAFE (Red)
        
        Returns:
            hazard_map: (H, W) uint8 array [0=Safe, 1=Caution, 2=Unsafe]
            risk_score: (H, W) float32 array normalized [0.0, 1.0]
            rgb_overlay: (H, W, 3) uint8 image for display
        """
        H, W = image_shape[:2]
        risk_score = np.zeros((H, W), dtype=np.float32)
        
        # Influence radius based on lander footprint and safety buffer
        buffer_px = int((self.lander_footprint_m * safety_margin) / self.gsd)
        
        # Accumulate risk fields around boulders
        for d in detections:
            cx, cy = d['center']
            diam = d['diameter_m']
            ht = d['height_m']
            
            # Severity weight
            if diam >= self.critical_size_m or ht >= (self.critical_size_m * 0.5):
                weight = 1.0
                r_influence = int(buffer_px * 1.4)
            elif diam >= self.caution_size_m:
                weight = 0.55
                r_influence = int(buffer_px * 0.9)
            else:
                weight = 0.25
                r_influence = int(buffer_px * 0.5)
                
            # Draw Gaussian splash for spatial influence
            y1 = max(0, cy - r_influence)
            y2 = min(H, cy + r_influence + 1)
            x1 = max(0, cx - r_influence)
            x2 = min(W, cx + r_influence + 1)
            
            y_grid, x_grid = np.ogrid[y1:y2, x1:x2]
            dist_sq = (x_grid - cx)**2 + (y_grid - cy)**2
            sigma = max(2.0, r_influence / 2.5)
            gaussian = np.exp(-dist_sq / (2.0 * sigma**2)) * weight
            
            risk_score[y1:y2, x1:x2] = np.maximum(risk_score[y1:y2, x1:x2], gaussian)
            
        risk_score = np.clip(risk_score, 0.0, 1.0)
        
        # Segment into 3 tiers:
        # Safe: risk < 0.2
        # Caution: 0.2 <= risk < 0.6
        # Unsafe: risk >= 0.6
        hazard_map = np.zeros((H, W), dtype=np.uint8)
        hazard_map[(risk_score >= 0.2) & (risk_score < 0.6)] = 1 # CAUTION
        hazard_map[risk_score >= 0.6] = 2 # UNSAFE
        
        # Color overlay (BGR format for OpenCV / RGB for display)
        # Safe = Green [34, 197, 94]
        # Caution = Amber/Yellow [234, 179, 8]
        # Unsafe = Bright Red [239, 68, 68]
        rgb_overlay = np.zeros((H, W, 3), dtype=np.uint8)
        rgb_overlay[hazard_map == 0] = [34, 197, 94]   # Green
        rgb_overlay[hazard_map == 1] = [234, 179, 8]   # Yellow
        rgb_overlay[hazard_map == 2] = [239, 68, 68]   # Red
        
        return hazard_map, risk_score, rgb_overlay

    def find_best_landing_site(self, hazard_map, min_radius_m=15.0):
        """
        Finds the optimal landing target (Largest Inscribed Circle in Safe Zone)
        using Distance Transform on the safe mask.
        
        Returns:
            best_center: (x, y)
            clearance_radius_m: float
            safe_ellipse_coords: dict (center, axes, angle)
        """
        safe_mask = (hazard_map == 0).astype(np.uint8) * 255
        
        # Distance to closest hazard
        dist_transform = cv2.distanceTransform(safe_mask, cv2.DIST_L2, 5)
        
        # Find maximum clearance point away from image borders
        border_cut = int(20 / self.gsd)
        dist_inner = dist_transform[border_cut:-border_cut, border_cut:-border_cut]
        
        if dist_inner.size == 0 or np.max(dist_inner) == 0:
            # Fallback to entire image max
            _, max_val, _, max_loc = cv2.minMaxLoc(dist_transform)
            cx, cy = max_loc
        else:
            _, max_val, _, max_loc = cv2.minMaxLoc(dist_inner)
            cx, cy = max_loc[0] + border_cut, max_loc[1] + border_cut
            
        clearance_radius_m = max_val * self.gsd
        
        landing_site = {
            'center': (int(cx), int(cy)),
            'clearance_radius_m': round(float(clearance_radius_m), 2),
            'radius_px': int(max_val),
            'status': 'RECOMMENDED' if clearance_radius_m >= min_radius_m else 'MARGINAL'
        }
        return landing_site

    def plan_rover_path(self, hazard_map, start_pt, end_pt):
        """
        A* algorithm to find an optimal low-risk traverse route for a lunar rover.
        Avoids Red (Unsafe) zones and minimizes crossing Yellow (Caution) zones.
        """
        H, W = hazard_map.shape
        
        # Downscale for fast routing
        scale = 4
        h_small, w_small = H // scale, W // scale
        small_hazard = cv2.resize(hazard_map, (w_small, h_small), interpolation=cv2.INTER_NEAREST)
        
        start = (start_pt[1] // scale, start_pt[0] // scale) # (r, c)
        goal = (end_pt[1] // scale, end_pt[0] // scale)
        
        # Priority queue for A*
        open_set = []
        heapq.heappush(open_set, (0, start))
        came_from = {}
        g_score = {start: 0}
        
        def heuristic(a, b):
            return np.sqrt((a[0] - b[0])**2 + (a[1] - b[1])**2)
            
        found = False
        while open_set:
            current_f, current = heapq.heappop(open_set)
            
            if current == goal or heuristic(current, goal) < 2:
                found = True
                goal = current
                break
                
            r, c = current
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < h_small and 0 <= nc < w_small:
                    cell_hazard = small_hazard[nr, nc]
                    if cell_hazard == 2: # Unsafe: impassable
                        continue
                    # Step cost: normal = 1.0, caution = 8.0
                    step_cost = (1.414 if dr != 0 and dc != 0 else 1.0) * (8.0 if cell_hazard == 1 else 1.0)
                    tentative_g = g_score[current] + step_cost
                    
                    neighbor = (nr, nc)
                    if tentative_g < g_score.get(neighbor, float('inf')):
                        came_from[neighbor] = current
                        g_score[neighbor] = tentative_g
                        f_score = tentative_g + heuristic(neighbor, goal)
                        heapq.heappush(open_set, (f_score, neighbor))
                        
        if not found:
            return []
            
        # Reconstruct path
        path = []
        curr = goal
        while curr in came_from:
            path.append((curr[1] * scale, curr[0] * scale)) # (x, y)
            curr = came_from[curr]
        path.append((start_pt[0], start_pt[1]))
        path.reverse()
        return path

    @staticmethod
    def compute_size_frequency_distribution(detections, area_km2=0.25):
        """
        Calculates the Cumulative Size-Frequency Distribution (CSFD):
        Number of boulders per km^2 with diameter >= D (m).
        Follows Shoemaker's lunar cumulative power law: N(D) = k * D^(-b)
        """
        if not detections:
            return [], []
            
        diams = np.array([d['diameter_m'] for d in detections])
        diams = np.sort(diams)
        
        bins = np.linspace(0.4, max(4.0, np.max(diams)), 25)
        cumulative_counts = []
        for b in bins:
            count = np.sum(diams >= b)
            density_per_km2 = count / area_km2
            cumulative_counts.append(density_per_km2)
            
        return bins.tolist(), cumulative_counts
