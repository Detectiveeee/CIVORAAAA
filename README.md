# CIVORA

CIVORA (Civic Intelligence, Voice, Observation & Responsible Action) is a privacy-conscious civic-learning and reporting platform built with Python and Streamlit.

## Features

- Premium responsive civic-tech interface
- Secure registration and login with bcrypt password hashing
- AI civic assistant in English and Hindi
- Privacy-conscious issue reporting and status workflows
- AI-assisted categorisation, summaries, and awareness guidance
- Image rule/sign scanner with clear verification disclaimers
- Interactive civic scenarios, points, progress, and achievements
- Plotly analytics with date and category filters
- Personal activity and moderator review views
- SQLite automatic initialisation
- Gemini AI mode and clearly labelled demo mode

## Technology stack

- Python
- Streamlit
- Google `google-genai` SDK
- SQLite
- Pandas
- Plotly
- Pillow
- bcrypt
- python-dotenv

## Project structure

```text
civora/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── modules/
│   ├── __init__.py
│   ├── database.py
│   ├── authentication.py
│   ├── ai_engine.py
│   ├── reporting.py
│   ├── analytics.py
│   ├── scenarios.py
│   ├── scanner.py
│   └── utilities.py
├── assets/
│   ├── styles.css
│   └── images/
└── data/
    └── .gitkeep
```

## Local setup

From the project directory:

```powershell
cd civora
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit.

## Gemini API setup

The application first checks Streamlit secrets and then the environment variable `GEMINI_API_KEY`.

Local environment:

1. Copy `.env.example` to `.env`.
2. Replace `your_gemini_api_key_here` with your key.
3. Restart Streamlit.

Streamlit secrets format:

```toml
GEMINI_API_KEY = "YOUR_KEY"
```

If no key is available or the Gemini service fails, CIVORA automatically uses clearly labelled demo responses. It never substitutes demo text for live AI responses.

## Streamlit Community Cloud deployment

1. Upload this project to GitHub.
2. Open Streamlit Community Cloud and create an app.
3. Select the repository.
4. Set the main file path to `app.py`.
5. In **App settings → Secrets**, add:

```toml
GEMINI_API_KEY = "YOUR_KEY"
```

6. Deploy the app.

The API key is not required to start in demo mode.

## GitHub upload

```powershell
cd civora
git init
git add .
git commit -m "Build CIVORA civic intelligence platform"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Do not commit `.env`, `.streamlit/secrets.toml`, the SQLite database, or uploaded images.

## Security and privacy

- Passwords are hashed using bcrypt.
- Database queries use parameterised statements.
- Reports are associated with the signed-in user and private to that user unless moderator permissions are granted.
- CIVORA does not perform facial recognition or identity tracking.
- Uploaded observations should not include identifiable people or sensitive information.
- Reports are observations, not proof or accusations.
- Scanned text is visually detected text, not independently verified regulation.
