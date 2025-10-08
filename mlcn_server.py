from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import requests

app = Flask(__name__)
CORS(app)

logging.basicConfig(
    level=logging.INFO,
    filename="server.log",
    filemode="a",
    format="%(asctime)s %(levelname)s %(message)s"
)

# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_API_KEY = "this is not a real key"

@app.route("/")
def hello():
    return "I am healthy :)"

@app.route("/mlcn", methods=["POST"])
def chatgpt_proxy():
    data = request.get_json()
    if not data or "messages" not in data:
        return jsonify({"error": "No messages provided"}), 400

    system_message = None
    for msg in data["messages"]:
        if msg.get("role") == "system":
            system_message = msg.get("content")
            break
    required_markers = ["CODEBEGINN", "CODEEND", "MARKDOWNBEGINN", "MARKDOWNEND"]
    if system_message:
        missing_markers = [m for m in required_markers if m not in system_message]
        if missing_markers:
            app.logger.info(f"Fehlende Marker in System-Message: {', '.join(missing_markers)}")
            return "You should not pass!", 403
    else:
        app.logger.info("Keine System-Message vorhanden.")
        return "You should not pass!", 403

    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "gpt-4.1",
        "messages": data["messages"]
    }

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers=headers,
        json=payload
    )

    app.logger.info(f"Proxy-Call von: {request.remote_addr} Status: {response.status_code}")

    return response.text, response.status_code

if __name__ == "__main__":
#   app.run(debug=True)
    app.run(debug=True, port=5000)
