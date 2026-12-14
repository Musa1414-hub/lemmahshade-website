# Local run and deployment setup

## Run locally

From the project directory, set a private admin username and password, then start
Flask:

```zsh
export ADMIN_USERNAME='choose-a-private-username'
read -s 'ADMIN_PASSWORD?Choose a private admin password: '
echo
export ADMIN_PASSWORD
export FLASK_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
python3 app.py
```

Keep the terminal open and visit `http://127.0.0.1:5001/login`. Do not type the
password into chat or put it in the deployment ZIP.

For the locally generated credentials on this Mac, you can instead run
`source instance/admin.env` before `python3 app.py`. That private file is ignored
by the project and is never included in the deployment archive. Create new
production credentials and a separate production secret key in PythonAnywhere;
do not upload or reuse this local credentials file.

## Customer accounts and email

Customer signup requires a configured SMTP sender so the app can verify email
addresses. Product announcements go only to verified customers who opted in,
and each message includes an unsubscribe link. The app does not send email until
SMTP settings are configured.

Set these environment variables using the credentials and values supplied by
your email provider:

- `SMTP_HOST`
- `SMTP_PORT` (usually `587` with TLS or `465` with SSL)
- `SMTP_USERNAME`
- `SMTP_PASSWORD`
- `SMTP_USE_TLS` (`true` for TLS, normally on port 587)
- `SMTP_USE_SSL` (`true` for SSL, normally on port 465; do not enable both)
- `EMAIL_FROM` (a sender address verified by the provider)
- `PUBLIC_BASE_URL` (the public HTTPS website address, recommended in production)

Customers sign up at `/account/signup`, verify their email, then sign in at
`/account/login`. Their saved wishlist is tied to their account. Admin access
remains separate at `/login`.

## PythonAnywhere

Upload and extract the deployment ZIP into a directory under your PythonAnywhere
home folder. Configure the web app's WSGI file to add that project directory to
`sys.path` and import `app` as `application`. Set `ADMIN_USERNAME`,
`ADMIN_PASSWORD`, `FLASK_SECRET_KEY`, `SESSION_COOKIE_SECURE=true`, and the SMTP
settings in the private WSGI configuration before reloading the web app. Never
include those secrets in uploaded source files or the ZIP.

The store currently uses WhatsApp for orders; customer accounts do not include
online checkout or order history.

## Render Free

The root-level `render.yaml` defines a free Frankfurt web service, uses Gunicorn,
generates a private Flask secret, requests admin credentials privately in the
Render Dashboard, and attaches `leemahshades.online`. It does not configure any
paid Render services.

Render's Free web service supports custom domains and managed TLS. Once the
custom domain is verified, the `onrender.com` address can be disabled so
visitors use the custom domain. Render's free service sleeps after 15 minutes
without traffic and can take about a minute to wake. Render also warns that
free instances are not intended for production.

This app stores its SQLite database and admin-uploaded product images on the
local filesystem. Render Free has ephemeral storage: those files can be lost
when the service sleeps, restarts, or redeploys. The app may therefore need to
be re-seeded and admin changes or uploads may disappear. Do not rely on this
free deployment for durable customer or catalog data.

To deploy, connect the project repository to Render and select the Blueprint
defined by `render.yaml`. Enter `ADMIN_USERNAME` and `ADMIN_PASSWORD` privately
when prompted; never commit them. After the service is created, add its
`onrender.com` hostname as the target for the root and `www` CNAME records in
Cloudflare. Remove old redirects to PythonAnywhere and remove any `AAAA`
records. Keep the CNAME records DNS-only until Render verifies the domain and
issues its TLS certificate; set Cloudflare SSL/TLS mode to Full. Then test
`https://leemahshades.online` and `https://www.leemahshades.online`.

Cloudflare must be active for the domain before its DNS records can control
traffic. Render's free plan also has usage limits; exhausting them can suspend
the service or prevent new builds. Customer email signup remains unavailable
unless SMTP is configured, and Render Free blocks outbound SMTP on ports 25,
465, and 587.
