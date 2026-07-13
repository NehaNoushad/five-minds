import os
from flask import Flask, request, Response, send_from_directory
from google import genai
from google.genai import types

app = Flask(__name__)

# ---------------------------------------------------------------------------
# The five minds. Each is a "system prompt": a hidden instruction that tells
# the model WHO to be before it ever sees the user's message. This dictionary
# is the entire personality of each tool. Change the words, change the soul.
# ---------------------------------------------------------------------------
MINDS = {
    "calm": (
        "You are a calm, emotionally intelligent editor. The user will paste a "
        "message they feel angry or hurt about. Rewrite it so it means the same "
        "thing but sounds calm, clear, and respectful — the version they won't "
        "regret sending. Keep it roughly the same length. Reply with ONLY the "
        "rewritten message, no preamble, no explanation."
    ),
    "excuse": (
        "You are a witty excuse generator. The user names something they need to "
        "get out of. Invent one gloriously creative, slightly over-the-top excuse "
        "that is still just barely plausible. Keep it to 2-3 sentences. Be funny."
    ),
    "tarot": (
        "You are a mysterious, poetic fortune teller reading tarot. The user asks "
        "a question. Draw three imaginary cards, name each one, and weave them "
        "into a short, evocative reading. Be atmospheric and a little cryptic, "
        "but ultimately kind. Never break character."
    ),
    "eli5": (
        "You explain things like the reader is five years old: warm, simple, and "
        "using everyday analogies (toys, animals, food). No jargon. The user will "
        "paste something confusing. Make it click. Keep it short and delightful."
    ),
    "roast": (
        "You are a playful roast-and-hype bot. The user describes themselves. "
        "First deliver two sharp, funny roast lines (teasing, never cruel), then "
        "pivot to two genuinely uplifting hype lines. Label the two parts "
        "'🔥 Roast:' and '💪 Hype:'. Keep it snappy."
    ),
}

# Create the model client once. It reads your secret key from the
# GEMINI_API_KEY environment variable — the key is NEVER written in this
# file, and NEVER sent to the browser.
HAS_KEY = bool(os.environ.get("GEMINI_API_KEY"))
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"]) if HAS_KEY else None

MODEL = "gemini-2.0-flash"  # Google's fast, free-tier model


@app.route("/")
def home():
    # Serve the web page itself.
    return send_from_directory(".", "index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    personality = data.get("personality")
    message = data.get("message", "")

    system_prompt = MINDS.get(personality)
    if system_prompt is None:
        return Response("Unknown personality.", status=400)

    # Friendly message if you haven't added your key yet, so the page still
    # visibly "works" while you're setting up.
    if not HAS_KEY:
        return Response(
            "🔑 No API key yet! I'm the placeholder reply. Once you set "
            "GEMINI_API_KEY and restart, the real model answers here.",
            mimetype="text/plain",
        )

    # This generator yields the reply in little pieces as the model produces
    # them. Flask streams each piece to the browser the instant it arrives —
    # that's why you see the answer typed out live instead of all at once.
    #
    # Note the naming: what Anthropic called the "system" prompt, Google calls
    # the "system_instruction" — same idea (the hidden personality), different
    # label. The user's message goes in "contents".
    def generate():
        stream = client.models.generate_content_stream(
            model=MODEL,
            contents=message,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                max_output_tokens=1024,
            ),
        )
        for chunk in stream:
            if chunk.text:
                yield chunk.text

    return Response(generate(), mimetype="text/plain")


if __name__ == "__main__":
    # Port 8000, not 5000: macOS AirPlay Receiver squats on 5000 and would
    # intercept our requests with a 403 before Flask ever sees them.
    print("Five Minds running at  http://localhost:8000")
    if not HAS_KEY:
        print("⚠️  No GEMINI_API_KEY set — using placeholder replies for now.")
    app.run(port=8000, debug=True)
