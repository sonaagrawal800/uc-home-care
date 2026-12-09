# HomeCare AI on Streamlit — free version

Runs the full HomeCare AI prototype at **zero cost**:

- **Hosting:** Streamlit Community Cloud (free)
- **Code:** GitHub (free)
- **AI:** built-in rules engine that runs in each visitor's browser — no API key, no AI costs, almost no server work

Want real AI for free? Use **Option B** below (Groq, Gemini or OpenRouter free tiers). Claude is an optional paid **Option C**.

## Files

```
homecare-streamlit/
├── app.py                      Streamlit host (free mode by default)
├── requirements.txt            streamlit
├── homecare_component/index.html   the HomeCare AI app
└── .streamlit/
    ├── config.toml
    └── secrets.toml.example
```

## Deploy in 4 steps (about 15 minutes)

1. **GitHub:** create a repository (e.g. `homecare-ai`) and upload `app.py`, `requirements.txt`, the `homecare_component` folder and `.streamlit/config.toml`.
2. **Streamlit:** go to https://share.streamlit.io → sign in with GitHub → **Create app** → **Deploy a public app from GitHub** → repository `homecare-ai`, branch `main`, file `app.py`, App URL e.g. `homecare-ai`.
3. **Secrets** (Advanced settings → Secrets) — only one line:

   ```toml
   APP_URL = "https://homecare-ai.streamlit.app"
   ```

4. Click **Deploy**.

## Links

| Link | Opens |
|---|---|
| `https://homecare-ai.streamlit.app/?view=intro` | Mentor demo: professional intro + QR (fresh every time) |
| `https://homecare-ai.streamlit.app/?view=chat` | Customer chat — what the QR code encodes |

## What the free engine does

- **Recommendations:** scores each bookable service using the city's current and upcoming season, festivals in the next ~45 days and the four answers (style, to-do wish, occasion, city). "Always busy" gets up to 2 cards, others up to 3. Greetings and 5–8 word reasons come from a curated set.
- **Chat:** understands common phrases in English, Hinglish and Hindi:
  - "Remind me next month" / "agle hafte" / "अगले महीने याद दिलाना" → snooze
  - "My AC is working fine" / "AC theek chal raha hai" → no AC suggestions for 60 days
  - "I don't have a geyser" / "geyser nahi hai" → stop geyser suggestions
  - "Sofa cleaning ho gaya" → recorded as done
  - "Why?", "price?", "stop", "pause", "start again", "thanks", "hi"
- Anything else gets a friendly hint about what to try.

The rules engine is predictable and free, but less flexible than real AI: unusual questions get a generic answer.

## Keeping it free

- Community Cloud is free for public apps; there is nothing to pay.
- Apps sleep when nobody visits and wake up on the next visit (the first visitor waits a little). This also keeps resource use minimal.
- Don't add `ANTHROPIC_API_KEY` or `AI_MODE = "claude"` unless you want paid AI.

## Option B — use a free AI model (Groq, Google Gemini or OpenRouter)

Real AI replies at no cost, using a provider's free tier. No credit card is needed for Groq or Gemini's free tier. If the free tier is busy or rate-limited, the app automatically answers with the free built-in engine, so testers never see an error.

| Provider | Get a free key | Default model in the app |
|---|---|---|
| **Groq** (recommended: fast) | https://console.groq.com → API Keys | `openai/gpt-oss-120b` |
| **Google Gemini** | https://aistudio.google.com → Get API key | `gemini-2.5-flash` |
| **OpenRouter** | https://openrouter.ai → Keys | none: set `LLM_MODEL` to a model ending in `:free` |

Free-tier limits change often. Groq's free tier is rate-limited (typically around 30 requests a minute and up to about 1,000 a day on most models, and may be reduced); Gemini's free tier is set per project. Check the provider's console for your current limits. Each Day-15 heads-up or chat reply uses one request.

**Setup:** in Streamlit **Settings → Secrets**, add (Groq example):

```toml
APP_URL = "https://homecare-ai.streamlit.app"
AI_MODE = "llm"
LLM_PROVIDER = "groq"
GROQ_API_KEY = "gsk_..."
```

Gemini instead: `LLM_PROVIDER = "gemini"` and `GEMINI_API_KEY = "AIza..."`.
OpenRouter instead: `LLM_PROVIDER = "openrouter"`, `OPENROUTER_API_KEY = "sk-or-..."` and `LLM_MODEL = "...:free"`.
Optional: `LLM_MODEL = "..."` to change the model, `MAX_AI_CALLS_PER_SESSION = 30` to cap use per visitor.

Save, then **Manage app → ⋮ → Reboot**. Nothing to add to `requirements.txt`.
Remove `AI_MODE` (or set it to `"rules"`) to go back to the built-in engine.

> Keep free keys in Streamlit Secrets only, never in GitHub. Don't enable billing on the provider account if you want to be sure nothing is ever charged.

## Option C — Claude (paid, optional)

1. Add `anthropic` as a new line in `requirements.txt`.
2. Secrets: `AI_MODE = "claude"`, `ANTHROPIC_API_KEY = "sk-ant-..."`, optional `ANTHROPIC_MODEL = "claude-haiku-5-5"`.
3. Set a spend limit at https://console.anthropic.com.
