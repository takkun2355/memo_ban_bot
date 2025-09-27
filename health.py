# health.py
from flask import Flask

app = Flask(__name__)

@app.route("/")
def health():
    return "OK", 200

def start_health_server():
    app.run(host="0.0.0.0", port=8080)
