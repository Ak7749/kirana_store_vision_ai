"""model.py
Simple hackathon-friendly prediction logic.
"""

from __future__ import annotations

from typing import Dict


def get_location_score(location: str) -> float:
    """Return a location multiplier used in sales estimation."""
    if not location or not location.strip():
        return 0.8

    metro_cities = {"delhi", "mumbai", "bangalore"}
    normalized_location = location.strip().lower()

    if normalized_location in metro_cities:
        return 1.5

    return 1.0


def predict_sales(brightness: float, edge_density: float, location: str) -> Dict[str, object]:
    """Estimate daily and monthly sales with a simple confidence score.

    Inputs:
    - brightness: mean grayscale pixel value (0 to 255)
    - edge_density: ratio of edge pixels to total pixels (0 to 1)
    - location: city/location name
    """
    location_score = get_location_score(location)

    # Keep the formula simple and interpretable for quick demos.
    base_sales = 3000
    brightness_impact = (brightness / 255.0) * 1200
    edge_impact = edge_density * 1800

    estimated_daily_sales = (base_sales + brightness_impact + edge_impact) * location_score

    # Provide a practical daily range (+/-10%).
    daily_min = round(estimated_daily_sales * 0.9, 2)
    daily_max = round(estimated_daily_sales * 1.1, 2)

    monthly_sales = round(estimated_daily_sales * 30, 2)

    # Simple confidence: cap at 95%, keep a baseline of 60%.
    confidence_score = min(95.0, 60.0 + (brightness / 255.0) * 20.0 + edge_density * 15.0)

    # Lightweight risk flag for demo: lower confidence means higher risk.
    if confidence_score < 70:
        risk_flag = "High"
    elif confidence_score < 82:
        risk_flag = "Medium"
    else:
        risk_flag = "Low"

    daily_sales = round(estimated_daily_sales, 2)

    return {
        "daily_sales": daily_sales,
        "daily_sales_range": (daily_min, daily_max),
        "monthly_sales": monthly_sales,
        "confidence_score": round(confidence_score, 2),
        "risk_flag": risk_flag,
    }
