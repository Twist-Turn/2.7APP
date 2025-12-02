from typing import Dict, Any, List
from .data_sources import get_available_crops, get_historical_market_data
from .gemini_client import gemini_insight

def _score_crop(crop: str, region: str, risk_level: float) -> Dict[str, float]:
    history = get_historical_market_data(crop, region)[-120:]
    prices = [p.price for p in history]
    if len(prices) < 2:
        return {"expected_return": 0.0, "volatility": 0.0, "score": 0.0}
    start, end = prices[0], prices[-1]
    ret = (end - start) / start * 100 if start else 0
    mean = sum(prices) / len(prices)
    var = sum((x - mean) ** 2 for x in prices) / (len(prices) - 1)
    volatility = (var ** 0.5) / mean * 100 if mean else 0
    score = ret - risk_level * volatility
    return {
        "expected_return": round(ret, 2),
        "volatility": round(volatility, 2),
        "score": round(score, 2),
    }

def recommend_crop_mix(
    region: str,
    budget: float,
    risk_level: float,
    objectives: Dict[str, float],
) -> Dict[str, Any]:
    crops = get_available_crops()
    metrics = {c: _score_crop(c, region, risk_level) for c in crops}

    min_score = min(m["score"] for m in metrics.values())
    shifted = {c: m["score"] - min_score + 1e-6 for c, m in metrics.items()}
    total = sum(shifted.values())
    weights = {c: v / total for c, v in shifted.items()}

    allocations: List[Dict[str, Any]] = []
    for crop, w in weights.items():
        m = metrics[crop]
        allocations.append(
            {
                "crop": crop,
                "share": round(w, 3),
                "expected_return": m["expected_return"],
                "volatility": m["volatility"],
                "score": m["score"],
                "allocated_budget": round(budget * w, 2),
            }
        )
    allocations.sort(key=lambda x: x["score"], reverse=True)

    gemini_prompt = f"""You are a government agricultural policy advisor.

Region: {region}
Total subsidy / policy budget: {budget}
Risk level (0=neutral,1=very risk averse): {risk_level}
Objectives weights (0–1): {objectives}
Suggested crop allocations (share & budget): {allocations}

Explain in detail:
- Why the top 2 crops should receive priority
- How this mix balances profit, price stability, and sustainability
- What this means for small and marginal farmers
- Concrete policy levers (MSP, insurance, irrigation support, R&D, etc.)

Write it in under 250 words, clear and actionable."""

    policy_narrative = gemini_insight(gemini_prompt)

    summary = (
        f"For region {region}, the optimizer recommends focusing on "
        f"{allocations[0]['crop']} and {allocations[1]['crop']} while keeping a diversified mix "
        f"to manage volatility and long-term sustainability."
    )

    return {
        "region": region,
        "budget": budget,
        "risk_level": risk_level,
        "objectives": objectives,
        "allocations": allocations,
        "policies": [],
        "summary": summary,
        "llm_policy_narrative": policy_narrative,
    }
