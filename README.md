# LifeLink — Community Welfare Platform

**Tagline:** Connecting Needs. Empowering Lives.

LifeLink is a Streamlit prototype that connects community members with food assistance,
education support, healthcare information, volunteers, NGOs and community events.

## Features
- User registration and login
- Food, education and healthcare assistance request forms
- NGO directory with verification status
- Volunteer network and community events
- Request tracking, notifications and an impact dashboard
- **LifeLink Chatbot:** a predefined FAQ chatbot with selectable questions and reviewed answers
- English and Tamil FAQ responses

## Chatbot details
The chatbot uses a fixed set of predefined questions and answers. It does not use a
generative AI model, external AI provider, API key, Hugging Face token or paid inference.
It responds only to the questions in its list.

## GitHub repository structure
Keep the following structure at the repository root:
```text
app.py
requirements.txt
README.md
.streamlit/config.toml
database/__init__.py
database/db.py
services/__init__.py
services/chatbot.py
services/i18n.py
tests/__init__.py
```

The old `services/ai.py` file may remain in the repository but is no longer imported or
used by the app. No AI token is required.

## Deploy on Streamlit Community Cloud
1. Upload the contents of this project folder to the root of the GitHub repository.
2. Set the Streamlit **Main file path** to `app.py`.
3. No AI-related Streamlit Secrets are needed for the FAQ chatbot.
4. Commit changes and let Streamlit restart.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Prototype and safety notes
- SQLite is suitable for a prototype; hosted ephemeral storage may not persist reliably
  across restarts or redeployments. Use managed persistent storage for a real deployment.
- Do not enter real passwords, government ID numbers or unnecessary sensitive information.
- Healthcare content is informational only, not diagnosis or treatment advice.
- LifeLink is not an emergency response service and does not guarantee assistance.
