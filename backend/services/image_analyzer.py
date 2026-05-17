"""Image analysis service for extracting economic signals from store images"""
import io
import base64
from typing import List, Tuple
import cv2
import numpy as np
from PIL import Image
import logging

logger = logging.getLogger(__name__)


class ImageAnalyzer:
    """Analyzes store images to extract economic signals"""
    
    def __init__(self):
        self.min_image_size = (480, 360)
        self.quality_threshold = 0.3
    
    def analyze_images(self, image_files: List) -> dict:
        """
        Analyze multiple images from store.
        
        Args:
            image_files: List of uploaded image files
            
        Returns:
            Dictionary containing analysis results
        """
        if not image_files or len(image_files) == 0:
            raise ValueError("At least one image is required")
        
        if len(image_files) > 4:
            logger.warning(f"More than 4 images provided. Using first 4.")
            image_files = image_files[:4]
        
        analyses = []
        for image_file in image_files:
            try:
                analysis = self._analyze_single_image(image_file)
                analyses.append(analysis)
            except Exception as e:
                logger.error(f"Error analyzing image: {e}")
                raise
        
        # Aggregate results from multiple images
        aggregated = self._aggregate_analyses(analyses)
        
        return aggregated
    
    def _analyze_single_image(self, image_file) -> dict:
        """Analyze a single image file"""
        # Read image from uploaded file
        image_bytes = image_file.file.read()
        image_file.file.seek(0)
        
        # Convert to OpenCV format
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise ValueError("Could not decode image file")
        
        # Convert BGR to RGB for consistency
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Extract features
        sdi = self._calculate_shelf_density_index(image_rgb)
        sku_score = self._calculate_sku_diversity(image_rgb)
        inventory_range = self._estimate_inventory_value(image_rgb)
        refill_signal = self._detect_refill_signal(image_rgb)
        condition_score = self._calculate_store_condition(image_rgb)
        quality_score = self._calculate_image_quality(image_rgb)
        
        return {
            "shelf_density_index": sdi,
            "sku_diversity_score": sku_score,
            "inventory_value_range": inventory_range,
            "refill_signal_score": refill_signal,
            "store_condition_score": condition_score,
            "image_quality_score": quality_score,
        }
    
    def _calculate_shelf_density_index(self, image: np.ndarray) -> float:
        """
        Calculate Shelf Density Index (SDI).
        Occupied pixels / total pixels -> 0-100
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Apply threshold to detect occupied areas
        # Empty shelves are lighter, products are darker
        _, binary = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY_INV)
        
        # Calculate occupied pixels ratio
        occupied_pixels = cv2.countNonZero(binary)
        total_pixels = binary.shape[0] * binary.shape[1]
        
        sdi = (occupied_pixels / total_pixels) * 100
        
        # Clamp between 0 and 100
        return min(max(sdi, 0), 100)
    
    def _calculate_sku_diversity(self, image: np.ndarray) -> float:
        """
        Estimate SKU diversity by detecting color transitions.
        Assumes different products have different colors.
        """
        # Convert to HSV for better color separation
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        # Quantize hue channel to detect color categories
        hue = hsv[:, :, 0]
        
        # Create histogram of hue values (16 bins for product categories)
        hist = cv2.calcHist([hue], [0], None, [16], [0, 180])
        
        # Count bins with significant presence (>2% of pixels)
        threshold = (image.shape[0] * image.shape[1] * 0.02)
        significant_colors = np.sum(hist > threshold)
        
        # Scale to 0-100 (max 16 colors)
        sku_score = (significant_colors / 16) * 100
        
        return min(max(sku_score, 0), 100)
    
    def _estimate_inventory_value(self, image: np.ndarray) -> Tuple[float, float]:
        """
        Estimate inventory value range based on visible shelf area and density.
        Returns (min_value, max_value) in INR.
        """
        # Estimate based on shelf density and image analysis
        sdi = self._calculate_shelf_density_index(image)
        
        # Base inventory value correlations
        # Low SDI (sparse) -> lower value.
        # High SDI (packed) -> higher value.
        min_value = 5000 + (sdi * 500)  # INR 5k to INR 55k minimum.
        max_value = 15000 + (sdi * 1000)  # INR 15k to INR 115k maximum.
        
        return (min_value, max_value)
    
    def _detect_refill_signal(self, image: np.ndarray) -> float:
        """
        Detect refill signals: fresh vs overstocked shelves.
        Scores the recency of restocking.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Detect edges to identify product organization
        edges = cv2.Canny(gray, 50, 150)
        
        # Count edge density (organized products have clear edges)
        edge_pixels = cv2.countNonZero(edges)
        total_pixels = edges.shape[0] * edges.shape[1]
        edge_ratio = (edge_pixels / total_pixels) * 100
        
        # High edge ratio suggests organized, freshly restocked
        # Low edge ratio suggests overstocked, unorganized
        refill_score = min(edge_ratio * 2, 100)  # Scale to 0-100
        
        return refill_score
    
    def _calculate_store_condition(self, image: np.ndarray) -> float:
        """
        Calculate store condition score (cleanliness, maintenance).
        Based on brightness and color consistency.
        """
        # Convert to LAB color space for better lighting analysis
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        
        # Analyze L channel (brightness/cleanliness)
        l_channel = lab[:, :, 0]
        
        # Calculate variance (high variance = poor condition)
        brightness_variance = cv2.Laplacian(l_channel, cv2.CV_64F).var()
        
        # Normalize variance to 0-100 score
        # Lower variance = better (cleaner, more organized)
        condition_score = max(100 - (brightness_variance / 10), 0)
        
        return min(condition_score, 100)
    
    def _calculate_image_quality(self, image: np.ndarray) -> float:
        """
        Calculate image quality score.
        Considers blur, brightness, and size.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Check for blur using Laplacian variance
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        blur_score = min(laplacian_var / 50, 100)  # Higher variance = less blur
        
        # Check brightness
        mean_brightness = gray.mean()
        brightness_score = 100 if 50 < mean_brightness < 200 else 50
        
        # Check resolution
        height, width = image.shape[:2]
        resolution_score = 100 if (height >= 360 and width >= 480) else 70
        
        # Combine scores
        quality_score = (blur_score * 0.5 + brightness_score * 0.3 + resolution_score * 0.2)
        
        return min(max(quality_score, 0), 100)
    
    def _aggregate_analyses(self, analyses: List[dict]) -> dict:
        """
        Aggregate results from multiple image analyses.
        Uses averages and ranges.
        """
        if not analyses:
            raise ValueError("No valid image analyses")
        
        # Average metrics across images
        avg_sdi = np.mean([a["shelf_density_index"] for a in analyses])
        avg_sku = np.mean([a["sku_diversity_score"] for a in analyses])
        avg_condition = np.mean([a["store_condition_score"] for a in analyses])
        avg_refill = np.mean([a["refill_signal_score"] for a in analyses])
        avg_quality = np.mean([a["image_quality_score"] for a in analyses])
        
        # Inventory value ranges
        inv_ranges = [a["inventory_value_range"] for a in analyses]
        inventory_min = min([r[0] for r in inv_ranges])
        inventory_max = max([r[1] for r in inv_ranges])
        
        # Detect inconsistencies
        sdi_values = [a["shelf_density_index"] for a in analyses]
        sdi_std = np.std(sdi_values) if len(sdi_values) > 1 else 0
        inconsistency_detected = sdi_std > 20  # High variance indicates inconsistency
        
        # Determine severity
        if inconsistency_detected:
            if sdi_std > 35:
                inconsistency_severity = "high"
            elif sdi_std > 25:
                inconsistency_severity = "medium"
            else:
                inconsistency_severity = "low"
        else:
            inconsistency_severity = "none"
        
        return {
            "shelf_density_index": avg_sdi,
            "sku_diversity_score": avg_sku,
            "inventory_value_range": (inventory_min, inventory_max),
            "refill_signal_score": avg_refill,
            "store_condition_score": avg_condition,
            "image_quality_score": avg_quality,
            "inconsistency_detected": inconsistency_detected,
            "inconsistency_severity": inconsistency_severity,
        }
