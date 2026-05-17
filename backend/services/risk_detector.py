"""Risk detection service"""
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class RiskDetector:
    """Detects and flags risks in underwriting"""
    
    def detect_risks(
        self,
        image_analysis: dict,
        location_intelligence: dict,
        cash_flow: dict,
    ) -> List[Dict]:
        """
        Detect and flag potential risks.
        
        Args:
            image_analysis: Results from image analysis
            location_intelligence: Results from location service
            cash_flow: Results from cash flow estimation
            
        Returns:
            List of risk flags with severity and description
        """
        risks = []
        
        # Check for image quality issues
        quality_risks = self._check_image_quality(image_analysis)
        risks.extend(quality_risks)
        
        # Check for inventory inconsistencies
        inconsistency_risks = self._check_inconsistency(image_analysis)
        risks.extend(inconsistency_risks)
        
        # Check for footfall-inventory mismatch
        mismatch_risks = self._check_footfall_inventory_mismatch(image_analysis, location_intelligence)
        risks.extend(mismatch_risks)
        
        # Check for fraud signals
        fraud_risks = self._check_fraud_signals(image_analysis, cash_flow)
        risks.extend(fraud_risks)
        
        # Check for oversupply
        supply_risks = self._check_supply_risks(image_analysis, location_intelligence)
        risks.extend(supply_risks)
        
        return risks
    
    def _check_image_quality(self, image_analysis: dict) -> List[Dict]:
        """Check for image quality issues"""
        risks = []
        quality_score = image_analysis.get("image_quality_score", 100)
        
        if quality_score < 40:
            risks.append({
                "flag": "poor_image_quality",
                "severity": "high",
                "description": f"Image quality is poor ({quality_score:.0f}/100). Results may be inaccurate.",
            })
        elif quality_score < 60:
            risks.append({
                "flag": "low_image_quality",
                "severity": "medium",
                "description": f"Image quality is below optimal ({quality_score:.0f}/100). Consider retaking photos.",
            })
        
        return risks
    
    def _check_inconsistency(self, image_analysis: dict) -> List[Dict]:
        """Check for image inconsistencies"""
        risks = []
        
        if image_analysis.get("inconsistency_detected", False):
            severity_map = {
                "high": "critical",
                "medium": "high",
                "low": "medium",
                "none": None,
            }
            
            severity = image_analysis.get("inconsistency_severity", "none")
            severity_level = severity_map.get(severity)
            
            if severity_level:
                risks.append({
                    "flag": "image_inconsistency",
                    "severity": severity_level,
                    "description": "Large variations detected across uploaded images. Shelf density inconsistency detected.",
                })
        
        return risks
    
    def _check_footfall_inventory_mismatch(self, image_analysis: dict, location_intelligence: dict) -> List[Dict]:
        """Check for footfall-inventory mismatch"""
        risks = []
        
        footfall = location_intelligence.get("footfall_index", 50)
        sdi = image_analysis.get("shelf_density_index", 50)
        
        # High footfall should correlate with higher shelf density
        if footfall > 75 and sdi < 40:
            risks.append({
                "flag": "high_footfall_low_inventory",
                "severity": "high",
                "description": "High footfall area but low shelf density detected. Store may be experiencing stock-outs.",
            })
        elif footfall > 60 and sdi < 30:
            risks.append({
                "flag": "footfall_inventory_mismatch",
                "severity": "medium",
                "description": "Footfall and inventory levels don't align. Potential undersupply risk.",
            })
        
        # Low footfall should correlate with lower inventory
        if footfall < 30 and sdi > 80:
            risks.append({
                "flag": "low_footfall_high_inventory",
                "severity": "medium",
                "description": "Low footfall area but high inventory. Risk of slow moving stock.",
            })
        
        return risks
    
    def _check_fraud_signals(self, image_analysis: dict, cash_flow: dict) -> List[Dict]:
        """Check for fraud signals (overstocking, unrealistic claims)"""
        risks = []
        
        sdi = image_analysis.get("shelf_density_index", 50)
        refill_signal = image_analysis.get("refill_signal_score", 50)
        
        # Check for overfilled shelves (potential overstatement)
        if sdi > 95:
            risks.append({
                "flag": "extremely_high_shelf_density",
                "severity": "medium",
                "description": "Extremely high shelf density (>95%) detected. May indicate overstocking or unrealistic inventory claims.",
            })
        
        # Check for poor refill signals (could be inactive store)
        if refill_signal < 20:
            risks.append({
                "flag": "poor_refill_organization",
                "severity": "medium",
                "description": "Poor shelf organization detected. May indicate inactive or poorly managed store.",
            })
        
        # Check inventory vs sales plausibility
        inventory_range = image_analysis.get("inventory_value_range", (0, 0))
        daily_sales_range = cash_flow.get("daily_sales_range", (0, 0))
        
        if inventory_range[1] > 0 and daily_sales_range[0] > 0:
            max_turnover = daily_sales_range[1] / inventory_range[0] if inventory_range[0] > 0 else 0
            
            # If turnover > 2x per month, it's suspicious
            if max_turnover > 2:
                risks.append({
                    "flag": "unrealistic_turnover",
                    "severity": "high",
                    "description": f"Extremely high inventory turnover implied ({max_turnover:.1f}x per month). May indicate inflated sales claims.",
                })
        
        return risks
    
    def _check_supply_risks(self, image_analysis: dict, location_intelligence: dict) -> List[Dict]:
        """Check for supply and competition risks"""
        risks = []
        
        competition = location_intelligence.get("competition_density", 0)
        sdi = image_analysis.get("shelf_density_index", 50)
        sku_score = image_analysis.get("sku_diversity_score", 50)
        
        # Very high competition
        if competition > 15:
            risks.append({
                "flag": "high_competition",
                "severity": "high",
                "description": f"Very high competition detected ({competition} stores within 1km). Market may be saturated.",
            })
        elif competition > 10:
            risks.append({
                "flag": "elevated_competition",
                "severity": "medium",
                "description": f"Elevated competition ({competition} stores within 1km). Sales may be impacted.",
            })
        
        # Low SKU diversity in high-footfall area
        if competition > 8 and sku_score < 40:
            risks.append({
                "flag": "low_differentiation",
                "severity": "medium",
                "description": "Limited product variety in competitive area. Consider expanding offerings.",
            })
        
        return risks
    
    def calculate_risk_penalty(self, risks: List[Dict]) -> float:
        """
        Calculate overall risk penalty (0-0.3) based on detected risks.
        
        Returns:
            Penalty to subtract from confidence score
        """
        penalty = 0
        
        severity_weights = {
            "low": 0.05,
            "medium": 0.10,
            "high": 0.15,
            "critical": 0.25,
        }
        
        for risk in risks:
            severity = risk.get("severity", "medium")
            weight = severity_weights.get(severity, 0.10)
            penalty += weight
        
        # Cap penalty at 0.3
        return min(penalty, 0.3)
