# Operational Security Check

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Configure email:
   - Open `config.py` and set `EMAIL_ADDRESS` and `EMAIL_PASSWORD`.

3. Run the application:
   ```
   python app.py
   ```

4. Access in browser:
   - Home: http://localhost:5000/home
   - Dashboard: http://localhost:5000/dashboard

## Deployment

- Push to GitHub and connect to Render.com or Heroku.
- Render build command: `pip install -r requirements.txt`
- Render start command: `gunicorn app:app`
