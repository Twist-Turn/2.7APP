from dataclasses import dataclass
from typing import List, Dict, Any
import datetime as dt
import math
import random
from .config import START_DATE, DEFAULT_HISTORY_DAYS

@dataclass
class PricePoint:
    date: dt.date
    price: float
    supply: float
    demand: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "date": self.date.isoformat(),
            "price": self.price,
            "supply": self.supply,
            "demand": self.demand,
        }

def get_available_crops() -> List[str]:
    return ["Wheat", "Rice", "Maize", "Soybean", "Cotton", "Sugarcane"]

def get_regions() -> List[str]:
    return ["Global", "India", "US", "EU", "Africa", "Latin America"]

def _generate_synthetic_price_series(crop: str, region: str, days: int = DEFAULT_HISTORY_DAYS) -> List[PricePoint]:
    base_price = {
        "Wheat": 220,
        "Rice": 260,
        "Maize": 180,
        "Soybean": 400,
        "Cotton": 150,
        "Sugarcane": 60,
    }.get(crop, 200)

    region_factor = {
        "Global": 1.0,
        "India": 0.85,
        "US": 1.1,
        "EU": 1.2,
        "Africa": 0.7,
        "Latin America": 0.9,
    }.get(region, 1.0)

    today = START_DATE
    series: List[PricePoint] = []
    seasonal_period = 90
    for i in range(days):
        season = math.sin(2 * math.pi * i / seasonal_period)
        trend = 1 + 0.0005 * i
        weather_shock = random.gauss(0, 0.03)
        price = base_price * region_factor * trend * (1 + 0.1 * season + weather_shock)
        supply = 1.0 + 0.4 * season - weather_shock
        demand = 1.0 - 0.2 * season + weather_shock / 2
        series.append(
            PricePoint(
                date=today + dt.timedelta(days=i),
                price=round(price, 2),
                supply=round(supply, 3),
                demand=round(demand, 3),
            )
        )
    return series

def get_historical_market_data(crop: str, region: str) -> List[PricePoint]:
    return _generate_synthetic_price_series(crop, region)

def get_mock_current_market_snapshot() -> Dict[str, Any]:
    crops = get_available_crops()
    regions = get_regions()
    snapshot = []
    for crop in crops:
        history = get_historical_market_data(crop, "Global")[-30:]
        latest = history[-1]
        change = (latest.price - history[0].price) / history[0].price * 100
        snapshot.append(
            {
                "crop": crop,
                "region": "Global",
                "latest_price": latest.price,
                "change_pct_30d": round(change, 2),
                "supply": latest.supply,
                "demand": latest.demand,
            }
        )
    return {"crops": crops, "regions": regions, "cards": snapshot}
