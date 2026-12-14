import math
import os
import re
import secrets
import smtplib
import ssl
import sqlite3
from email.message import EmailMessage
from contextlib import contextmanager
from functools import wraps
from pathlib import Path
from urllib.parse import quote
from xml.etree.ElementTree import Element, SubElement, tostring

from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32),
    DATABASE=str(INSTANCE_DIR / "everythingleemah.sqlite3"),
    ADMIN_USERNAME=os.environ.get("ADMIN_USERNAME", "").strip(),
    ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD", ""),
    SMTP_HOST=os.environ.get("SMTP_HOST", ""),
    SMTP_PORT=int(os.environ.get("SMTP_PORT", "587")),
    SMTP_USERNAME=os.environ.get("SMTP_USERNAME", ""),
    SMTP_PASSWORD=os.environ.get("SMTP_PASSWORD", ""),
    SMTP_USE_TLS=os.environ.get("SMTP_USE_TLS", "true").lower() == "true",
    SMTP_USE_SSL=os.environ.get("SMTP_USE_SSL", "false").lower() == "true",
    EMAIL_FROM=os.environ.get("EMAIL_FROM", ""),
    PUBLIC_BASE_URL=os.environ.get("PUBLIC_BASE_URL", "").rstrip("/"),
    MAX_CONTENT_LENGTH=9 * 1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get(
        "SESSION_COOKIE_SECURE", "false"
    ).lower() == "true",
)
app.config["ADMIN_CONFIGURED"] = bool(
    app.config["ADMIN_USERNAME"] and app.config["ADMIN_PASSWORD"]
)

IMAGE_DIR = BASE_DIR / "static" / "images"
UPLOAD_DIR = IMAGE_DIR / "products"
WHATSAPP_NUMBER = "+27 61 959 2520"
WHATSAPP_LINK = "https://wa.me/27619592520"
ORDER_CTA = "Kindly send a DM / WhatsApp 061 959 2520 to order"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class MailDeliveryError(RuntimeError):
    pass


@contextmanager
def get_db():
    connection = sqlite3.connect(app.config["DATABASE"])
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db():
    with get_db() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL CHECK (price >= 0),
                image TEXT NOT NULL,
                description TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS app_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                email_verified INTEGER NOT NULL DEFAULT 0,
                email_notifications INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS customer_wishlist (
                customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
                product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
                PRIMARY KEY (customer_id, product_id)
            )
            """
        )
        count = connection.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0]
        catalog_seeded = connection.execute(
            "SELECT value FROM app_meta WHERE key = 'catalog_seeded'"
        ).fetchone()
        catalog_products = [
            (
                "Everyday Classic",
                899.00,
                "/static/images/everyday-classic.webp",
                "A polished black full-rim optical frame with softly squared "
                "lenses and a slim bridge.",
            ),
            (
                "Studio Square",
                749.00,
                "/static/images/studio-square.webp",
                "A glossy black square frame with sculpted edges and a "
                "bold, balanced profile.",
            ),
            (
                "Modern Detail",
                799.00,
                "/static/images/modern-detail-card.png",
                "A geometric black optical frame with clear lenses and "
                "subtle silver temple accents.",
            ),
            (
                "Silverline Metal",
                799.00,
                "/static/images/silverline-optical.jpeg",
                "A fine silver-tone metal optical frame with rounded "
                "rectangular lenses and adjustable nose pads.",
            ),
            (
                "Tortoise Cat-Eye",
                849.00,
                "/static/images/tortoise-cat-eye.jpeg",
                "A slim tortoiseshell cat-eye optical frame with an "
                "upswept outer corner and polished temples.",
            ),
            (
                "Havana Oval",
                899.00,
                "/static/images/havana-oval-optical.jpeg",
                "A warm tortoiseshell oval optical frame with a softly "
                "rounded front and sculpted temples.",
            ),
            (
                "Tortoise Accent Sun",
                999.00,
                "/static/images/tortoise-accent-sun.jpeg",
                "A bold square sunglass frame with transparent warm-toned "
                "rims, tortoiseshell accents, and dark lenses.",
            ),
            (
                "Noir Cat-Eye Sun",
                1099.00,
                "/static/images/black-cat-eye-sun.jpeg",
                "A glossy black cat-eye sunglass frame with dark lenses "
                "and gold-tone temple details.",
            ),
            (
                "Cocoa Oval Sun",
                1199.00,
                "/static/images/cocoa-oval-sun.jpeg",
                "A deep burgundy oval sunglass frame with warm brown lenses "
                "and a gold-tone temple accent.",
            ),
            (
                "Noir & Gold Optical",
                1099.00,
                "/static/images/black-gold-optical.jpeg",
                "A black rectangular optical frame with clear lenses "
                "and gold-tone metal temples.",
            ),
            (
                "Noir Statement Sun",
                999.00,
                "/static/images/noir-statement-sun.webp",
                "A sculptural black rectangular sunglass frame with dark "
                "lenses and a bold full-rim front.",
            ),
            (
                "Structured Black Optical",
                899.00,
                "/static/images/structured-black-optical.webp",
                "A classic black rectangular optical frame with clear "
                "lenses and a strong full-rim silhouette.",
            ),
            (
                "Petal Pink Optical",
                849.00,
                "/static/images/petal-pink-optical.webp",
                "A translucent blush pink cat-eye optical frame with "
                "clear lenses and gold-tone temple hinges.",
            ),
            (
                "GG cat eye",
                380.00,
                "/static/images/products/8330d87670a6f3a1-IMG_7037.jpeg",
                "These sunglasses have a Cat-Eye / Butterfly frame shape "
                "with a slightly rounded design.",
            ),
            (
                "Ysl",
                380.00,
                "/static/images/products/33fc41a0e3971564-IMG_6055.jpeg",
                "Oval shape, can also be used as prescription sunglasses.",
            ),
            (
                "Purple GG cat eye",
                380.00,
                "/static/images/products/ed9dd2bb6e120d3d-IMG_7036.jpeg",
                "These sunglasses have a Cat-Eye / Butterfly frame shape "
                "with a slightly rounded design; prescription worthy.",
            ),
            (
                "Prada blue light blocking",
                380.00,
                "/static/images/products/ddd540f3d717ca1a-IMG_6623.jpeg",
                "Oversized tortoiseshell cat-eye frames.",
            ),
            (
                "GG",
                380.00,
                "/static/images/products/894c9d12f9f3e13e-F3E7BF31-"
                "7F1B-4D4F-9121-BDF45ECE35E7.png",
                "Crystal transparent butterfly frames, also suitable for "
                "prescription sunglasses.",
            ),
            (
                "Prada",
                380.00,
                "/static/images/products/2016a14b10724402-IMG_6053.jpeg",
                "Oversized black geometric frames with wide, bold black "
                "arms and gold Prada detailing.",
            ),
            (
                "Unisex Chromeheart",
                350.00,
                "/static/images/products/8cde1ca998b7b3f7-IMG_7047.jpeg",
                "Black and silver semi-rimless rectangular frames.",
            ),
            (
                "Chromeheart",
                350.00,
                "/static/images/products/39ead2b72096f57a-IMG_7046.jpeg",
                "Luxury tortoiseshell square frames.",
            ),
            (
                "Maybach",
                380.00,
                "/static/images/products/1c08492f0673f3ea-IMG_7052.jpeg",
                "Gunmetal oversized square aviators with a bold, "
                "sophisticated, sporty look.",
            ),
            (
                "Tomford",
                350.00,
                "/static/images/products/8e2ff2c951289e18-IMG_7048.jpeg",
                "Elegant sunglasses with dark reddish lenses.",
            ),
            (
                "TM 2",
                350.00,
                "/static/images/products/bd2d4fa6f4495abb-IMG_7050.jpeg",
                "Gold-yellow mirrored tinted lenses in a double aviator style.",
            ),
        ]
        if count == 0 and catalog_seeded is None:
            connection.executemany(
                """
                INSERT INTO products (name, price, image, description)
                VALUES (?, ?, ?, ?)
                """,
                catalog_products,
            )
        legacy_products = [
            (
                "The Leemah Edit",
                "/static/images/sunglasses-01.svg",
                "A timeless oversized silhouette with softly sculpted frames. "
                "Made for sunlit afternoons and a confident everyday look.",
                "Everyday Classic",
                "/static/images/everyday-classic.webp",
                "A polished black full-rim optical frame with softly squared "
                "lenses and a slim bridge.",
            ),
            (
                "Golden Hour",
                "/static/images/sunglasses-02.svg",
                "A refined cat-eye frame with a warm, golden attitude. "
                "An effortless statement from brunch to the beach.",
                "Studio Square",
                "/static/images/studio-square.webp",
                "A glossy black square frame with sculpted edges and a "
                "bold, balanced profile.",
            ),
            (
                "Sunday Muse",
                "/static/images/sunglasses-03.svg",
                "Clean lines and a modern finish meet all-day comfort in "
                "this polished, easy-to-style essential.",
                "Modern Detail",
                "/static/images/modern-detail-card.png",
                "A geometric black optical frame with clear lenses and "
                "subtle silver temple accents.",
            ),
        ]
        for (
            old_name,
            old_image,
            old_description,
            new_name,
            new_image,
            new_description,
        ) in legacy_products:
            connection.execute(
                "UPDATE products SET image = ? WHERE image = ?",
                (new_image, old_image),
            )
            connection.execute(
                """
                UPDATE products SET name = ?, description = ?
                WHERE name = ? AND description = ?
                """,
                (new_name, new_description, old_name, old_description),
            )
        if catalog_seeded is None:
            for product in catalog_products[3:]:
                connection.execute(
                    """
                    INSERT INTO products (name, price, image, description)
                    SELECT ?, ?, ?, ?
                    WHERE NOT EXISTS (SELECT 1 FROM products WHERE image = ?)
                    """,
                    (*product, product[2]),
                )
            connection.execute(
                "INSERT INTO app_meta (key, value) VALUES ('catalog_seeded', '1')"
            )


def get_products():
    with get_db() as connection:
        return connection.execute(
            "SELECT * FROM products ORDER BY id DESC"
        ).fetchall()


def get_product(product_id):
    with get_db() as connection:
        return connection.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not app.config["ADMIN_CONFIGURED"]:
            return redirect(url_for("login"))
        if not session.get("is_admin"):
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def customer_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("customer_id"):
            return redirect(url_for("customer_login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def csrf_protected(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if request.method == "POST":
            expected = session.get("_csrf_token", "")
            submitted = request.form.get("_csrf_token") or request.headers.get(
                "X-CSRF-Token", ""
            )
            if not expected or not secrets.compare_digest(
                expected.encode("utf-8"), submitted.encode("utf-8")
            ):
                abort(400)
        return view(*args, **kwargs)

    return wrapped


def get_customer(customer_id):
    if not customer_id:
        return None
    with get_db() as connection:
        return connection.execute(
            "SELECT * FROM customers WHERE id = ?", (customer_id,)
        ).fetchone()


def customer_wishlist(customer_id):
    if not customer_id:
        return []
    with get_db() as connection:
        return [
            row["product_id"]
            for row in connection.execute(
                """
                SELECT product_id FROM customer_wishlist
                WHERE customer_id = ? ORDER BY product_id
                """,
                (customer_id,),
            )
        ]


def email_serializer(salt):
    return URLSafeTimedSerializer(app.config["SECRET_KEY"], salt=salt)


def external_url(endpoint, **values):
    path = url_for(endpoint, **values)
    base_url = app.config["PUBLIC_BASE_URL"] or request.url_root.rstrip("/")
    return f"{base_url}{path}"


def email_is_configured():
    return bool(app.config["SMTP_HOST"] and app.config["EMAIL_FROM"])


def send_email(recipient, subject, body):
    if not email_is_configured():
        raise MailDeliveryError("Email delivery is not configured.")
    if bool(app.config["SMTP_USERNAME"]) != bool(app.config["SMTP_PASSWORD"]):
        raise MailDeliveryError("Both SMTP username and password are required.")
    if not app.config["SMTP_USE_TLS"] and not app.config["SMTP_USE_SSL"]:
        raise MailDeliveryError("SMTP encryption must be enabled.")

    message = EmailMessage()
    message["From"] = app.config["EMAIL_FROM"]
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)

    if app.config["SMTP_USE_SSL"]:
        smtp = smtplib.SMTP_SSL(
            app.config["SMTP_HOST"],
            app.config["SMTP_PORT"],
            timeout=20,
            context=ssl.create_default_context(),
        )
    else:
        smtp = smtplib.SMTP(
            app.config["SMTP_HOST"], app.config["SMTP_PORT"], timeout=20
        )
    with smtp:
        if app.config["SMTP_USE_TLS"] and not app.config["SMTP_USE_SSL"]:
            smtp.starttls(context=ssl.create_default_context())
        if app.config["SMTP_USERNAME"]:
            smtp.login(app.config["SMTP_USERNAME"], app.config["SMTP_PASSWORD"])
        smtp.send_message(message)


def send_verification_email(customer):
    token = email_serializer("customer-email-verification").dumps(
        customer["id"]
    )
    verify_url = external_url("verify_email", token=token)
    send_email(
        customer["email"],
        "Confirm your Everythingleemah account",
        "Welcome to Everythingleemah.\n\n"
        "Confirm your email address to activate your account:\n"
        f"{verify_url}\n\n"
        "If you did not create this account, you can ignore this email.",
    )


def send_product_announcements(product):
    with get_db() as connection:
        customers = connection.execute(
            """
            SELECT email FROM customers
            WHERE email_verified = 1 AND email_notifications = 1
            ORDER BY id
            """
        ).fetchall()
    if not customers:
        return 0

    product_url = external_url("product", product_id=product["id"])
    body = (
        f"A new style has arrived at Everythingleemah: {product['name']}\n\n"
        f"Price: R{product['price']:,.2f}\n"
        f"Discover the frame: {product_url}\n\n"
        f"Think fashion, Think us.\n"
        f"Order on WhatsApp: {WHATSAPP_NUMBER}\n\n"
    )
    sent = 0
    for customer in customers:
        token = email_serializer("customer-email-unsubscribe").dumps(
            customer["email"].casefold()
        )
        unsubscribe_url = external_url("unsubscribe_email", token=token)
        send_email(
            customer["email"],
            "New eyewear at Everythingleemah",
            f"{body}Unsubscribe from product announcements:\n{unsubscribe_url}",
        )
        sent += 1
    return sent


def valid_product_image_path(image):
    prefix = "/static/images/"
    if not image.startswith(prefix):
        return False
    relative_path = image[len(prefix):]
    if not relative_path or "\\" in relative_path:
        return False
    image_root = IMAGE_DIR.resolve()
    candidate = (IMAGE_DIR / relative_path).resolve()
    try:
        candidate.relative_to(image_root)
    except ValueError:
        return False
    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp", ".svg"}
    return candidate.suffix.lower() in allowed_extensions and candidate.is_file()


def save_product_image(upload):
    filename = upload.filename or ""
    suffix = Path(filename).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise ValueError("Upload a JPG, PNG, or WebP image.")

    safe_stem = secure_filename(Path(filename).stem)
    if not safe_stem:
        raise ValueError("Choose an image with a valid filename.")

    header = upload.stream.read(12)
    upload.stream.seek(0)
    valid_signatures = {
        ".jpg": header.startswith(b"\xff\xd8\xff"),
        ".jpeg": header.startswith(b"\xff\xd8\xff"),
        ".png": header.startswith(b"\x89PNG\r\n\x1a\n"),
        ".webp": header.startswith(b"RIFF") and header[8:12] == b"WEBP",
    }
    if not valid_signatures[suffix]:
        raise ValueError("The uploaded file does not match its image format.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    stored_name = f"{secrets.token_hex(8)}-{safe_stem[:80]}{suffix}"
    upload.save(UPLOAD_DIR / stored_name)
    return f"/static/images/products/{stored_name}"


@app.context_processor
def inject_brand_details():
    cart_count = sum(session.get("cart", {}).values())
    csrf_token = session.setdefault("_csrf_token", secrets.token_urlsafe(32))
    customer = get_customer(session.get("customer_id"))
    return {
        "brand_name": "Everythingleemah",
        "slogan": "Think fashion, Think us.",
        "whatsapp_number": WHATSAPP_NUMBER,
        "whatsapp_link": WHATSAPP_LINK,
        "order_cta": ORDER_CTA,
        "cart_count": cart_count,
        "csrf_token": csrf_token,
        "customer": customer,
        "customer_logged_in": customer is not None,
        "customer_wishlist_ids": customer_wishlist(customer["id"]) if customer else [],
        "email_delivery_configured": email_is_configured(),
    }


@app.template_filter("money")
def money(value):
    return f"R{float(value):,.2f}"


@app.route("/")
def home():
    featured_products = get_products()[:3]
    return render_template("index.html", products=featured_products)


@app.route("/shop")
def shop():
    query = request.args.get("q", "").strip()[:80]
    sort = request.args.get("sort", "featured")
    max_price_value = request.args.get("max_price", "")
    max_price = None
    if max_price_value in {"750", "800", "900", "1000"}:
        max_price = float(max_price_value)

    products = get_products()
    if query:
        normalized_query = query.casefold()
        products = [
            item
            for item in products
            if normalized_query in item["name"].casefold()
            or normalized_query in item["description"].casefold()
        ]
    if max_price is not None:
        products = [item for item in products if item["price"] <= max_price]

    sorters = {
        "featured": lambda item: -item["id"],
        "price-low": lambda item: item["price"],
        "price-high": lambda item: -item["price"],
        "name": lambda item: item["name"].casefold(),
    }
    if sort not in sorters:
        sort = "featured"
    products.sort(key=sorters[sort])
    return render_template(
        "shop.html",
        products=products,
        query=query,
        sort=sort,
        max_price=max_price_value,
    )


@app.route("/product/<int:product_id>")
def product(product_id):
    item = get_product(product_id)
    if item is None:
        abort(404)
    return render_template("product.html", product=item)


@app.route("/robots.txt")
def robots_txt():
    sitemap_url = external_url("sitemap")
    content = "\n".join(
        (
            "User-agent: *",
            "Allow: /",
            "Disallow: /admin",
            "Disallow: /login",
            "Disallow: /cart",
            "Disallow: /account",
            f"Sitemap: {sitemap_url}",
            "",
        )
    )
    return app.response_class(content, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    public_endpoints = ("home", "shop", "about", "contact")
    locations = [
        external_url(endpoint) for endpoint in public_endpoints
    ] + [
        external_url("product", product_id=product["id"])
        for product in get_products()
    ]

    urlset = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for location in locations:
        url = SubElement(urlset, "url")
        SubElement(url, "loc").text = location

    xml = tostring(urlset, encoding="utf-8", xml_declaration=True)
    return app.response_class(xml, mimetype="application/xml")


@app.post("/cart/add/<int:product_id>")
def add_to_cart(product_id):
    if get_product(product_id) is None:
        abort(404)
    cart = session.get("cart", {})
    key = str(product_id)
    cart[key] = int(cart.get(key, 0)) + 1
    session["cart"] = cart
    flash("Added to your bag.", "success")
    return redirect(url_for("cart"))


@app.route("/cart", methods=["GET", "POST"])
def cart():
    cart_items = []
    total = 0.0
    cart_data = session.get("cart", {})
    if request.method == "POST":
        action = request.form.get("action")
        product_id = request.form.get("product_id", "")
        if action == "remove" and product_id in cart_data:
            cart_data.pop(product_id)
        elif action == "update" and product_id in cart_data:
            try:
                quantity = int(request.form.get("quantity", "1"))
            except ValueError:
                quantity = 1
            if quantity < 1:
                cart_data.pop(product_id)
            else:
                cart_data[product_id] = min(quantity, 99)
        session["cart"] = cart_data
        return redirect(url_for("cart"))

    products = {
        str(item["id"]): item
        for item in get_products()
    }
    for product_id, quantity in cart_data.items():
        item = products.get(product_id)
        if item is None:
            continue
        subtotal = item["price"] * quantity
        total += subtotal
        cart_items.append(
            {"product": item, "quantity": quantity, "subtotal": subtotal}
        )

    order_lines = [
        f'{entry["quantity"]} x {entry["product"]["name"]}'
        for entry in cart_items
    ]
    order_message = "Hello Everythingleemah, I would like to order: " + ", ".join(
        order_lines
    )
    whatsapp_checkout = f"{WHATSAPP_LINK}?text={quote(order_message)}"
    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total,
        whatsapp_checkout=whatsapp_checkout,
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/account/signup", methods=["GET", "POST"])
@csrf_protected
def customer_signup():
    if session.get("customer_id"):
        return redirect(url_for("account"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().casefold()
        password = request.form.get("password", "")
        email_notifications = request.form.get("email_notifications") == "on"
        if not EMAIL_PATTERN.fullmatch(email) or len(email) > 254:
            flash("Enter a valid email address.", "error")
        elif len(password) < 12 or len(password) > 128:
            flash("Choose a password between 12 and 128 characters.", "error")
        elif not email_is_configured():
            flash(
                "Customer sign-up is unavailable until email delivery is configured. "
                "Please try again later.",
                "error",
            )
        else:
            try:
                with get_db() as connection:
                    result = connection.execute(
                        """
                        INSERT INTO customers
                            (email, password_hash, email_notifications)
                        VALUES (?, ?, ?)
                        """,
                        (
                            email,
                            generate_password_hash(password),
                            int(email_notifications),
                        ),
                    )
                customer = get_customer(result.lastrowid)
            except sqlite3.IntegrityError:
                flash(
                    "An account already uses that email. Please sign in or request "
                    "a new verification email.",
                    "error",
                )
            else:
                try:
                    send_verification_email(customer)
                except (MailDeliveryError, smtplib.SMTPException, OSError):
                    flash(
                        "Your account was saved, but we could not send the "
                        "verification email. Check your email settings and request "
                        "another verification email.",
                        "error",
                    )
                    return redirect(url_for("customer_login"))
                flash(
                    "Check your inbox for the email verification link.",
                    "success",
                )
                return redirect(url_for("customer_login"))
    return render_template("customer_signup.html")


@app.route("/account/verify/<token>", methods=["GET", "POST"])
@csrf_protected
def verify_email(token):
    try:
        customer_id = email_serializer("customer-email-verification").loads(
            token, max_age=24 * 60 * 60
        )
    except SignatureExpired:
        return render_template("verify_email.html", verification_status="expired")
    except BadSignature:
        return render_template("verify_email.html", verification_status="invalid")

    customer = get_customer(customer_id)
    if customer is None:
        return render_template("verify_email.html", verification_status="invalid")
    if request.method == "POST":
        with get_db() as connection:
            connection.execute(
                "UPDATE customers SET email_verified = 1 WHERE id = ?",
                (customer_id,),
            )
        session.clear()
        session["customer_id"] = customer_id
        flash("Your email is verified. Welcome to Everythingleemah.", "success")
        return redirect(url_for("account"))
    return render_template(
        "verify_email.html",
        verification_status="ready" if not customer["email_verified"] else "verified",
        verification_token=token,
    )


@app.post("/account/resend-verification")
@csrf_protected
def resend_verification():
    email = request.form.get("email", "").strip().casefold()
    if not EMAIL_PATTERN.fullmatch(email) or len(email) > 254:
        flash("Enter the email address you used to sign up.", "error")
        return redirect(url_for("customer_login"))
    with get_db() as connection:
        customer = connection.execute(
            "SELECT * FROM customers WHERE email = ? AND email_verified = 0",
            (email,),
        ).fetchone()
    if customer is not None:
        try:
            send_verification_email(customer)
        except (MailDeliveryError, smtplib.SMTPException, OSError):
            flash(
                "We could not send the verification email. Check the email "
                "settings and try again later.",
                "error",
            )
            return redirect(url_for("customer_login"))
    flash(
        "If that address has an unverified account, a new verification email "
        "has been sent.",
        "success",
    )
    return redirect(url_for("customer_login"))


@app.route("/account/login", methods=["GET", "POST"])
@csrf_protected
def customer_login():
    if session.get("customer_id"):
        return redirect(url_for("account"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().casefold()
        password = request.form.get("password", "")
        customer = None
        if EMAIL_PATTERN.fullmatch(email):
            with get_db() as connection:
                customer = connection.execute(
                    "SELECT * FROM customers WHERE email = ?", (email,)
                ).fetchone()
        if customer is None or not check_password_hash(
            customer["password_hash"], password
        ):
            flash("That email or password was not recognised.", "error")
        elif not customer["email_verified"]:
            flash(
                "Please verify your email before signing in. You can request a "
                "new verification email below.",
                "error",
            )
        else:
            session.clear()
            session["customer_id"] = customer["id"]
            return redirect(url_for("account"))
    return render_template("customer_login.html")


@app.route("/account", methods=["GET", "POST"])
@customer_required
@csrf_protected
def account():
    customer = get_customer(session.get("customer_id"))
    if customer is None:
        session.pop("customer_id", None)
        return redirect(url_for("customer_login"))

    if request.method == "POST":
        notifications_enabled = request.form.get("email_notifications") == "on"
        if notifications_enabled and not email_is_configured():
            flash(
                "Product emails cannot be enabled until email delivery is configured.",
                "error",
            )
            return redirect(url_for("account"))
        with get_db() as connection:
            connection.execute(
                "UPDATE customers SET email_notifications = ? WHERE id = ?",
                (int(notifications_enabled), customer["id"]),
            )
        flash("Your email preferences have been updated.", "success")
        return redirect(url_for("account"))

    with get_db() as connection:
        saved_products = connection.execute(
            """
            SELECT products.* FROM products
            JOIN customer_wishlist ON customer_wishlist.product_id = products.id
            WHERE customer_wishlist.customer_id = ?
            ORDER BY products.id DESC
            """,
            (customer["id"],),
        ).fetchall()
    return render_template(
        "account.html", customer=customer, saved_products=saved_products
    )


@app.post("/account/wishlist")
@customer_required
@csrf_protected
def save_customer_wishlist():
    payload = request.get_json()
    product_ids = payload.get("product_ids") if isinstance(payload, dict) else None
    if (
        not isinstance(product_ids, list)
        or len(product_ids) > 200
        or any(type(product_id) is not int or product_id < 1 for product_id in product_ids)
    ):
        return jsonify(error="Invalid saved products list."), 400

    requested_ids = list(dict.fromkeys(product_ids))
    with get_db() as connection:
        if requested_ids:
            placeholders = ",".join("?" for _ in requested_ids)
            valid_ids = [
                row["id"]
                for row in connection.execute(
                    f"SELECT id FROM products WHERE id IN ({placeholders})",
                    requested_ids,
                )
            ]
        else:
            valid_ids = []
        connection.execute(
            "DELETE FROM customer_wishlist WHERE customer_id = ?",
            (session["customer_id"],),
        )
        connection.executemany(
            """
            INSERT INTO customer_wishlist (customer_id, product_id)
            VALUES (?, ?)
            """,
            [(session["customer_id"], product_id) for product_id in valid_ids],
        )
    return jsonify(product_ids=valid_ids)


@app.post("/account/logout")
@customer_required
@csrf_protected
def customer_logout():
    session.pop("customer_id", None)
    flash("You have been signed out.", "success")
    return redirect(url_for("home"))


@app.route("/account/unsubscribe/<token>", methods=["GET", "POST"])
@csrf_protected
def unsubscribe_email(token):
    try:
        email = email_serializer("customer-email-unsubscribe").loads(token)
    except BadSignature:
        return render_template("unsubscribe.html", token_valid=False)
    if request.method == "POST":
        with get_db() as connection:
            connection.execute(
                "UPDATE customers SET email_notifications = 0 WHERE email = ?",
                (email,),
            )
        return render_template("unsubscribe.html", token_valid=True, unsubscribed=True)
    return render_template(
        "unsubscribe.html", token_valid=True, unsubscribed=False, token=token
    )


@app.route("/login", methods=["GET", "POST"])
@csrf_protected
def login():
    if not app.config["ADMIN_CONFIGURED"]:
        if request.method == "POST":
            flash(
                "Admin sign-in is disabled. Configure ADMIN_USERNAME and "
                "ADMIN_PASSWORD before signing in.",
                "error",
            )
        return render_template("login.html", admin_configured=False)
    if session.get("is_admin"):
        return redirect(url_for("admin"))
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if (
            secrets.compare_digest(
                username.encode("utf-8"),
                app.config["ADMIN_USERNAME"].encode("utf-8"),
            )
            and secrets.compare_digest(
                password.encode("utf-8"),
                app.config["ADMIN_PASSWORD"].encode("utf-8"),
            )
        ):
            session.clear()
            session["is_admin"] = True
            flash("Welcome to your dashboard.", "success")
            return redirect(url_for("admin"))
        flash("That username or password wasn’t recognised.", "error")
    return render_template("login.html", admin_configured=True)


@app.route("/admin", methods=["GET", "POST"])
@admin_required
@csrf_protected
def admin():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "delete":
            product_id = request.form.get("product_id", type=int)
            if product_id is not None:
                with get_db() as connection:
                    result = connection.execute(
                        "DELETE FROM products WHERE id = ?", (product_id,)
                    )
                if result.rowcount:
                    flash("Product deleted.", "success")
                else:
                    flash("That product could not be found.", "error")
            else:
                flash("Choose a valid product to delete.", "error")
            return redirect(url_for("admin"))

        product_id = request.form.get("product_id", type=int)
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        image = request.form.get("image", "").strip()
        upload = request.files.get("image_file")
        try:
            price = float(request.form.get("price", ""))
        except ValueError:
            price = -1

        if (
            not name
            or len(name) > 120
            or not description
            or len(description) > 2000
            or (not image and not (upload and upload.filename))
            or not math.isfinite(price)
            or price < 0
        ):
            flash("Enter a name, valid price, description, and an image.", "error")
            return redirect(url_for("admin"))
        if product_id and get_product(product_id) is None:
            flash("That product could not be found.", "error")
            return redirect(url_for("admin"))

        if upload and upload.filename:
            try:
                image = save_product_image(upload)
            except ValueError as error:
                flash(str(error), "error")
                return redirect(url_for("admin", edit=product_id) if product_id else url_for("admin"))
        elif not valid_product_image_path(image):
            flash("Choose an existing image from /static/images/ or upload a JPG, PNG, or WebP image.", "error")
            return redirect(url_for("admin", edit=product_id) if product_id else url_for("admin"))

        new_product_id = None
        with get_db() as connection:
            if product_id:
                result = connection.execute(
                    """
                    UPDATE products
                    SET name = ?, price = ?, image = ?, description = ?
                    WHERE id = ?
                    """,
                    (name, price, image, description, product_id),
                )
                flash("Product updated.", "success" if result.rowcount else "error")
            else:
                result = connection.execute(
                    """
                    INSERT INTO products (name, price, image, description)
                    VALUES (?, ?, ?, ?)
                    """,
                    (name, price, image, description),
                )
                new_product_id = result.lastrowid
                flash("Product added.", "success")
        if new_product_id is not None:
            new_product = get_product(new_product_id)
            try:
                notified = send_product_announcements(new_product)
            except (MailDeliveryError, smtplib.SMTPException, OSError):
                flash(
                    "The product was added, but product-update emails could not "
                    "be sent. Check the email configuration.",
                    "error",
                )
            else:
                if notified:
                    flash(
                        f"Product-update email sent to {notified} subscribed "
                        f"{'customer' if notified == 1 else 'customers'}.",
                        "success",
                    )
        return redirect(url_for("admin"))

    edit_id = request.args.get("edit", type=int)
    edit_product = get_product(edit_id) if edit_id else None
    return render_template(
        "admin.html", products=get_products(), edit_product=edit_product
    )


@app.post("/logout")
@admin_required
@csrf_protected
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("home"))


init_db()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", "5001")),
        debug=True,
        use_reloader=False,
    )
