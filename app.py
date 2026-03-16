from flask import Flask, request, jsonify, render_template
from supabase import create_client
from groq import Groq
from dotenv import load_dotenv
import os
import json
import base64

# ── Load keys ─────────────────────────────────────────
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# ── Connect to services ───────────────────────────────
app      = Flask(__name__)
client   = Groq(api_key=GROQ_API_KEY)
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# ── Route 1: Home page ────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

# ── Route 2: Process uploaded image ──────────────────
@app.route("/extract", methods=["POST"])
def extract_tasks():
    # Get the uploaded image file
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file     = request.files["image"]
    filename = file.filename

    # Read image bytes and convert to base64
    image_bytes = file.read()
    image_b64   = base64.b64encode(image_bytes).decode("utf-8")

    # Detect image type from filename
    extension  = filename.rsplit(".", 1)[-1].lower()
    mime_types = {
        "jpg": "image/jpeg", "jpeg": "image/jpeg",
        "png": "image/png",  "webp": "image/webp",
        "gif": "image/gif"
    }
    mime_type = mime_types.get(extension, "image/jpeg")

    # Send image + instruction to Groq vision model
    response = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{mime_type};base64,{image_b64}"
                    }
                },
                {
                    "type": "text",
                    "text": """Look at this image carefully and extract every task, action item, or thing that needs to be done.

Respond ONLY with valid JSON in this exact format:
{
  "source": "brief description of what the image shows",
  "tasks": [
    "Task 1 description",
    "Task 2 description",
    "Task 3 description"
  ]
}

If no tasks are found, return an empty tasks array."""
                }
            ]
        }],
        max_tokens=1024
    )

    # Parse AI response
    ai_text = response.choices[0].message.content.strip()
    if ai_text.startswith("```"):
        ai_text = ai_text.split("```")[1]
        if ai_text.startswith("json"):
            ai_text = ai_text[4:]

    ai_data = json.loads(ai_text)
    source  = ai_data.get("source", filename)
    tasks   = ai_data.get("tasks", [])

    # Convert tasks list to a string for storage
    tasks_text = "\n".join([f"- {task}" for task in tasks])

    # Save to Supabase
    supabase.table("tasks").insert({
        "source": source,
        "tasks":  tasks_text
    }).execute()

    return jsonify({
        "success": True,
        "source":  source,
        "tasks":   tasks
    })

# ── Route 3: Get all past extractions ─────────────────
@app.route("/history", methods=["GET"])
def get_history():
    result = supabase.table("tasks") \
                     .select("*") \
                     .order("created_at", desc=True) \
                     .execute()
    return jsonify(result.data)

# ── Start server ──────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True)