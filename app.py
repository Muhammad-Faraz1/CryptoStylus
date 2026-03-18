from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import nltk
from textstat import textstat
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.styles import getSampleStyleSheet
import io
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Ensure required NLTK data is available
try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt")

try:
    nltk.data.find("taggers/averaged_perceptron_tagger")
except LookupError:
    nltk.download("averaged_perceptron_tagger")


scam_corpus = [
    "URGENT: 100% GUARANTEED RETURNS! BUY NOW",
    "LAST CHANCE! 10X YOUR MONEY IN 24 HOURS",
]

legit_corpus = [
    "Based on my analysis, this project might have potential",
    "Could be interesting to watch, but DYOR always",
]


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "app": "CryptoStylus"}), 200


@app.route("/api/analyze", methods=["POST"])
def analyze_message():
    data = request.json or {}
    text = data.get("text", "")

    if not text or len(text.strip()) < 20:
        return (
            jsonify({"error": "Text must be at least 20 characters long."}),
            400,
        )

    features = extract_features(text)
    risk_result = calculate_risk(features)
    similarity = compare_to_corpus(text)

    return jsonify(
        {
            "features": [
                {
                    "name": name,
                    "score": value,
                    "color": feature_risk_color(name, value),
                }
                for name, value in features.items()
            ],
            "risk": risk_result,
            "similarity": similarity,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
    )


@app.route("/api/generate-pdf", methods=["POST"])
def generate_pdf():
    data = request.json or {}
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("CryptoStylus Risk Analysis Report", styles["Title"]))
    story.append(Spacer(1, 12))

    risk = data.get("risk", {})
    features = data.get("features", [])

    story.append(
        Paragraph(f"Risk Level: {risk.get('level', 'N/A')}", styles["Heading2"])
    )
    story.append(
        Paragraph(
            f"Overall Risk Score: {risk.get('score', 'N/A')}", styles["Normal"]
        )
    )
    story.append(
        Paragraph(
            f"Confidence: {risk.get('confidence', 'N/A')}%", styles["Normal"]
        )
    )
    story.append(Spacer(1, 16))

    table_data = [["Feature", "Score", "Risk Level"]]
    for feature in features:
        table_data.append(
            [
                feature.get("name", ""),
                str(feature.get("score", "")),
                feature.get("color", ""),
            ]
        )

    table = Table(table_data)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 14),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ]
        )
    )
    story.append(table)

    doc.build(story)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="cryptostylus_report.pdf",
        mimetype="application/pdf",
    )


def extract_features(text: str):
    features = {
        "imperative_density": count_imperatives(text),
        "certainty_markers": count_certainty_words(text),
        "urgency_cues": count_urgency_words(text),
        "hedging_count": count_hedging_words(text),
        "exaggeration_count": count_exaggeration_words(text),
        "sentence_length": textstat.avg_sentence_length(text),
        "readability": textstat.flesch_reading_ease(text),
    }
    return features


def count_imperatives(text: str) -> int:
    imperative_words = [
        "buy",
        "sell",
        "enter",
        "go",
        "join",
        "act",
        "move",
        "purchase",
        "invest",
    ]
    lowered = text.lower()
    return sum(lowered.count(word) for word in imperative_words)


def count_certainty_words(text: str) -> int:
    certainty_words = [
        "guaranteed",
        "100%",
        "definitely",
        "absolutely",
        "certainly",
        "undoubtedly",
    ]
    lowered = text.lower()
    return sum(lowered.count(word) for word in certainty_words)


def count_urgency_words(text: str) -> int:
    urgency_words = [
        "now",
        "urgent",
        "immediately",
        "hurry",
        "limited",
        "last chance",
        "final",
    ]
    lowered = text.lower()
    return sum(lowered.count(word) for word in urgency_words)


def count_hedging_words(text: str) -> int:
    hedging_words = [
        "maybe",
        "perhaps",
        "possibly",
        "might",
        "could",
        "may",
        "seems",
        "appears",
    ]
    lowered = text.lower()
    return sum(lowered.count(word) for word in hedging_words)


def count_exaggeration_words(text: str) -> int:
    exaggeration_words = [
        "massive",
        "huge",
        "explosive",
        "insane",
        "unbelievable",
        "epic",
        "monster",
    ]
    lowered = text.lower()
    return sum(lowered.count(word) for word in exaggeration_words)


def calculate_risk(features):
    risk_score = 0
    risk_score += features["imperative_density"] * 3
    risk_score += features["certainty_markers"] * 4
    risk_score += features["urgency_cues"] * 4
    risk_score -= features["hedging_count"] * 3
    risk_score += features["exaggeration_count"] * 3

    risk_score = max(0, min(100, risk_score))

    if risk_score < 30:
        level = "LOW"
        color = "low"
        emoji = "😊"
    elif risk_score < 60:
        level = "MEDIUM"
        color = "medium"
        emoji = "🤔"
    else:
        level = "HIGH"
        color = "high"
        emoji = "⚠️"

    confidence = min(95, 70 + (len(features) * 2))

    return {
        "score": risk_score,
        "level": level,
        "color": color,
        "emoji": emoji,
        "confidence": confidence,
    }


def compare_to_corpus(text: str):
    lowered = text.lower()
    scam_similarity = sum(
        1
        for scam in scam_corpus
        if any(word in lowered for word in scam.lower().split())
    )
    legit_similarity = sum(
        1
        for legit in legit_corpus
        if any(word in lowered for word in legit.lower().split())
    )

    total = scam_similarity + legit_similarity
    if total == 0:
        return {"scam": 0, "legit": 0}

    return {
        "scam": round((scam_similarity / total) * 100, 2),
        "legit": round((legit_similarity / total) * 100, 2),
    }


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

