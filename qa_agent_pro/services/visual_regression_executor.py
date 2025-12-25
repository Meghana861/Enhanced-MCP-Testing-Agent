"""
Visual Regression Executor
Advanced visual regression testing with AI-powered comparison
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imagehash
from skimage.metrics import structural_similarity as ssim
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import json
import os
from pathlib import Path

class VisualRegressionExecutor:
    """
    Advanced visual regression testing with multiple comparison algorithms
    """
    
    def __init__(self, baseline_dir: str = "golden_images", output_dir: str = "visual_test_results"):
        """
        Initialize the visual regression executor
        
        Args:
            baseline_dir: Directory containing baseline images
            output_dir: Directory for test results and diff images
        """
        self.baseline_dir = Path(baseline_dir)
        self.output_dir = Path(output_dir)
        self.baseline_dir.mkdir(exist_ok=True)
        self.output_dir.mkdir(exist_ok=True)
        
        self.comparison_results = []
        self.threshold_settings = {
            'ssim_threshold': 0.95,      # Structural similarity threshold
            'pixel_threshold': 0.02,     # Pixel difference threshold (2%)
            'hash_threshold': 5,         # Perceptual hash threshold
            'mse_threshold': 100         # Mean squared error threshold
        }
    
    def capture_baseline(self, page_url: str, screenshot_name: str, 
                        viewport_size: Tuple[int, int] = (1920, 1080)) -> str:
        """
        Capture a baseline screenshot for future comparisons
        
        Args:
            page_url: URL of the page to capture
            screenshot_name: Name for the baseline image
            viewport_size: Browser viewport size
            
        Returns:
            Path to saved baseline image
        """
        try:
            # This would integrate with Selenium WebDriver for actual screenshot capture
            # For now, providing the structure and placeholder
            
            baseline_path = self.baseline_dir / f"{screenshot_name}_baseline.png"
            
            # Placeholder for actual screenshot capture
            # In real implementation, this would use Selenium WebDriver
            
            logging.info(f"Baseline captured: {baseline_path}")
            return str(baseline_path)
            
        except Exception as e:
            logging.error(f"Failed to capture baseline: {str(e)}")
            raise
    
    def perform_visual_comparison(self, current_screenshot: str, baseline_name: str,
                                test_name: str = None) -> Dict[str, Any]:
        """
        Perform comprehensive visual comparison between current and baseline images
        
        Args:
            current_screenshot: Path to current screenshot
            baseline_name: Name of baseline image to compare against
            test_name: Optional test name for reporting
            
        Returns:
            Detailed comparison results
        """
        test_name = test_name or f"visual_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        comparison_result = {
            'test_name': test_name,
            'timestamp': datetime.now().isoformat(),
            'current_screenshot': current_screenshot,
            'baseline_name': baseline_name,
            'comparison_methods': {},
            'overall_match': False,
            'differences_found': [],
            'diff_image_path': '',
            'similarity_score': 0.0
        }
        
        try:
            baseline_path = self.baseline_dir / f"{baseline_name}_baseline.png"
            
            if not baseline_path.exists():
                comparison_result['error'] = f"Baseline image not found: {baseline_path}"
                return comparison_result
            
            if not Path(current_screenshot).exists():
                comparison_result['error'] = f"Current screenshot not found: {current_screenshot}"
                return comparison_result
            
            # Load images
            baseline_img = cv2.imread(str(baseline_path))
            current_img = cv2.imread(current_screenshot)
            
            if baseline_img is None or current_img is None:
                comparison_result['error'] = "Failed to load one or both images"
                return comparison_result
            
            # Resize images to match if needed
            baseline_img, current_img = self._resize_images_to_match(baseline_img, current_img)
            
            # Perform multiple comparison methods
            comparison_result['comparison_methods']['ssim'] = self._compare_ssim(baseline_img, current_img)
            comparison_result['comparison_methods']['pixel_diff'] = self._compare_pixel_difference(baseline_img, current_img)
            comparison_result['comparison_methods']['hash'] = self._compare_perceptual_hash(str(baseline_path), current_screenshot)
            comparison_result['comparison_methods']['mse'] = self._compare_mse(baseline_img, current_img)
            
            # Generate difference image
            diff_image_path = self._generate_diff_image(baseline_img, current_img, test_name)
            comparison_result['diff_image_path'] = diff_image_path
            
            # Calculate overall similarity score
            comparison_result['similarity_score'] = self._calculate_overall_similarity(comparison_result['comparison_methods'])
            
            # Determine if images match based on thresholds
            comparison_result['overall_match'] = self._determine_overall_match(comparison_result['comparison_methods'])
            
            # Detect specific differences
            comparison_result['differences_found'] = self._detect_specific_differences(baseline_img, current_img)
            
            self.comparison_results.append(comparison_result)
            logging.info(f"Visual comparison completed: {test_name}")
            
        except Exception as e:
            logging.error(f"Visual comparison failed: {str(e)}")
            comparison_result['error'] = str(e)
        
        return comparison_result
    
    def _resize_images_to_match(self, img1: np.ndarray, img2: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Resize images to match dimensions"""
        h1, w1 = img1.shape[:2]
        h2, w2 = img2.shape[:2]
        
        if h1 != h2 or w1 != w2:
            # Resize to the smaller dimensions
            target_h = min(h1, h2)
            target_w = min(w1, w2)
            
            img1 = cv2.resize(img1, (target_w, target_h))
            img2 = cv2.resize(img2, (target_w, target_h))
        
        return img1, img2
    
    def _compare_ssim(self, img1: np.ndarray, img2: np.ndarray) -> Dict[str, Any]:
        """Compare images using Structural Similarity Index"""
        try:
            # Convert to grayscale
            gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
            
            # Calculate SSIM
            score = ssim(gray1, gray2)
            
            return {
                'score': score,
                'threshold': self.threshold_settings['ssim_threshold'],
                'passed': score >= self.threshold_settings['ssim_threshold'],
                'method': 'SSIM'
            }
        except Exception as e:
            return {
                'error': str(e),
                'method': 'SSIM'
            }
    
    def _compare_pixel_difference(self, img1: np.ndarray, img2: np.ndarray) -> Dict[str, Any]:
        """Compare images using pixel-by-pixel difference"""
        try:
            # Calculate absolute difference
            diff = cv2.absdiff(img1, img2)
            
            # Count different pixels
            different_pixels = np.count_nonzero(diff)
            total_pixels = img1.shape[0] * img1.shape[1] * img1.shape[2]
            
            # Calculate percentage difference
            diff_percentage = (different_pixels / total_pixels) * 100
            
            return {
                'diff_percentage': diff_percentage,
                'different_pixels': different_pixels,
                'total_pixels': total_pixels,
                'threshold': self.threshold_settings['pixel_threshold'] * 100,
                'passed': diff_percentage <= (self.threshold_settings['pixel_threshold'] * 100),
                'method': 'Pixel Difference'
            }
        except Exception as e:
            return {
                'error': str(e),
                'method': 'Pixel Difference'
            }
    
    def _compare_perceptual_hash(self, img1_path: str, img2_path: str) -> Dict[str, Any]:
        """Compare images using perceptual hashing"""
        try:
            # Load images with PIL for hashing
            pil_img1 = Image.open(img1_path)
            pil_img2 = Image.open(img2_path)
            
            # Calculate perceptual hashes
            hash1 = imagehash.phash(pil_img1)
            hash2 = imagehash.phash(pil_img2)
            
            # Calculate hash difference
            hash_diff = hash1 - hash2
            
            return {
                'hash_difference': hash_diff,
                'hash1': str(hash1),
                'hash2': str(hash2),
                'threshold': self.threshold_settings['hash_threshold'],
                'passed': hash_diff <= self.threshold_settings['hash_threshold'],
                'method': 'Perceptual Hash'
            }
        except Exception as e:
            return {
                'error': str(e),
                'method': 'Perceptual Hash'
            }
    
    def _compare_mse(self, img1: np.ndarray, img2: np.ndarray) -> Dict[str, Any]:
        """Compare images using Mean Squared Error"""
        try:
            # Calculate MSE
            mse = np.mean((img1.astype("float") - img2.astype("float")) ** 2)
            
            return {
                'mse': mse,
                'threshold': self.threshold_settings['mse_threshold'],
                'passed': mse <= self.threshold_settings['mse_threshold'],
                'method': 'MSE'
            }
        except Exception as e:
            return {
                'error': str(e),
                'method': 'MSE'
            }
    
    def _generate_diff_image(self, img1: np.ndarray, img2: np.ndarray, test_name: str) -> str:
        """Generate a visual difference image"""
        try:
            # Create difference image
            diff = cv2.absdiff(img1, img2)
            
            # Enhance differences
            enhanced_diff = cv2.threshold(cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY), 30, 255, cv2.THRESH_BINARY)[1]
            
            # Create colored diff image
            colored_diff = cv2.applyColorMap(enhanced_diff, cv2.COLORMAP_JET)
            
            # Create side-by-side comparison
            comparison_img = np.hstack([img1, img2, colored_diff])
            
            # Add labels
            comparison_img = self._add_labels_to_comparison(comparison_img, ['Baseline', 'Current', 'Differences'])
            
            # Save diff image
            diff_path = self.output_dir / f"{test_name}_diff.png"
            cv2.imwrite(str(diff_path), comparison_img)
            
            return str(diff_path)
            
        except Exception as e:
            logging.error(f"Failed to generate diff image: {str(e)}")
            return ""
    
    def _add_labels_to_comparison(self, img: np.ndarray, labels: List[str]) -> np.ndarray:
        """Add labels to comparison image"""
        try:
            # Convert to PIL for text drawing
            pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            draw = ImageDraw.Draw(pil_img)
            
            # Calculate label positions
            width = pil_img.width
            section_width = width // len(labels)
            
            # Try to load a font, fallback to default if not available
            try:
                font = ImageFont.truetype("arial.ttf", 24)
            except:
                font = ImageFont.load_default()
            
            # Add labels
            for i, label in enumerate(labels):
                x = i * section_width + 10
                y = 10
                draw.text((x, y), label, fill=(255, 255, 255), font=font)
                draw.text((x-1, y-1), label, fill=(0, 0, 0), font=font)  # Shadow for visibility
            
            # Convert back to OpenCV format
            return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
            
        except Exception as e:
            logging.error(f"Failed to add labels: {str(e)}")
            return img
    
    def _calculate_overall_similarity(self, comparison_methods: Dict[str, Any]) -> float:
        """Calculate overall similarity score from all methods"""
        scores = []
        
        # SSIM score
        if 'ssim' in comparison_methods and 'score' in comparison_methods['ssim']:
            scores.append(comparison_methods['ssim']['score'] * 100)
        
        # Pixel difference score (inverted)
        if 'pixel_diff' in comparison_methods and 'diff_percentage' in comparison_methods['pixel_diff']:
            pixel_similarity = 100 - comparison_methods['pixel_diff']['diff_percentage']
            scores.append(pixel_similarity)
        
        # Hash similarity (inverted and normalized)
        if 'hash' in comparison_methods and 'hash_difference' in comparison_methods['hash']:
            hash_diff = comparison_methods['hash']['hash_difference']
            hash_similarity = max(0, 100 - (hash_diff * 2))  # Normalize hash difference
            scores.append(hash_similarity)
        
        # Return average score
        return sum(scores) / len(scores) if scores else 0.0
    
    def _determine_overall_match(self, comparison_methods: Dict[str, Any]) -> bool:
        """Determine if images match based on all comparison methods"""
        passed_methods = 0
        total_methods = 0
        
        for method_name, method_result in comparison_methods.items():
            if 'passed' in method_result:
                total_methods += 1
                if method_result['passed']:
                    passed_methods += 1
        
        # Require majority of methods to pass
        return passed_methods >= (total_methods * 0.6) if total_methods > 0 else False
    
    def _detect_specific_differences(self, img1: np.ndarray, img2: np.ndarray) -> List[Dict[str, Any]]:
        """Detect and categorize specific differences between images"""
        differences = []
        
        try:
            # Convert to grayscale for analysis
            gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
            
            # Calculate difference
            diff = cv2.absdiff(gray1, gray2)
            
            # Find contours of differences
            thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)[1]
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for i, contour in enumerate(contours):
                area = cv2.contourArea(contour)
                if area > 100:  # Filter small differences
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    difference = {
                        'id': i,
                        'type': 'content_change',
                        'area': area,
                        'bounding_box': {'x': int(x), 'y': int(y), 'width': int(w), 'height': int(h)},
                        'severity': self._categorize_difference_severity(area, w, h)
                    }
                    differences.append(difference)
        
        except Exception as e:
            logging.error(f"Failed to detect specific differences: {str(e)}")
        
        return differences
    
    def _categorize_difference_severity(self, area: float, width: int, height: int) -> str:
        """Categorize the severity of a visual difference"""
        if area > 10000 or width > 200 or height > 200:
            return 'high'
        elif area > 1000 or width > 50 or height > 50:
            return 'medium'
        else:
            return 'low'
    
    def update_baseline(self, screenshot_path: str, baseline_name: str) -> bool:
        """
        Update an existing baseline with a new screenshot
        
        Args:
            screenshot_path: Path to new screenshot
            baseline_name: Name of baseline to update
            
        Returns:
            True if successfully updated
        """
        try:
            baseline_path = self.baseline_dir / f"{baseline_name}_baseline.png"
            
            # Copy new screenshot as baseline
            import shutil
            shutil.copy2(screenshot_path, baseline_path)
            
            logging.info(f"Baseline updated: {baseline_name}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to update baseline: {str(e)}")
            return False
    
    def generate_visual_test_report(self, test_results: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate comprehensive visual testing report
        
        Args:
            test_results: Optional list of test results, uses stored results if not provided
            
        Returns:
            Comprehensive visual test report
        """
        results = test_results or self.comparison_results
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_tests': len(results),
            'passed_tests': 0,
            'failed_tests': 0,
            'error_tests': 0,
            'average_similarity': 0.0,
            'test_results': results,
            'summary': {
                'most_similar': None,
                'least_similar': None,
                'common_failure_types': []
            }
        }
        
        # Calculate statistics
        similarity_scores = []
        
        for result in results:
            if 'error' in result:
                report['error_tests'] += 1
            elif result.get('overall_match', False):
                report['passed_tests'] += 1
            else:
                report['failed_tests'] += 1
            
            if 'similarity_score' in result:
                similarity_scores.append(result['similarity_score'])
        
        # Calculate average similarity
        if similarity_scores:
            report['average_similarity'] = sum(similarity_scores) / len(similarity_scores)
            
            # Find most and least similar
            if results:
                sorted_results = sorted([r for r in results if 'similarity_score' in r], 
                                      key=lambda x: x['similarity_score'])
                if sorted_results:
                    report['summary']['least_similar'] = sorted_results[0]['test_name']
                    report['summary']['most_similar'] = sorted_results[-1]['test_name']
        
        # Calculate success rate
        if report['total_tests'] > 0:
            report['success_rate'] = (report['passed_tests'] / report['total_tests']) * 100
        else:
            report['success_rate'] = 0.0
        
        return report
    
    def set_comparison_thresholds(self, **thresholds):
        """
        Update comparison thresholds
        
        Args:
            **thresholds: Threshold values to update
        """
        self.threshold_settings.update(thresholds)
        logging.info(f"Comparison thresholds updated: {thresholds}")
