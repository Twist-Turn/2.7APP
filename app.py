from flask import Flask, render_template, request, jsonify
from market_model.forecasting import generate_market_forecast
from market_model.rl_agent import recommend_crop_mix
from market_model.anomalies import detect_price_anomalies
from market_model.data_sources import get_available_crops, get_regions, get_mock_current_market_snapshot

app = Flask(__name__)

@app.route("/")
def index():
    crops = get_available_crops()
    regions = get_regions()
    snapshot = get_mock_current_market_snapshot()
    preview = generate_market_forecast("Wheat", "Global", horizon_days=30, scenario="baseline")
    series = preview["history"] + preview["forecast"]
    anomalies, anomaly_narrative = detect_price_anomalies(series)
    return render_template(
        "index.html",
        crops=crops,
        regions=regions,
        snapshot=snapshot,
        preview_forecast=preview,
        anomalies=anomalies,
        anomaly_narrative=anomaly_narrative,
    )

@app.route("/forecast", methods=["GET", "POST"])
def forecast():
    crops = get_available_crops()
    regions = get_regions()
    result = None
    if request.method == "POST":
        crop = request.form.get("crop")
        region = request.form.get("region")
        horizon = int(request.form.get("horizon_days", 90))
        scenario = request.form.get("scenario", "baseline")
        result = generate_market_forecast(crop, region, horizon_days=horizon, scenario=scenario)
    return render_template("forecast.html", crops=crops, regions=regions, result=result)

@app.route("/policy-sim", methods=["GET", "POST"])
def policy_sim():
    crops = get_available_crops()
    regions = get_regions()
    sim_result = None
    if request.method == "POST":
        region = request.form.get("region")
        budget = float(request.form.get("policy_budget", 1000000))
        risk_level = float(request.form.get("risk_level", 0.5))
        objectives = {
            "profit": float(request.form.get("obj_profit", 0.5)),
            "stability": float(request.form.get("obj_stability", 0.3)),
            "sustainability": float(request.form.get("obj_sustainability", 0.2)),
        }
        sim_result = recommend_crop_mix(region, budget, risk_level, objectives)
    return render_template("policy_sim.html", crops=crops, regions=regions, sim_result=sim_result)

@app.route("/alerts")
def alerts():
    preview = generate_market_forecast("Maize", "Global", horizon_days=60, scenario="baseline")
    series = preview["history"] + preview["forecast"]
    anomalies, narrative = detect_price_anomalies(series)
    return render_template("alerts.html", anomalies=anomalies, narrative=narrative)

@app.route("/api/forecast", methods=["POST"])
def api_forecast():
    data = request.get_json(force=True)
    crop = data.get("crop", "Wheat")
    region = data.get("region", "Global")
    horizon = int(data.get("horizon_days", 90))
    scenario = data.get("scenario", "baseline")
    result = generate_market_forecast(crop, region, horizon_days=horizon, scenario=scenario)
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
