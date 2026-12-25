# Caldemere Café Chronicles — Scenario RPG (Claude Sonnet 5.6 + VS Code + Streamlit)

An interactive college romantic-comedy & metabolic slice-of-life Scenario RPG set at **Caldemere University**, powered by **Anthropic Claude Sonnet 5.6** (`claude-sonnet-5-6`) as the main Game Master model and built for **VS Code**, **Git**, and one-click deployment on **Streamlit Community Cloud**.

## Main AI Engine: Claude Sonnet 5.6 (`claude-sonnet-5-6`)

- Uses Anthropic's **`claude-sonnet-5-6`** Messages API (`thinking: {"type": "adaptive"}` + configurable `output_config.effort` from `low` to `max`, defaulting to `medium`) — or OpenRouter's `anthropic/claude-sonnet-5.6` if an `sk-or-...` key is supplied.
- Every single turn injects the exact live Mifflin-St Jeor metabolic state, current `kg`/`lbs` weight, `Bust–Waist–Hips–Thigh` measurements, outfit seam tension, stomach fullness, and secret-discovery boundaries into Claude Sonnet 5.6's system prompt so its prose describes **every present female character's appearance and unintentional weight-gain denial** with mathematical fidelity.
- Includes an automatic offline procedural fallback if no API key is entered yet.

## Setting Up Your API Key

- **On Streamlit Community Cloud:** Open your deployed app's **Settings -> Secrets** and paste:
  ```toml
  ANTHROPIC_API_KEY = "sk-ant-..."
  ```
- **Locally in VS Code:** Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` (git-ignored) and add your key, set `$env:ANTHROPIC_API_KEY`, or paste your key directly into the Streamlit Sidebar.

## Run Locally in VS Code

1. Open this folder (`C:\Users\hanso\Downloads\New`) in **VS Code**.
2. Install dependencies in the VS Code Terminal:
   ```powershell
   pip install -r requirements.txt
   ```
3. Press **F5** (or run `streamlit run app.py`).

## Push via Git & Deploy on Streamlit

```powershell
git remote add origin https://github.com/<your-username>/<your-repo-name>.git
git branch -M main
git push -u origin main
```
Then deploy `app.py` at [share.streamlit.io](https://share.streamlit.io).
