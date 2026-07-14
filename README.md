# 🧠 Five Minds

A tiny web app with **five AI personalities** you can switch between on one page.
Pick a mind, type, and watch the answer stream in live — word by word.

| Mind | What it does |
|------|--------------|
| 🧘 Calm-Down Rewriter | Rewrites an angry message into one you won't regret sending |
| 🎭 Excuse Generator | Invents a creative excuse to get you out of anything |
| 🧒 Explain Like I'm 5 | Turns anything confusing into something simple |
| 🔥 Roast / Hype Bot | Roasts you, then hypes you back up |
| ✨ Your Own | Write your own personality on the spot and chat with it |

## How it works

Two small programs:

- **Frontend** (`index.html`) — the web page: HTML, CSS, and a little JavaScript.
  Runs in your browser.
- **Backend** (`app.py`) — a small [Flask](https://flask.palletsprojects.com/)
  server that holds the secret API key and talks to the AI model. Runs on your
  machine.

The frontend never sees the key — it just asks the backend to talk to the model
on its behalf. Each personality is simply a different *system instruction* (a
hidden prompt) swapped in on the backend.

The app is **model-agnostic**: it currently uses [Groq](https://groq.com)
(running Meta's Llama), but swapping to a different provider only touches a few
lines in `app.py`. It has already been swapped between three providers this way.

## Run it yourself

1. **Install the dependencies:**
   ```bash
   python3 -m pip install --user flask groq
   ```

2. **Get a free API key** from [Groq](https://console.groq.com)
   (free tier, no credit card needed).

3. **Run the server**, passing your key in as an environment variable —
   never paste it into the code:
   ```bash
   GROQ_API_KEY="your-key-here" python3 app.py
   ```

4. Open **http://localhost:8000** in your browser.

> ⚠️ **Never commit your API key.** It's a password. It stays in your terminal
> (as an environment variable), never in a file. If a key ever leaks, delete it
> and make a new one.

## Notes

- Uses port **8000** (macOS reserves port 5000 for AirPlay).
- Built as a learning project — a first step into web development and AI APIs.
