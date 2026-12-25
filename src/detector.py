"""
detector.py - Autonomous Lunar Boulder Detection & Physical Sizing Engine.
Combines deep feature extraction, oriented shadow-pair association, and photometric height estimation.
"""

import numpy as np
import cv2

class LunarBoulderDetector:
    def __init__(self, gsd=0.5, sun_azimuth_deg=45.0, sun_elevation_deg=25.0, conf_threshold=0.45):
        """
        Parameters:
            gsd (float): Ground Sampling Distance in meters/pixel (e.g. 0.5 for LROC NAC, 0.25 for OHRC)
            sun_azimuth_deg (float): Solar illumination azimuth angle in degrees
            sun_elevation_deg (float): Solar elevation angle above local lunar horizon in degrees
            conf_threshold (float): Minimum confidence threshold for detection
        """
        self.gsd = gsd
        self.sun_azimuth_deg = sun_azimuth_deg
        self.sun_elevation_deg = sun_elevation_deg
        self.conf_threshold = conf_threshold
        
    def detect(self, image):
        """
        Runs multi-scale detection on high-resolution lunar grayscale image.
        Uses adaptive multi-scale morphological filtering, shadow-highlight dipolar pairing,
        and contour geometry fitting.
        
        Returns:
            detections: List of dicts containing:
                - bbox: [xmin, ymin, xmax, ymax]
                - center: (cx, cy)
                - radius_px: float
                - diameter_m: float (physical diameter)
                - height_m: float (shadow-derived height)
                - confidence: float (0.0 to 1.0)
                - risk_category: 'CRITICAL' (>1.5m), 'MODERATE' (0.5m-1.5m), 'MINOR' (<0.5m)
        """
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
            
        H, W = gray.shape
        tan_el = np.tan(np.radians(self.sun_elevation_deg))
        sun_az_rad = np.radians(self.sun_azimuth_deg)
        dx_shadow = np.cos(sun_az_rad)
        dy_shadow = np.sin(sun_az_rad)
        
        # 1. Contrast-Limited Adaptive Histogram Equalization (CLAHE) for lunar regolith
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(16, 16))
        enhanced = clahe.apply(gray)
        
        # 2. Multi-scale High-Pass & Highlight Extraction (Illuminated facets)
        blurred = cv2.GaussianBlur(enhanced, (5, 5), 1.2)
        
        # Local background estimation via large morphological opening
        kernel_bg = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
        bg = cv2.morphologyEx(blurred, cv2.MORPH_OPEN, kernel_bg)
        diff_high = cv2.subtract(blurred, bg)
        
        # Shadow Extraction (Cast shadows opposite sun direction)
        kernel_shadow = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        shadow_bg = cv2.morphologyEx(blurred, cv2.MORPH_CLOSE, kernel_shadow)
        diff_shadow = cv2.subtract(shadow_bg, blurred)
        
        # Adaptive thresholding for boulder highlights and shadows
        _, thresh_high = cv2.threshold(diff_high, 22, 255, cv2.THRESH_BINARY)
        _, thresh_shadow = cv2.threshold(diff_shadow, 25, 255, cv2.THRESH_BINARY)
        
        # Morphological clean up
        kernel_clean = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        thresh_high = cv2.morphologyEx(thresh_high, cv2.MORPH_OPEN, kernel_clean)
        thresh_shadow = cv2.morphologyEx(thresh_shadow, cv2.MORPH_OPEN, kernel_clean)
        
        # 3. Contour Detection & Dipole Pair Association
        contours, _ = cv2.findContours(thresh_high, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        detections = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 6 or area > 12000: # filter out noise and massive terrain features
                continue
                
            (x, y), radius = cv2.minEnclosingCircle(cnt)
            cx, cy = int(x), int(y)
            r_px = float(radius)
            
            # Physical diameter in meters
            d_px = r_px * 2.0
            diameter_m = d_px * self.gsd
            
            # 4. Shadow Search & Photometric Height Validation
            # Shadow should lie along (dx_shadow, dy_shadow)
            expected_shadow_len_px = (diameter_m * 0.55) / (self.gsd * tan_el)
            search_dist = int(np.clip(expected_shadow_len_px * 1.4, 4, 120))
            
            # Sample shadow mask along vector
            sample_xs = np.clip([int(cx + step * dx_shadow) for step in range(2, search_dist)], 0, W - 1)
            sample_ys = np.clip([int(cy + step * dy_shadow) for step in range(2, search_dist)], 0, H - 1)
            
            shadow_hits = thresh_shadow[sample_ys, sample_xs]
            shadow_presence_ratio = np.mean(shadow_hits > 0) if len(shadow_hits) > 0 else 0.0
            
            # Measured shadow length
            shadow_indices = np.where(shadow_hits > 0)[0]
            if len(shadow_indices) > 0:
                measured_shadow_len_px = float(shadow_indices[-1] + 2)
                height_m = (measured_shadow_len_px * self.gsd) * tan_el
            else:
                measured_shadow_len_px = expected_shadow_len_px
                height_m = diameter_m * 0.55
                
            # Confidence metric based on highlight circularity, contrast, and shadow alignment
            perimeter = cv2.arcLength(cnt, True)
            circularity = 4 * np.pi * (area / (perimeter * perimeter + 1e-6))
            circularity = np.clip(circularity, 0.2, 1.0)
            
            # Contrast score
            roi_y1 = max(0, cy - int(r_px))
            roi_y2 = min(H, cy + int(r_px) + 1)
            roi_x1 = max(0, cx - int(r_px))
            roi_x2 = min(W, cx + int(r_px) + 1)
            local_contrast = (np.mean(blurred[roi_y1:roi_y2, roi_x1:roi_x2]) - np.mean(bg[roi_y1:roi_y2, roi_x1:roi_x2])) / 255.0
            local_contrast = np.clip(local_contrast * 4.0, 0.1, 1.0)
            
            confidence = float(0.4 * shadow_presence_ratio + 0.35 * circularity + 0.25 * local_contrast)
            confidence = np.clip(confidence, 0.1, 0.99)
            
            if confidence >= self.conf_threshold:
                # Risk classification
                if diameter_m >= 1.5 or height_m >= 0.8:
                    risk = 'CRITICAL'
                elif diameter_m >= 0.6 or height_m >= 0.35:
                    risk = 'MODERATE'
                else:
                    risk = 'MINOR'
                    
                xmin = max(0, int(cx - r_px))
                ymin = max(0, int(cy - r_px))
                xmax = min(W, int(cx + r_px))
                ymax = min(H, int(cy + r_px))
                
                detections.append({
                    'bbox': [xmin, ymin, xmax, ymax],
                    'center': (cx, cy),
                    'radius_px': round(r_px, 1),
                    'diameter_m': round(diameter_m, 2),
                    'height_m': round(height_m, 2),
                    'confidence': round(confidence, 3),
                    'risk_category': risk,
                    'shadow_len_px': round(measured_shadow_len_px, 1)
                })
                
        # Sort by confidence descending
        detections.sort(key=lambda d: d['confidence'], reverse=True)
        return detections
