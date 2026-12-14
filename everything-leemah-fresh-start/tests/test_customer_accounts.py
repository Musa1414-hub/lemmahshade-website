import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app as store
from werkzeug.security import check_password_hash


def csrf_token(response):
    match = re.search(rb'name="_csrf_token" value="([^"]+)"', response.data)
    if not match:
        raise AssertionError("CSRF token was not rendered")
    return match.group(1).decode()


class CustomerAccountTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        store.app.config.update(
            TESTING=True,
            SECRET_KEY="isolated-test-session-key",
            DATABASE=str(Path(self.temp_dir.name) / "test.sqlite3"),
            ADMIN_USERNAME="test-owner",
            ADMIN_PASSWORD="temporary-only-test-password",
            ADMIN_CONFIGURED=True,
            SMTP_HOST="smtp.example.invalid",
            SMTP_PORT=587,
            SMTP_USERNAME="test-user",
            SMTP_PASSWORD="test-password",
            SMTP_USE_TLS=True,
            SMTP_USE_SSL=False,
            EMAIL_FROM="store@example.invalid",
            PUBLIC_BASE_URL="",
        )
        store.init_db()
        self.sent_messages = []
        self.mail_patch = patch.object(
            store, "send_email", side_effect=self.record_email
        )
        self.mail_patch.start()
        self.client = store.app.test_client()

    def tearDown(self):
        self.mail_patch.stop()
        self.temp_dir.cleanup()

    def record_email(self, recipient, subject, body):
        self.sent_messages.append((recipient, subject, body))

    def test_fresh_database_starts_with_all_24_live_catalog_products(self):
        products = store.get_products()
        self.assertEqual(len(products), 24)
        self.assertEqual(
            [product["id"] for product in products],
            list(range(24, 0, -1)),
        )
        self.assertEqual(products[0]["name"], "TM 2")
        self.assertTrue(
            all(
                (store.BASE_DIR / product["image"].lstrip("/")).is_file()
                for product in products
            )
        )

    def sign_up_and_verify(self, email="customer@example.com"):
        page = self.client.get("/account/signup")
        response = self.client.post(
            "/account/signup",
            data={
                "_csrf_token": re.search(
                    rb'data-csrf-token="([^"]+)"', page.data
                ).group(1).decode(),
                "email": email,
                "password": "correct-horse-battery-staple",
                "email_notifications": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        verify_token = re.search(
            r"http://localhost/account/verify/([^\s]+)",
            self.sent_messages[-1][2],
        ).group(1)
        page = self.client.get(f"/account/verify/{verify_token}")
        response = self.client.post(
            f"/account/verify/{verify_token}",
            data={"_csrf_token": csrf_token(page)},
        )
        self.assertEqual(response.status_code, 302)

    def test_customer_registration_verification_and_sign_in(self):
        self.sign_up_and_verify()
        with store.get_db() as connection:
            customer = connection.execute(
                "SELECT * FROM customers WHERE email = ?",
                ("customer@example.com",),
            ).fetchone()
        self.assertTrue(check_password_hash(
            customer["password_hash"], "correct-horse-battery-staple"
        ))
        self.assertEqual(customer["email_verified"], 1)
        self.assertEqual(customer["email_notifications"], 1)
        self.assertEqual(self.client.get("/account").status_code, 200)
        self.assertEqual(self.client.get("/admin").status_code, 302)

        page = self.client.get("/account")
        self.client.post(
            "/account/logout",
            data={"_csrf_token": csrf_token(page)},
        )
        page = self.client.get("/account/login")
        response = self.client.post(
            "/account/login",
            data={
                "_csrf_token": csrf_token(page),
                "email": "customer@example.com",
                "password": "correct-horse-battery-staple",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/account").status_code, 200)

    def test_wishlist_requires_customer_session_and_persists_valid_products(self):
        response = self.client.post(
            "/account/wishlist",
            json={"product_ids": [1]},
            headers={"X-CSRF-Token": "invalid"},
        )
        self.assertEqual(response.status_code, 302)

        self.sign_up_and_verify()
        page = self.client.get("/account")
        token = re.search(
            rb'data-csrf-token="([^"]+)"', page.data
        ).group(1).decode()
        response = self.client.post(
            "/account/wishlist",
            json={"product_ids": [1, 2, 2, 999]},
            headers={"X-CSRF-Token": token},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["product_ids"], [1, 2])
        self.assertEqual(store.customer_wishlist(1), [1, 2])

    def test_customer_signup_is_blocked_until_email_is_configured(self):
        store.app.config.update(SMTP_HOST="", EMAIL_FROM="")
        page = self.client.get("/account/signup")
        self.assertIn(b"temporarily unavailable", page.data)
        response = self.client.post(
            "/account/signup",
            data={
                "_csrf_token": re.search(
                    rb'data-csrf-token="([^"]+)"', page.data
                ).group(1).decode(),
                "email": "customer@example.com",
                "password": "correct-horse-battery-staple",
                "email_notifications": "on",
            },
        )
        self.assertEqual(response.status_code, 200)
        with store.get_db() as connection:
            self.assertIsNone(
                connection.execute(
                    "SELECT id FROM customers WHERE email = ?",
                    ("customer@example.com",),
                ).fetchone()
            )

    def test_admin_announces_only_new_products_to_verified_opted_in_customers(self):
        self.sign_up_and_verify()
        self.sent_messages.clear()
        page = self.client.get("/account")
        self.client.post(
            "/account/logout",
            data={"_csrf_token": csrf_token(page)},
        )
        with store.get_db() as connection:
            connection.execute(
                """
                INSERT INTO customers
                    (email, password_hash, email_verified, email_notifications)
                VALUES (?, ?, 1, 0)
                """,
                (
                    "not-subscribed@example.com",
                    store.generate_password_hash("another-long-test-password"),
                ),
            )

        page = self.client.get("/login")
        self.client.post(
            "/login",
            data={
                "_csrf_token": csrf_token(page),
                "username": "test-owner",
                "password": "temporary-only-test-password",
            },
        )
        page = self.client.get("/admin")
        response = self.client.post(
            "/admin",
            data={
                "_csrf_token": csrf_token(page),
                "name": "New Arrival",
                "price": "499",
                "image": "/static/images/everyday-classic.webp",
                "description": "A test frame.",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(self.sent_messages), 1)
        self.assertEqual(self.sent_messages[0][0], "customer@example.com")
        self.assertIn("/account/unsubscribe/", self.sent_messages[0][2])

        unsubscribe_token = re.search(
            r"/account/unsubscribe/([^\s]+)", self.sent_messages[0][2]
        ).group(1)
        page = self.client.get(f"/account/unsubscribe/{unsubscribe_token}")
        response = self.client.post(
            f"/account/unsubscribe/{unsubscribe_token}",
            data={"_csrf_token": csrf_token(page)},
        )
        self.assertEqual(response.status_code, 200)
        with store.get_db() as connection:
            self.assertEqual(
                connection.execute(
                    "SELECT email_notifications FROM customers WHERE email = ?",
                    ("customer@example.com",),
                ).fetchone()[0],
                0,
            )

        page = self.client.get("/admin")
        with store.get_db() as connection:
            product_id = connection.execute(
                "SELECT id FROM products WHERE name = ?", ("New Arrival",)
            ).fetchone()["id"]
        response = self.client.post(
            "/admin",
            data={
                "_csrf_token": csrf_token(page),
                "product_id": product_id,
                "name": "Updated Arrival",
                "price": "599",
                "image": "/static/images/everyday-classic.webp",
                "description": "An edited test frame.",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(self.sent_messages), 1)


if __name__ == "__main__":
    unittest.main()
