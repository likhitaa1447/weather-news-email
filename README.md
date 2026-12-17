# Weather & News Email Reporter

A no-console, scheduled Python application that emails a factual weather report
for Coimbatore, Tamil Nadu, plus the two newest international and two newest
Indian news articles.

## Features

- Weather: Groq chat completions with browser search; asks for structured
  factual readings only (no advice or conversational weather commentary).
- News: FreeNewsAPI (`api.freenewsapi.io`) with the `x-api-key` header.
- Email: Gmail SMTP over SSL with an HTML and plain-text alternative.
- Automation: GitHub Actions, daily at 11:50 AM `Asia/Kolkata`.
- Secrets: credentials are read from environment variables, never committed.

## Repository layout

```text
.
├── .github/workflows/daily_report.yml
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── weather.py
│   ├── news.py
│   ├── email_sender.py
│   └── main.py
├── tests/test_email_sender.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## 1. Get API keys

1. Create a Groq API key: https://console.groq.com/keys
2. Create a FreeNewsAPI key: https://freenewsapi.io/user/login.php
3. In your Google Account, enable 2-Step Verification and create an App
   Password for this project. Use the 16-character app password, not your
   normal Google account password.

API references:
- Groq: https://console.groq.com/docs
- FreeNewsAPI: https://freenewsapi.io/docs/

## 2. Add GitHub Actions secrets

Push this project to a GitHub repository. Open:

**Repository → Settings → Secrets and variables → Actions → New repository secret**

Create these five repository secrets:

| Secret name | Value |
|---|---|
| `GROQ_API_KEY` | Your Groq API key |
| `FREENEWS_API_KEY` | Your FreeNewsAPI key |
| `SENDER_EMAIL` | Gmail address used to send |
| `RECEIVER_EMAIL` | Destination email address |
| `EMAIL_APP_PASSWORD` | Gmail App Password |

Optional repository variable:

- `GROQ_MODEL` = `openai/gpt-oss-120b`

If the variable is not created, the application uses `openai/gpt-oss-120b` by default. Browser search requires a Groq model that supports the built-in tool, such as `openai/gpt-oss-120b` or `openai/gpt-oss-20b`.
Never add actual credentials to `.env.example`, source files, or workflow YAML.

## 3. Run locally (optional test)

Python 3.11 or newer is recommended.

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and enter the five credentials locally. Do not commit `.env`.

Run the application:

```powershell
python -m src.main
```

This performs live API requests and sends a real email to the configured
receiver. To test without sending an email, run the unit tests below instead.

## 4. Run unit tests

```powershell
python -m unittest discover -s tests -v
```

The unit test checks email composition only; it does not call APIs or send email.

## 5. Enable the daily workflow

1. Commit and push the repository to GitHub.
2. Ensure the workflow file is on the repository's default branch.
3. Add all five GitHub repository secrets.
4. Open the repository's **Actions** tab.
5. Select **Daily Weather and News Email**.
6. Use **Run workflow** for a manual first run.

The scheduled workflow runs every day at **11:50 AM IST** using:

```yaml
on:
  schedule:
    - cron: "50 11 * * *"
      timezone: "Asia/Kolkata"
  workflow_dispatch:
```

GitHub's scheduler is not a precision alarm clock; scheduled runs may be
delayed during periods of high load. The workflow must exist on the default
branch, and scheduled workflows can be affected by repository inactivity or
GitHub service availability.

## 6. Troubleshooting

- **401 from Groq:** check `GROQ_API_KEY` and account/API access.
- **Groq model unavailable:** set `GROQ_MODEL` to a model enabled for your Groq
  account.
- **401 from FreeNewsAPI:** verify the key from your `freenewsapi.io` account.
- **No/too few articles:** the API may return fewer than two articles for the
  requested filters/date range. The program reports what is available; it
  never fabricates headlines.
- **Gmail authentication error:** use a Google App Password with 2-Step
  Verification, not your regular account password.
- **Email not arriving:** check spam, Gmail security settings, recipient
  spelling, and the Actions run logs.

## Notes on news selection

The India section requests English-language articles with country `IN`.
The international request omits the country filter (global coverage) and
removes duplicate URLs found in the India list. The API's `recent` ordering
is used, then results are sorted by publication timestamp. These are the
newest API-returned stories, not an editorial judgement of importance.

## Security

- Do not commit `.env`, app passwords, or API keys.
- Rotate any credential that is accidentally exposed.
- Limit repository access to people who should be able to trigger workflows
  that use your secrets.
