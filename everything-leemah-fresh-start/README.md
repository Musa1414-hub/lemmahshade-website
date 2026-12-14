# Everythingleemah website

Flask storefront and deployable project files for Everythingleemah luxury
sunglasses and eyewear. Orders are currently completed through WhatsApp.

## What is included

- Storefront, product listing and details, cart, About and Contact pages.
- Protected admin sign-in and dashboard for adding, editing, and deleting products.
- Separate customer accounts, email verification, account wishlist, and optional
  opt-in new-product email announcements.
- Responsive styling, product imagery, and static HTML previews.
- Gunicorn, Docker, and Passenger/WSGI deployment entry points.

## Run locally

Requires Python 3.11 or newer and Node.js only if you want to run the JavaScript
syntax check. From this directory:

```zsh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export ADMIN_USERNAME='choose-a-private-username'
printf 'Choose an admin password: '
read -rs ADMIN_PASSWORD
printf '\n'
export ADMIN_PASSWORD
export FLASK_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
python app.py
```

Open `http://127.0.0.1:5001/`. Admin login is at
`http://127.0.0.1:5001/login`. If port 5001 is busy, stop the other app or use
`PORT=5002 python app.py`.

The password is hidden while entering it. Do not put real passwords in source
files or send them in chat. Flask also accepts environment variables loaded in
your shell; it does not automatically load `.env` files.

## Customer email

Customer registration and verification at `/account/signup` are disabled until
SMTP delivery is configured. Product messages go only to verified, opted-in
customers and include an unsubscribe link. Set the SMTP variables listed in
`.env.example` in your hosting provider's private environment settings. The
application uses SQLite; it does not currently support PostgreSQL.

## Deploy and connect a domain

A domain is an address, not a web server. Choose a hosting provider that
supports Python/Flask, deploy this project, configure the required environment
variables, and point the domain's DNS records to the site with HTTPS enabled.
Render Free supports custom domains, but its service sleeps when idle and its
local SQLite database and uploaded files are not durable. See
[DEPLOYMENT.md](DEPLOYMENT.md) before choosing it for a live store. Keep
`SESSION_COOKIE_SECURE=true` on an HTTPS production site.
Never upload `.env`, `instance/admin.env`, local databases, or virtual
environments.

The SQLite database and uploaded product photos must be stored on persistent,
writable host storage. Some container hosts erase files on redeploy; use their
persistent disk feature or choose a host that preserves the app's data. Do not
launch publicly until admin credentials, `FLASK_SECRET_KEY`, the storage
location, HTTPS, and product prices have been checked. Email signup requires
choosing an SMTP provider.

For PythonAnywhere, use `passenger_wsgi.py` as the WSGI entry point and install
the packages from `requirements.txt` in the host's virtual environment. For
Gunicorn hosts, use the included `Procfile` or run
`gunicorn --config gunicorn.conf.py passenger_wsgi:application`.

See [DEPLOYMENT.md](DEPLOYMENT.md) for environment-variable and hosting notes.

## Project layout

```text
app.py                 Flask routes, authentication, and SQLite data
passenger_wsgi.py      Passenger/PythonAnywhere WSGI entry point
gunicorn.conf.py       Gunicorn server settings
Procfile               Process command for supported hosts
Dockerfile             Container build instructions
requirements.txt       Python dependencies
runtime.txt            Python runtime hint
templates/             Flask HTML templates
static/style.css       Store and admin styling
static/script.js       Store interactions and customer wishlist sync
static/preview.js      Standalone HTML preview interactions
static/images/         Product and campaign image assets
tests/                 Isolated account/admin integration tests
instance/              Runtime SQLite database and private local credentials
```

Run the integration tests with:

```zsh
python -m unittest discover -s tests -v
```
