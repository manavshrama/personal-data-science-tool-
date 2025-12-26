# AI Chatbot — Offline Streamlit Dashboard

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/<your-username>/<repo>/main)

A production-ready, offline Streamlit dashboard with a built-in rule-based chatbot for EDA, data conversion and visualizations.

Features
- Upload CSV, Excel (.xlsx), TXT, JSON
- Convert between formats (TXT/JSON ↔ CSV/Excel)
- EDA: head/tail, describe, missing matrix, correlation heatmap, distributions, outlier detection
- Visualizations: Matplotlib, Seaborn, Plotly, Folium maps
- Offline rule-based chatbot to drive actions via natural commands (no AI / no Internet)

Quick start
1. Create a Python 3.14.2 environment
2. Install dependencies:

   pip install -r requirements.txt

3. Run the app:

   streamlit run app.py

Notes
- The project includes `openpyxl` as an optional engine to support `.xlsx` read/write with Pandas. If you strictly want no extra packages, let me know and I will remove it and limit Excel features.
- This project is fully offline and uses keyword-based intent routing only (no calls to external AI services).
Chatbot commands examples
- show eda
- find missing values
- plot correlation heatmap
- create histogram of <column>
- create bar chart of <y> by <x>
- group by <col> and sum(<metric>) as bar chart
- plot latitude longitude map
- create country choropleth
- create state choropleth

UI / UX
- Sidebar contains navigation and chat examples
- Responsive layout and lightweight Tailwind-like CSS included (`assets/custom.css`)

Map examples
- Example country dataset: `examples/countries_sample.csv`
- Example US states dataset: `examples/us_states_sample.csv`


## Testing & Continuous Integration ✅

Run tests locally (recommended in a virtualenv):

1. Install dev dependencies:

   pip install -r requirements-dev.txt

   or with Makefile:

   make install-dev

2. Run tests:

   pytest -q

A GitHub Actions workflow (`.github/workflows/ci.yml`) is included and will run tests on push/PR against Python 3.14.


## Deploying to Streamlit Community Cloud ☁️

You can host the app on Streamlit Community Cloud (free tier) with a few simple steps:

1. Push this repository to GitHub (public or private).
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **New app** → choose the repository and branch (e.g., `main`) → set the **Main file** to `app.py` → click **Deploy**.
4. Streamlit Cloud will install dependencies from `requirements.txt` automatically during build. Ensure `requirements.txt` lists runtime packages such as `streamlit`, `pandas`, `numpy`, `plotly`, `folium`, `openpyxl`, `matplotlib`, and `seaborn`.

Notes & tips
- This repo includes `.streamlit/config.toml` which configures the server and theme used by Streamlit Cloud.
- If your app needs secrets (API keys, tokens), set them in the Streamlit Cloud app settings under **Advanced** → **Secrets** (do not commit secrets to the repo).
- Streamlit instances are ephemeral; use downloads/exports or external services for persistent storage.

Accessibility
- The help modal is keyboard-accessible (press `/` to focus Quick send, `Esc` to close the help modal) and includes focus trapping and ARIA labels.
- Visual focus outlines are enabled for inputs and buttons (`assets/custom.css` includes focus styles).

If you want, I can also add a Dockerfile for exact Python 3.14 runtime compatibility (useful if Streamlit Cloud doesn't offer the exact minor runtime you need).


## Docker (optional) 🐳

If you prefer to run the app in an isolated container with Python 3.14:

Build the image:

```bash
make docker-build
# or
# docker build -t ai-chatbot:latest .
```

Run locally:

```bash
make docker-run
# or
# docker run --rm -p 8501:8501 ai-chatbot:latest
```

Notes
- The included `Dockerfile` uses `python:3.14-slim` and installs `requirements.txt`.
- The `.dockerignore` excludes unnecessary files from the image.

## Streamlit badge (add after you create the app)

After you create the app on Streamlit Cloud you can add a badge or link like this in the README:

```markdown
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/<your-username>/<repo>/main)
```

Replace `<your-username>` and `<repo>` with your GitHub username and repository name.
