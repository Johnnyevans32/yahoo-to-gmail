# Yahoo to Gmail

Copies new mail from a Yahoo inbox into a Gmail inbox every 10 minutes, with the original sender, subject, date and attachments. Runs free on GitHub Actions.

## Setup

1. Yahoo: Account Info > Account security > Generate app password. Copy it.
2. Gmail: turn on 2-Step Verification, then go to myaccount.google.com/apppasswords and create one. Copy it.
3. In this repo: Settings > Secrets and variables > Actions > New repository secret. Add:
   - `YAHOO_EMAIL`
   - `YAHOO_APP_PASSWORD`
   - `GMAIL_EMAIL`
   - `GMAIL_APP_PASSWORD`
4. Actions tab > Yahoo to Gmail > Run workflow, to test.

Messages already in Gmail (same Message-ID) are skipped, so nothing is copied twice. Yahoo mail is left untouched.
