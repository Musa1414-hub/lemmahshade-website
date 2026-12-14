import tempfile
import unittest
from pathlib import Path
from xml.etree.ElementTree import fromstring

import app as store


class SeoEndpointTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        store.app.config.update(
            TESTING=True,
            DATABASE=str(Path(self.temp_dir.name) / "test.sqlite3"),
            PUBLIC_BASE_URL="https://leemahshades.online",
        )
        store.init_db()
        self.client = store.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_sitemap_lists_public_pages_and_catalog_products_on_canonical_domain(self):
        response = self.client.get("/sitemap.xml")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/xml")
        root = fromstring(response.data)
        namespace = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locations = [
            node.text
            for node in root.findall("s:url/s:loc", namespace)
        ]

        self.assertEqual(
            locations[:4],
            [
                "https://leemahshades.online/",
                "https://leemahshades.online/shop",
                "https://leemahshades.online/about",
                "https://leemahshades.online/contact",
            ],
        )
        self.assertIn("https://leemahshades.online/product/1", locations)
        self.assertEqual(len(locations), 28)
        self.assertNotIn("https://leemahshades.online/cart", locations)

    def test_robots_txt_points_to_canonical_sitemap_and_excludes_private_routes(self):
        response = self.client.get("/robots.txt")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "text/plain")
        content = response.get_data(as_text=True)
        self.assertIn("Sitemap: https://leemahshades.online/sitemap.xml", content)
        self.assertIn("Disallow: /admin", content)
        self.assertIn("Disallow: /account", content)
        self.assertIn("Disallow: /cart", content)


if __name__ == "__main__":
    unittest.main()
