from typing import List, Dict, Any, Tuple
import statistics
from .gemini_client import gemini_insight

def detect_price_anomalies(series: List[Dict[str, Any]], z_thresh: float = 2.0) -> Tuple[List[Dict[str, Any]], str]:
    if not series:
        return [], ""
    prices = [point["price"] for point in series]
    mean = statistics.mean(prices)
    stdev = statistics.pstdev(prices) or 1.0

    anomalies: List[Dict[str, Any]] = []
    for idx, point in enumerate(series):
        date = point["date"]
        price = point["price"]
        z = (price - mean) / stdev
        if abs(z) >= z_thresh:
            anomalies.append(
                {
                    "index": idx,
                    "date": date,
                    "price": price,
                    "z_score": round(z, 2),
                    "type": "spike" if z > 0 else "crash",
                }
            )

    summary_prompt = f"""You are an agricultural risk advisor.

We detected these price anomalies (date, price, type, z-score):
{anomalies}

Explain in simple language for farmers:
- What these anomalies mean
- Possible reasons (weather, policy change, export/import, etc.)
- What farmers and local markets should watch for next season
Keep it under 180 words."""

    narrative = gemini_insight(summary_prompt) if anomalies else ""
    return anomalies, narrative
