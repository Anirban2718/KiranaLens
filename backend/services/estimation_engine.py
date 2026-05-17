"""Cash flow estimation engine"""
import logging
from typing import Tuple

logger = logging.getLogger(__name__)


class EstimationEngine:
    """Calculates cash flow estimates based on image and location data"""
    
    # Base daily sales by location tier (in INR).
    BASE_SALES = {
        "high": (8000, 12000),
        "medium": (4000, 7000),
        "low": (2000, 4000),
    }
    
    # Standard margins and turnover
    GROSS_MARGIN_PERCENT = 12  # Typical kirana margin: 8-15%
    COGS_PERCENT = 88  # Cost of goods sold
    
    def estimate_cash_flow(
        self,
        image_analysis: dict,
        location_intelligence: dict,
    ) -> dict:
        """
        Estimate cash flow based on image analysis and location data.
        
        Args:
            image_analysis: Results from image analysis
            location_intelligence: Results from location service
            
        Returns:
            Dictionary with cash flow estimates
        """
        # Extract metrics
        sdi = image_analysis["shelf_density_index"]
        sku_score = image_analysis["sku_diversity_score"]
        condition_score = image_analysis["store_condition_score"]
        competition_count = location_intelligence["competition_density"]
        location_tier = location_intelligence["location_tier"]
        
        # Get base daily sales range
        base_min, base_max = self.BASE_SALES[location_tier]
        
        # Calculate adjustments
        shelf_adj = self._calculate_shelf_adjustment(sdi)
        sku_adj = self._calculate_sku_adjustment(sku_score)
        condition_adj = self._calculate_condition_adjustment(condition_score)
        competition_penalty = self._calculate_competition_penalty(competition_count)
        
        # Apply multipliers to both min and max
        min_daily_sales = base_min * (1 + shelf_adj) * (1 + sku_adj) * (1 + condition_adj) * (1 - competition_penalty)
        max_daily_sales = base_max * (1 + shelf_adj) * (1 + sku_adj) * (1 + condition_adj) * (1 - competition_penalty)
        
        # Calculate monthly figures (30 days)
        monthly_revenue_min = min_daily_sales * 30
        monthly_revenue_max = max_daily_sales * 30
        
        # Calculate income (revenue - COGS)
        monthly_income_min = monthly_revenue_min * (self.GROSS_MARGIN_PERCENT / 100)
        monthly_income_max = monthly_revenue_max * (self.GROSS_MARGIN_PERCENT / 100)
        
        return {
            "daily_sales_range": (min_daily_sales, max_daily_sales),
            "monthly_revenue_range": (monthly_revenue_min, monthly_revenue_max),
            "monthly_income_range": (monthly_income_min, monthly_income_max),
            "base_daily_sales": (base_min + base_max) / 2,
            "shelf_density_adjustment": shelf_adj,
            "sku_diversity_adjustment": sku_adj,
            "store_condition_adjustment": condition_adj,
            "competition_penalty": competition_penalty,
        }
    
    def _calculate_shelf_adjustment(self, sdi: float) -> float:
        """
        Calculate shelf density adjustment.
        
        Formula: (SDI - 50) * 0.005
        - SDI 50 (baseline) = 0 adjustment
        - SDI 100 (fully stocked) = +0.25 (25% increase)
        - SDI 0 (empty) = -0.25 (25% decrease)
        """
        adjustment = (sdi - 50) * 0.005
        return adjustment
    
    def _calculate_sku_adjustment(self, sku_score: float) -> float:
        """
        Calculate SKU diversity adjustment.
        
        Formula: (score / 100) * 0.3
        - Score 0 (no variety) = 0 adjustment
        - Score 100 (high variety) = +0.30 (30% increase)
        """
        adjustment = (sku_score / 100) * 0.3
        return adjustment
    
    def _calculate_condition_adjustment(self, condition_score: float) -> float:
        """
        Calculate store condition adjustment.
        
        Formula: (score / 100) * 0.2
        - Score 0 (poor condition) = 0 adjustment
        - Score 100 (excellent condition) = +0.20 (20% increase)
        """
        adjustment = (condition_score / 100) * 0.2
        return adjustment
    
    def _calculate_competition_penalty(self, competition_count: int) -> float:
        """
        Calculate competition penalty.
        
        Formula: min(competition * 0.01, 0.3)
        - 0 competitors = 0 penalty
        - 10 competitors = 0.10 (10% penalty)
        - 30+ competitors = 0.30 (30% maximum penalty)
        """
        penalty = min(competition_count * 0.01, 0.3)
        return penalty
    
    def calculate_resale_potential(
        self,
        inventory_range: Tuple[float, float],
        monthly_turnover_range: Tuple[float, float],
    ) -> float:
        """
        Calculate resale potential index (0-100).
        
        Considers inventory value and turnover velocity.
        """
        inventory_mid = (inventory_range[0] + inventory_range[1]) / 2
        turnover_mid = (monthly_turnover_range[0] + monthly_turnover_range[1]) / 2
        
        # Higher inventory with slower turnover = harder to resell
        # Lower inventory with faster turnover = easier to resell
        
        # Normalize inventory value to 0-100 (assuming 100k is max)
        inventory_score = min((inventory_mid / 100000) * 100, 100)
        
        # Normalize turnover (monthly revenue / inventory)
        if inventory_mid > 0:
            turnover_ratio = turnover_mid / inventory_mid
            # Typical ratio: 2-4 for kirana stores
            turnover_score = min((turnover_ratio / 4) * 100, 100)
        else:
            turnover_score = 50
        
        # Combine: higher turnover is better (more liquid)
        # lower inventory is better (less risk)
        resale_potential = (turnover_score * 0.6) + ((100 - inventory_score) * 0.4)
        
        return min(max(resale_potential, 0), 100)
    
    def calculate_time_to_liquidate(
        self,
        inventory_range: Tuple[float, float],
        daily_sales_range: Tuple[float, float],
    ) -> Tuple[int, int]:
        """
        Calculate estimated days to liquidate inventory.
        
        Args:
            inventory_range: (min, max) inventory value in INR
            daily_sales_range: (min, max) daily revenue in INR
            
        Returns:
            (min_days, max_days) to liquidate inventory
        """
        inventory_min, inventory_max = inventory_range
        sales_min, sales_max = daily_sales_range
        
        # Worst case: max inventory, min sales
        max_days = int(inventory_max / sales_min) if sales_min > 0 else 180
        
        # Best case: min inventory, max sales
        min_days = int(inventory_min / sales_max) if sales_max > 0 else 30
        
        # Clamp reasonable values
        min_days = max(min_days, 7)  # At least 1 week
        max_days = min(max_days, 365)  # At most 1 year
        
        return (min_days, max_days)
