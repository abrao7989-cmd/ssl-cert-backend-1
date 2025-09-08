from flask import Flask, request, jsonify
from flask_cors import CORS
import requests, os, time

app = Flask(__name__)
CORS(app)

API_NINJAS_KEY = os.environ.get("API_NINJAS_KEY")

@app.route("/")
def home():
    return {"status": "ok", "service": "SSL Checker Backend"}

@app.route("/ssl", methods=["GET"])
def ssl_check():
    domain = request.args.get("domain")
    if not domain:
        return jsonify({"ok": False, "error": "Missing domain parameter"}), 400

    trace = []

    # Try API Ninjas
    try:
        if API_NINJAS_KEY:
            url = f"https://api.api-ninjas.com/v1/sslcheck?domain={domain}"
            headers = {"X-Api-Key": API_NINJAS_KEY}
            r = requests.get(url, headers=headers, timeout=15)
            if r.ok:
                data = r.json()
                return jsonify({
                    "ok": True,
                    "source": "api-ninjas",
                    "result": data
                })
            else:
                trace.append(f"api_ninjas: {r.status_code} {r.text}")
        else:
            trace.append("api_ninjas: no key provided")
    except Exception as e:
        trace.append(f"api_ninjas: {str(e)}")

    # Fallback: SSL Labs
    try:
        start_url = f"https://api.ssllabs.com/api/v3/analyze?host={domain}&publish=off&all=done"
        while True:
            r = requests.get(start_url, timeout=30)
            data = r.json()
            if data.get("status") in ["READY", "ERROR"]:
                break
            time.sleep(10)

        if data.get("status") == "READY":
            endpoints = data.get("endpoints", [])
            if endpoints:
                endpoint = endpoints[0]
                result = {
                    "provider": "ssl-labs",
                    "domain": domain,
                    "grade": endpoint.get("grade"),
                    "status": data.get("status"),
                    "raw": data
                }
                return jsonify({"ok": True, "source": "ssl-labs", "result": result})
            else:
                trace.append("ssl_labs: no endpoints")
        else:
            trace.append(f"ssl_labs: status {data.get('status')}")
    except Exception as e:
        trace.append(f"ssl_labs: {str(e)}")

    return jsonify({"ok": False, "error": "Both providers failed.", "trace": trace}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
