# Login Automation with JWT Capture

Automates login to app.hibeena.com and captures JWT token from API response.

## Setup

1. Install Python 3.10+
2. Install dependencies:
```bash
   pip install -r requirements.txt
   playwright install chromium
```
3. Copy `.env.example` to `.env` and add credentials
4. Run: `python login_automation.py`

## Usage

- Headless: `python login_automation.py`
- Headed: `python login_automation.py --headed`

## Output

JWT token saved to `auth.json` with timestamp.