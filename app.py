import os
from flask import Flask, request, Response, send_from_directory
from groq import Groq

app = Flask(__name__)

# Absolute path to this file's folder, so index.html is found no matter what
# the working directory is — important once this runs on Vercel's servers.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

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
# GROQ_API_KEY environment variable — the key is NEVER written in this
# file, and NEVER sent to the browser.
HAS_KEY = bool(os.environ.get("GROQ_API_KEY"))
client = Groq(api_key=os.environ["GROQ_API_KEY"]) if HAS_KEY else None

MODEL = "llama-3.3-70b-versatile"  # a capable open model, free on Groq


@app.route("/")
def home():
    # Serve the web page itself.
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    personality = data.get("personality")
    message = data.get("message", "")

    # The five built-in minds look up their instruction from MINDS. The sixth,
    # "custom", carries its instruction from the browser in the "system" field —
    # the user wrote it themselves. Fall back to a plain assistant if empty.
    if personality == "custom":
        system_prompt = data.get("system", "").strip() or "You are a helpful assistant."
    else:
        system_prompt = MINDS.get(personality)
        if system_prompt is None:
            return Response("Unknown personality.", status=400)

    # Friendly message if you haven't added your key yet, so the page still
    # visibly "works" while you're setting up.
    if not HAS_KEY:
        return Response(
            "🔑 No API key yet! I'm the placeholder reply. Once you set "
            "GROQ_API_KEY and restart, the real model answers here.",
            mimetype="text/plain",
        )

    # This generator yields the reply in little pieces as the model produces
    # them. Flask streams each piece to the browser the instant it arrives —
    # that's why you see the answer typed out live instead of all at once.
    #
    # Groq's style: the personality and the user's message are both sent as
    # "messages", each tagged with a role. The "system" message is the hidden
    # personality; the "user" message is what was typed.
    def generate():
        try:
            stream = client.chat.completions.create(
                model=MODEL,
                max_tokens=1024,
                stream=True,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message},
                ],
            )
            for chunk in stream:
                text = chunk.choices[0].delta.content
                if text:
                    yield text
        except Exception as e:
            # If the model call fails, show the reason in the browser instead
            # of a silent blank reply. (Lesson learned the hard way.)
            yield f"\n\n⚠️ The model call failed: {e}"

    return Response(generate(), mimetype="text/plain")


if __name__ == "__main__":
    # Port 8000, not 5000: macOS AirPlay Receiver squats on 5000 and would
    # intercept our requests with a 403 before Flask ever sees them.
    print("Five Minds running at  http://localhost:8000")
    if not HAS_KEY:
        print("⚠️  No GROQ_API_KEY set — using placeholder replies for now.")
    app.run(port=8000, debug=True)
