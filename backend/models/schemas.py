"""Pydantic schemas for API requests and responses."""
from typing import List, Optional, Tuple
from pydantic import BaseModel, Field, field_validator


class AnalysisRequest(BaseModel):
    """Request payload for cash flow analysis"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    store_name: Optional[str] = None
    
    @field_validator("latitude", "longitude")
    @classmethod
    def validate_coordinates(cls, v):
        if v is None:
            raise ValueError("Coordinates cannot be None")
        return v


class ImageAnalysisResult(BaseModel):
    """Results from image analysis"""
    shelf_density_index: float = Field(..., ge=0, le=100)
    sku_diversity_score: float = Field(..., ge=0, le=100)
    inventory_value_range: Tuple[float, float]
    refill_signal_score: float = Field(..., ge=0, le=100)
    store_condition_score: float = Field(..., ge=0, le=100)
    image_quality_score: float = Field(..., ge=0, le=100)
    inconsistency_detected: bool = False
    inconsistency_severity: str = Field(default="none", pattern="^(none|low|medium|high)$")


class LocationIntelligence(BaseModel):
    """Location-based intelligence"""
    footfall_index: float = Field(..., ge=0, le=100)
    catchment_density: float = Field(..., ge=0)
    competition_density: int = Field(..., ge=0)
    road_type_score: float = Field(..., ge=0, le=100)
    location_tier: str = Field(..., pattern="^(high|medium|low)$")
    nearby_amenities: List[str] = []


class CashFlowEstimate(BaseModel):
    """Cash flow estimation results"""
    daily_sales_range: Tuple[float, float]
    monthly_revenue_range: Tuple[float, float]
    monthly_income_range: Tuple[float, float]
    base_daily_sales: float
    shelf_density_adjustment: float
    sku_diversity_adjustment: float
    store_condition_adjustment: float
    competition_penalty: float


class RiskFlag(BaseModel):
    """Individual risk flag"""
    flag: str
    severity: str = Field(..., pattern="^(low|medium|high|critical)$")
    description: str


class KeyDriver(BaseModel):
    """Key driver of underwriting decision"""
    factor: str
    impact: str = Field(..., pattern="^(positive|negative|neutral)$")
    contribution: float
    description: str


class UnderwritingResult(BaseModel):
    """Complete underwriting analysis result"""
    daily_sales_range: Tuple[float, float]
    monthly_revenue_range: Tuple[float, float]
    monthly_income_range: Tuple[float, float]
    confidence_score: float = Field(..., ge=0.3, le=0.9)
    resale_potential_index: float = Field(..., ge=0, le=100)
    time_to_liquidate_days: Tuple[int, int]
    recommendation: str = Field(..., pattern="^(pre_approve|verify|reject)$")
    key_drivers: List[KeyDriver]
    risk_flags: List[RiskFlag]
    image_analysis: ImageAnalysisResult
    location_intelligence: LocationIntelligence
    cash_flow_details: CashFlowEstimate
    analysis_timestamp: str
