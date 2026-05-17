"""Analysis API endpoints"""
import logging
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List

from ..models.schemas import UnderwritingResult, KeyDriver, RiskFlag
from ..services.image_analyzer import ImageAnalyzer
from ..services.location_service import LocationService
from ..services.estimation_engine import EstimationEngine
from ..services.risk_detector import RiskDetector
from ..utils.validators import validate_images, validate_coordinates

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["analysis"])

# Initialize services
image_analyzer = ImageAnalyzer()
location_service = LocationService()
estimation_engine = EstimationEngine()
risk_detector = RiskDetector()


@router.post("/analyze", response_model=UnderwritingResult)
async def analyze_store(
    latitude: float = Form(...),
    longitude: float = Form(...),
    store_name: str = Form(default="Store"),
    images: List[UploadFile] = File(...),
):
    """
    Analyze a kirana store using images and location.
    
    Args:
        latitude: Store latitude
        longitude: Store longitude
        store_name: Optional store name
        images: 3-4 store images (JPEG, PNG, WebP)
        
    Returns:
        Underwriting analysis result
    """
    try:
        # Validate inputs
        validate_coordinates(latitude, longitude)
        validate_images(images)
        
        logger.info(f"Analyzing store: {store_name} at ({latitude}, {longitude})")
        
        # Step 1: Image Analysis
        image_analysis = image_analyzer.analyze_images(images)
        logger.info(f"Image analysis complete. SDI: {image_analysis['shelf_density_index']:.1f}")
        
        # Step 2: Location Intelligence
        location_intelligence = location_service.get_location_intelligence(latitude, longitude)
        logger.info(f"Location intelligence complete. Tier: {location_intelligence['location_tier']}")
        
        # Step 3: Cash Flow Estimation
        cash_flow = estimation_engine.estimate_cash_flow(image_analysis, location_intelligence)
        logger.info(
            "Cash flow estimated. Monthly income: INR %.0f-%.0f",
            cash_flow["monthly_income_range"][0],
            cash_flow["monthly_income_range"][1],
        )
        
        # Step 4: Risk Detection
        detected_risks = risk_detector.detect_risks(image_analysis, location_intelligence, cash_flow)
        risk_penalty = risk_detector.calculate_risk_penalty(detected_risks)
        logger.info(f"Risk detection complete. {len(detected_risks)} risks flagged. Penalty: {risk_penalty:.2f}")
        
        # Step 5: Confidence Score Calculation
        confidence_score = _calculate_confidence_score(
            image_analysis,
            detected_risks,
            risk_penalty,
        )
        logger.info(f"Confidence score: {confidence_score:.2f}")
        
        # Step 6: Resale Potential
        resale_potential = estimation_engine.calculate_resale_potential(
            image_analysis["inventory_value_range"],
            cash_flow["monthly_revenue_range"],
        )
        
        # Step 7: Time to Liquidate
        time_to_liquidate = estimation_engine.calculate_time_to_liquidate(
            image_analysis["inventory_value_range"],
            cash_flow["daily_sales_range"],
        )
        
        # Step 8: Recommendation
        recommendation = _determine_recommendation(
            confidence_score,
            detected_risks,
            cash_flow,
            location_intelligence,
        )
        
        # Step 9: Key Drivers
        key_drivers = _extract_key_drivers(
            image_analysis,
            location_intelligence,
            cash_flow,
            detected_risks,
        )
        
        # Step 10: Format Response
        result = UnderwritingResult(
            daily_sales_range=cash_flow["daily_sales_range"],
            monthly_revenue_range=cash_flow["monthly_revenue_range"],
            monthly_income_range=cash_flow["monthly_income_range"],
            confidence_score=confidence_score,
            resale_potential_index=resale_potential,
            time_to_liquidate_days=time_to_liquidate,
            recommendation=recommendation,
            key_drivers=key_drivers,
            risk_flags=[
                RiskFlag(
                    flag=risk["flag"],
                    severity=risk["severity"],
                    description=risk["description"],
                )
                for risk in detected_risks
            ],
            image_analysis=image_analysis,
            location_intelligence=location_intelligence,
            cash_flow_details=cash_flow,
            analysis_timestamp=datetime.utcnow().isoformat() + "Z",
        )
        
        logger.info(f"Analysis complete for {store_name}. Recommendation: {recommendation}")
        return result
    
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.error(f"Analysis error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Analysis failed. Please try again.") from e


def _calculate_confidence_score(
    image_analysis: dict,
    detected_risks: List[dict],
    risk_penalty: float,
) -> float:
    """
    Calculate confidence score (0.3-0.9).
    
    Base 0.6
    + image quality bonus (0-0.2)
    + completeness bonus (0-0.1)
    - risk penalties (0-0.3)
    """
    confidence = 0.6
    
    # Image quality bonus (0-0.2)
    quality_score = image_analysis.get("image_quality_score", 50)
    quality_bonus = (quality_score / 100) * 0.2
    confidence += quality_bonus
    
    # Completeness bonus (0-0.1)
    # Assume more images = more complete
    completeness_bonus = 0.1  # Assuming all validations passed
    confidence += completeness_bonus
    
    # Risk penalty (0-0.3)
    confidence -= risk_penalty
    
    # Clamp to 0.3-0.9
    return max(min(confidence, 0.9), 0.3)


def _determine_recommendation(
    confidence_score: float,
    detected_risks: List[dict],
    cash_flow: dict,
    location_intelligence: dict,
) -> str:
    """
    Determine underwriting recommendation: pre_approve, verify, or reject.
    """
    critical_risks = [r for r in detected_risks if r["severity"] == "critical"]
    high_risks = [r for r in detected_risks if r["severity"] == "high"]
    
    # Rejection criteria
    if critical_risks:
        return "reject"
    
    if confidence_score < 0.4:
        return "reject"
    
    # Verification criteria
    if high_risks and len(high_risks) >= 2:
        return "verify"
    
    if confidence_score < 0.6:
        return "verify"
    
    if location_intelligence["location_tier"] == "low" and cash_flow["monthly_income_range"][0] < 5000:
        return "verify"
    
    # Pre-approval criteria
    return "pre_approve"


def _extract_key_drivers(
    image_analysis: dict,
    location_intelligence: dict,
    cash_flow: dict,
    detected_risks: List[dict],
) -> List[KeyDriver]:
    """Extract key drivers of the underwriting decision"""
    drivers = []
    
    # Location tier impact
    location_tier = location_intelligence.get("location_tier", "medium")
    impact_map = {"high": "positive", "medium": "neutral", "low": "negative"}
    drivers.append(
        KeyDriver(
            factor="Location Tier",
            impact=impact_map[location_tier],
            contribution=0.25,
            description=f"{location_tier.capitalize()} footfall and catchment density",
        )
    )
    
    # Shelf density impact
    sdi = image_analysis["shelf_density_index"]
    sdi_impact = "positive" if sdi > 60 else ("neutral" if sdi > 40 else "negative")
    drivers.append(
        KeyDriver(
            factor="Shelf Density Index",
            impact=sdi_impact,
            contribution=0.20,
            description=f"Shelf utilization at {sdi:.0f}%",
        )
    )
    
    # SKU Diversity
    sku_score = image_analysis["sku_diversity_score"]
    sku_impact = "positive" if sku_score > 60 else ("neutral" if sku_score > 40 else "negative")
    drivers.append(
        KeyDriver(
            factor="SKU Diversity",
            impact=sku_impact,
            contribution=0.15,
            description=f"Product variety score: {sku_score:.0f}/100",
        )
    )
    
    # Competition
    competition = location_intelligence["competition_density"]
    comp_impact = "positive" if competition < 5 else ("neutral" if competition < 10 else "negative")
    drivers.append(
        KeyDriver(
            factor="Competition Level",
            impact=comp_impact,
            contribution=0.15,
            description=f"{competition} competing stores within 1km",
        )
    )
    
    # Store Condition
    condition = image_analysis["store_condition_score"]
    cond_impact = "positive" if condition > 70 else ("neutral" if condition > 50 else "negative")
    drivers.append(
        KeyDriver(
            factor="Store Condition",
            impact=cond_impact,
            contribution=0.15,
            description=f"Cleanliness and maintenance score: {condition:.0f}/100",
        )
    )
    
    # Risk Profile
    if detected_risks:
        risk_impact = "negative" if any(r["severity"] in ["high", "critical"] for r in detected_risks) else "neutral"
    else:
        risk_impact = "positive"
    
    drivers.append(
        KeyDriver(
            factor="Risk Profile",
            impact=risk_impact,
            contribution=0.10,
            description=f"{len(detected_risks)} risk flags identified",
        )
    )
    
    return drivers
