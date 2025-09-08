# SSL Certificate Checker Backend

A simple Flask backend that checks SSL certificates using:
1. API Ninjas (primary)
2. SSL Labs API (fallback)

## Setup

1. Clone repo
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run locally:
   ```bash
   export API_NINJAS_KEY=your_api_key
   python app.py
   ```

## Deploy

- Works on Render/Heroku.
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`
- Add environment variable:
  - `API_NINJAS_KEY=your_api_key`
