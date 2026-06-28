from flask import Flask, request, render_template, jsonify
import joblib
import time   # ✅ IMPORTANT ADDED

app = Flask(__name__)

# 🤖 Load models
crop_model = joblib.load("crop_model.pkl")
fert_model = joblib.load("fertilizer_model.pkl")


# 🌱 GLOBAL STATE
data = {
    "crop": "Waiting...",
    "fertilizer_name": "Waiting...",
    "fertilizer_quantity": "0 kg/acre",
    "N": 0,
    "P": 0,
    "K": 0,
    "M": 0
}
# 🌱 Stores manual prediction separately
manual_data = None


# ⏱️ SENSOR TIMER (NEW FIX)
last_update_time = time.time()


# 🌾 Crop prediction
def predict_crop(n, p, k):
    temp = 25
    humidity = 60
    ph = 6.5
    rainfall = 100

    return crop_model.predict([[n, p, k, temp, humidity, ph, rainfall]])[0]


# ⚖️ Quantity calculation
def calc_qty(n, p, k):
    ideal_n, ideal_p, ideal_k = 120, 60, 80

    return round((max(0, ideal_n-n) +
                  max(0, ideal_p-p) +
                  max(0, ideal_k-k)) * 0.1, 2)


# 🌱 Fertilizer prediction
def predict_fertilizer(n, p, k, crop):

    temperature = 25
    humidity = 60
    moisture = 40
    soil_type = 1

    crop_map = {
        "rice": 0,
        "maize": 1,
        "cotton": 2,
        "groundnut": 3,
        "wheat": 4
    }

    crop_encoded = crop_map.get(str(crop).lower(), 0)

    raw = fert_model.predict([[temperature, humidity, moisture, soil_type, crop_encoded]])[0]

    raw = str(raw).strip()

    fertilizer_map = {
        "28-28-0": "DAP (Di-Ammonium Phosphate)",
        "20-20-20": "Balanced NPK Fertilizer",
        "10-26-26": "Complex Fertilizer",
        "17-17-17": "Balanced Fertilizer",
        "Urea": "Urea Fertilizer",
        "0": "DAP (Di-Ammonium Phosphate)",
        "1": "Urea Fertilizer",
        "2": "Complex Fertilizer",
        "3": "Balanced Fertilizer"
    }

    fert_name = fertilizer_map.get(raw, "Organic Compost Recommended")

    qty = calc_qty(n, p, k)

    return fert_name, qty


# 📡 ESP32 INPUT ROUTE
# 📡 ESP32 INPUT ROUTE
@app.route('/data', methods=['POST'])
def receive():

    global data, last_update_time

    d = request.get_json(force=True)

    n = int(d.get("N", 0))
    p = int(d.get("P", 0))
    k = int(d.get("K", 0))
    m = int(d.get("M", 0))

    # ⏱️ UPDATE TIME
    last_update_time = time.time()

    # 🌾 Crop Prediction
    crop = predict_crop(n, p, k)

    # 🌱 Fertilizer Prediction
    fert_name, fert_qty = predict_fertilizer(n, p, k, crop)

    data = {
        "crop": crop,
        "fertilizer_name": fert_name,
        "fertilizer_quantity": f"{fert_qty} kg/acre",
        "N": n,
        "P": p,
        "K": k,
        "M": m
    }

    print("FINAL OUTPUT:", data)

    return jsonify({"status": "OK"})


# 📡 Return latest data for Live Dashboard
@app.route("/get_data")
def get_data():

    global data, last_update_time

    if time.time() - last_update_time > 5:
        return jsonify({
            "crop": "Sensor Disconnected",
            "fertilizer_name": "No Data",
            "fertilizer_quantity": "0 kg/acre",
            "N": 0,
            "P": 0,
            "K": 0,
            "M": 0
        })

    return jsonify(data)


# 🌐 DASHBOARD + MANUAL PREDICTION
# 🌐 DASHBOARD + MANUAL PREDICTION
@app.route("/", methods=["GET", "POST"])
def home():

    global data, manual_data, last_update_time

    # ESP32 status
    sensor_status = "Connected"

    if time.time() - last_update_time > 5:
        sensor_status = "Disconnected"

    # ===== Manual Prediction =====
    if request.method == "POST":

        n = int(request.form["N"])
        p = int(request.form["P"])
        k = int(request.form["K"])

        m = 40

        crop = predict_crop(n, p, k)

        fert_name, fert_qty = predict_fertilizer(n, p, k, crop)

        manual_data = {
            "crop": crop,
            "fertilizer_name": fert_name,
            "fertilizer_quantity": f"{fert_qty} kg/acre",
            "N": n,
            "P": p,
            "K": k,
            "M": m
        }
    display_data = manual_data if manual_data else data
    return render_template(
        "index.html",
        data=display_data,
        sensor_status=sensor_status
    )
# 🚀 RUN APP
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)