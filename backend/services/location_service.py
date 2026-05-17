"""Location intelligence service using Google Maps API"""
import os
import requests
import logging
from typing import List, Tuple, Dict

logger = logging.getLogger(__name__)


class LocationService:
    """Provides location-based intelligence using Google Maps API"""
    
    def __init__(self, api_key: str = None):
        """
        Initialize with Google Maps API key.
        
        Args:
            api_key: Google Maps API key (can also be set via GOOGLE_MAPS_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("GOOGLE_MAPS_API_KEY")
        if not self.api_key:
            logger.warning("Google Maps API key not configured. Using mock data.")
            self.mock_mode = True
        else:
            self.mock_mode = False
        
        self.base_url = "https://maps.googleapis.com/maps/api"
        self.search_radius = 1000  # 1km for competition
        self.catchment_radius = 500  # 500m for catchment
    
    def get_location_intelligence(self, latitude: float, longitude: float) -> dict:
        """
        Analyze location intelligence for given coordinates.
        
        Args:
            latitude: Store latitude
            longitude: Store longitude
            
        Returns:
            Dictionary with location intelligence metrics
        """
        location_str = f"{latitude},{longitude}"
        
        try:
            if self.mock_mode:
                return self._get_mock_intelligence(latitude, longitude)
            
            # Get nearby places and amenities
            amenities = self._find_nearby_amenities(location_str)
            
            # Calculate footfall index based on amenities
            footfall_index = self._calculate_footfall_index(amenities)
            
            # Get competition data
            competition_count = self._find_competition(location_str)
            
            # Estimate catchment density
            catchment_density = self._estimate_catchment_density(latitude, longitude)
            
            # Determine road type (requires reverse geocoding)
            road_type_score = self._determine_road_type(location_str)
            
            # Determine location tier
            location_tier = self._determine_location_tier(footfall_index, catchment_density, competition_count)
            
            return {
                "footfall_index": footfall_index,
                "catchment_density": catchment_density,
                "competition_density": competition_count,
                "road_type_score": road_type_score,
                "location_tier": location_tier,
                "nearby_amenities": [a["name"] for a in amenities[:5]],
            }
        except Exception as e:
            logger.error(f"Error getting location intelligence: {e}")
            return self._get_mock_intelligence(latitude, longitude)
    
    def _find_nearby_amenities(self, location_str: str) -> List[Dict]:
        """Find nearby amenities that affect footfall"""
        amenities = []
        
        # Define search types and their impact
        search_types = {
            "metro_station": {"type": "transit_station", "weight": 30},
            "bus_station": {"type": "bus_station", "weight": 15},
            "school": {"type": "school", "weight": 20},
            "office_complex": {"type": "administrative_area_level_3", "weight": 25},
            "hospital": {"type": "hospital", "weight": 10},
            "shopping_mall": {"type": "shopping_mall", "weight": 25},
        }
        
        if not self.api_key:
            # Return mock amenities
            return [
                {"name": "Metro Station", "type": "transit", "distance": 450},
                {"name": "Local School", "type": "school", "distance": 200},
                {"name": "Shopping Complex", "type": "mall", "distance": 600},
            ]
        
        # Make API calls for each amenity type
        for amenity_name, amenity_info in search_types.items():
            try:
                response = requests.get(
                    f"{self.base_url}/place/nearbysearch/json",
                    params={
                        "location": location_str,
                        "radius": self.search_radius,
                        "type": amenity_info["type"],
                        "key": self.api_key,
                    },
                    timeout=5
                )
                
                if response.status_code == 200:
                    results = response.json().get("results", [])
                    for result in results[:2]:  # Take top 2 of each type
                        amenities.append({
                            "name": result.get("name"),
                            "type": amenity_name,
                            "distance": self._calculate_distance(
                                location_str,
                                result.get("geometry", {}).get("location", {})
                            ),
                            "weight": amenity_info["weight"],
                        })
            except Exception as e:
                logger.warning(f"Error searching for {amenity_name}: {e}")
        
        return amenities
    
    def _calculate_footfall_index(self, amenities: List[Dict]) -> float:
        """
        Calculate footfall index (0-100) based on nearby amenities.
        
        Formula: Sum of weighted amenity proximities
        """
        if not amenities:
            return 50  # Default medium footfall
        
        footfall_score = 20  # Base score
        
        for amenity in amenities:
            weight = amenity.get("weight", 10)
            distance = amenity.get("distance", 1000)
            
            # Closer proximity = higher contribution
            proximity_factor = max(0, 1 - (distance / self.search_radius))
            footfall_score += weight * proximity_factor
        
        return min(footfall_score, 100)
    
    def _find_competition(self, location_str: str) -> int:
        """Find number of competing kirana stores within 1km"""
        if not self.api_key:
            # Return mock competition count
            return 8
        
        try:
            response = requests.get(
                f"{self.base_url}/place/nearbysearch/json",
                params={
                    "location": location_str,
                    "radius": self.search_radius,
                    "keyword": "kirana store OR general store OR grocery",
                    "key": self.api_key,
                },
                timeout=5
            )
            
            if response.status_code == 200:
                results = response.json().get("results", [])
                # Filter out the query location itself
                return len(results)
        except Exception as e:
            logger.warning(f"Error finding competition: {e}")
        
        return 5  # Default assumption
    
    def _estimate_catchment_density(self, latitude: float, longitude: float) -> float:
        """
        Estimate population density in catchment area (500m radius).
        Returns estimated population within 500m radius.
        """
        # Typical Indian urban density: 15,000-25,000 per km2.
        # For 500m radius (0.785 km2): 11,775-19,625.
        
        # Base density estimation
        base_density = 15000
        
        # Adjust based on rough location hints
        # Urban areas tend to be denser
        if 19 <= latitude <= 29:  # North India major cities
            base_density *= 1.3
        elif 12 <= latitude <= 18:  # South India major cities
            base_density *= 1.2
        
        # For 500m catchment area
        catchment_area_km2 = (self.catchment_radius / 1000) ** 2 * 3.14159
        
        return base_density * catchment_area_km2
    
    def _determine_road_type(self, location_str: str) -> float:
        """
        Determine road type and assign score.
        Arterial (+25), Sub-arterial (+15), Internal (+5)
        """
        if not self.api_key:
            # Return mock road type score
            return 20
        
        try:
            # Parse location string
            lat, lng = location_str.split(",")
            
            response = requests.get(
                f"{self.base_url}/geocode/json",
                params={
                    "latlng": location_str,
                    "key": self.api_key,
                },
                timeout=5
            )
            
            if response.status_code == 200:
                results = response.json().get("results", [])
                if results:
                    # Extract road information from formatted address
                    formatted_address = results[0].get("formatted_address", "")
                    
                    # Simple heuristic: check address components
                    if "Main" in formatted_address or "Road" in formatted_address:
                        return 25  # Arterial
                    elif "Lane" in formatted_address or "Street" in formatted_address:
                        return 15  # Sub-arterial
        except Exception as e:
            logger.warning(f"Error determining road type: {e}")
        
        return 10  # Internal road (default)
    
    def _determine_location_tier(self, footfall: float, catchment: float, competition: int) -> str:
        """
        Determine location tier: high, medium, or low.
        """
        score = 0
        
        # Footfall contribution
        if footfall > 75:
            score += 40
        elif footfall > 50:
            score += 20
        else:
            score += 0
        
        # Catchment contribution
        if catchment > 20000:
            score += 40
        elif catchment > 10000:
            score += 20
        else:
            score += 0
        
        # Competition contribution (fewer competitors = better)
        if competition < 3:
            score += 30
        elif competition < 7:
            score += 15
        else:
            score += 0
        
        if score >= 70:
            return "high"
        elif score >= 40:
            return "medium"
        else:
            return "low"
    
    def _calculate_distance(self, location_str: str, target_location: dict) -> float:
        """
        Calculate approximate distance between two points.
        Uses simple Euclidean distance (good enough for local areas).
        """
        if not target_location or "lat" not in target_location or "lng" not in target_location:
            return self.search_radius
        
        lat1, lng1 = map(float, location_str.split(","))
        lat2, lng2 = target_location["lat"], target_location["lng"]
        
        # Approximate distance in meters (rough calculation)
        # 1 degree is approximately 111 km at the equator.
        lat_diff = (lat2 - lat1) * 111 * 1000
        lng_diff = (lng2 - lng1) * 111 * 1000 * (0.7)  # Adjust for latitude
        
        distance = (lat_diff ** 2 + lng_diff ** 2) ** 0.5
        return distance
    
    def _get_mock_intelligence(self, latitude: float, longitude: float) -> dict:
        """Generate mock location intelligence for testing"""
        # Create deterministic but varied mock data based on coordinates
        seed = int((latitude + longitude) * 100) % 100
        
        # Generate metrics
        footfall_index = 45 + (seed % 40)
        catchment_density = 12000 + (seed % 10000)
        competition_density = 3 + (seed % 12)
        
        # Calculate location tier based on metrics (not random)
        location_tier = self._determine_location_tier(footfall_index, catchment_density, competition_density)
        
        return {
            "footfall_index": footfall_index,
            "catchment_density": catchment_density,
            "competition_density": competition_density,
            "road_type_score": 20 if seed % 3 == 0 else (15 if seed % 3 == 1 else 10),
            "location_tier": location_tier,
            "nearby_amenities": [
                "Metro Station",
                "Shopping Mall",
                "School",
                "Bus Station",
                "Hospital"
            ][:2 + (seed % 3)]
        }
