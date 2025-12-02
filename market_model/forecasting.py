from typing import Dict, Any, List
import datetime as dt
import random
import math

from .data_sources import get_historical_market_data, PricePoint
from .config import DEFAULT_HORIZON_DAYS
from .gemini_client import gemini_insight

def _project_trend(history: List[PricePoint], horizon_days: int) -> List[PricePoint]:
    if len(history) < 10:
        raise ValueError("Insufficient history length for forecasting")
    last_90 = history[-90:]
    n = len(last_90)
    xs = list(range(n))
    ys = [p.price for p in last_90]

    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    den = sum((x - mean_x) ** 2 for x in xs) or 1
    a = num / den
    b = mean_y - a * mean_x

    last_date = history[-1].date
    projected: List[PricePoint] = []
    seasonal_period = 90
    for i in range(1, horizon_days + 1):
        x = n + i
        base = a * x + b
        season = math.sin(2 * math.pi * (len(history) + i) / seasonal_period)
        noise = random.gauss(0, 0.02 * base)
        price = max(0.01, base * (1 + 0.1 * season) + noise)
        supply = max(0.2, history[-1].supply + 0.02 * season + random.gauss(0, 0.02))
        demand = max(0.2, history[-1].demand - 0.01 * season + random.gauss(0, 0.02))
        projected.append(
            PricePoint(
                date=last_date + dt.timedelta(days=i),
                price=round(price, 2),
                supply=round(supply, 3),
                demand=round(demand, 3),
            )
        )
    return projected

def _apply_scenario(forecast: List[PricePoint], scenario: str) -> List[PricePoint]:
    scenario = (scenario or "baseline").lower()
    multiplier_price = 1.0
    multiplier_supply = 1.0
    multiplier_demand = 1.0

    if scenario == "drought_shock":
        multiplier_price = 1.25
        multiplier_supply = 0.8
        multiplier_demand = 0.95
    elif scenario == "bumper_harvest":
        multiplier_price = 0.8
        multiplier_supply = 1.3
        multiplier_demand = 1.05
    elif scenario == "export_ban":
        multiplier_price = 0.9
        multiplier_supply = 1.15
        multiplier_demand = 0.9
    elif scenario == "subsidy_boost":
        multiplier_price = 0.95
        multiplier_supply = 1.1
        multiplier_demand = 1.1

    adjusted: List[PricePoint] = []
    for p in forecast:
        adjusted.append(
            PricePoint(
                date=p.date,
                price=round(p.price * multiplier_price, 2),
                supply=round(p.supply * multiplier_supply, 3),
                demand=round(p.demand * multiplier_demand, 3),
            )
        )
    return adjusted

def generate_market_forecast(
    crop: str,
    region: str,
    horizon_days: int = DEFAULT_HORIZON_DAYS,
    scenario: str = "baseline"
) -> Dict[str, Any]:
    history = get_historical_market_data(crop, region)
    trend_forecast = _project_trend(history, horizon_days)
    scenario_adjusted = _apply_scenario(trend_forecast, scenario)

    history_dict = [p.to_dict() for p in history]
    forecast_dict = [p.to_dict() for p in scenario_adjusted]

    start_price = history[-1].price
    end_price = scenario_adjusted[-1].price
    change_pct = (end_price - start_price) / start_price * 100 if start_price else 0

    direction = "increase" if change_pct > 0 else "decrease" if change_pct < 0 else "flat"
    volatility_hint = "high" if abs(change_pct) > 15 else "moderate" if abs(change_pct) > 5 else "low"

    base_commentary = (
        f"Under the {scenario.replace('_', ' ').title()} scenario, {crop} prices in {region} "
        f"are projected to { 'rise' if change_pct > 0 else 'fall' if change_pct < 0 else 'remain relatively stable' } "
        f"by {abs(round(change_pct, 2))}% over the next {horizon_days} days."
    )

    gemini_prompt = f"""You are an agricultural market intelligence assistant.
Crop: {crop}
Region: {region}
Scenario: {scenario}
Forecast horizon: {horizon_days} days
Projected change: {round(change_pct, 2)}% ({direction}), volatility: {volatility_hint}.

Using this information, write a concise but insightful narrative that covers:
- Price direction and key drivers (weather, NDVI, global demand, trade policy)
- Risks and uncertainties farmers should watch
- Recommended actions for farmers and policymakers
- Any notable supply-demand imbalance.

Use clear language and keep it under 200 words."""

    llm_narrative = gemini_insight(gemini_prompt)

    insights = {
        "start_price": start_price,
        "end_price": end_price,
        "change_pct": round(change_pct, 2),
        "direction": direction,
        "volatility_hint": volatility_hint,
        "commentary": base_commentary,
        "llm_narrative": llm_narrative,
    }

    return {
        "crop": crop,
        "region": region,
        "scenario": scenario,
        "history": history_dict,
        "forecast": forecast_dict,
        "insights": insights,
    }
