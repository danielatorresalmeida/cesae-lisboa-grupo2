"""Offline markup checks for the five academic pages (Python stdlib only)."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["index.html", "pages/cursos.html", "pages/parceiros.html",
         "pages/contactos.html", "pages/login.html"]

class Markup(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8-sig"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

class AccessibilityContracts(unittest.TestCase):
    def test_skip_target_and_language(self):
        for page in PAGES:
            with self.subTest(page=page):
                tags = Markup(ROOT / page).tags
                self.assertEqual(next(a["lang"] for t, a in tags if t == "html"), "pt-PT")
                first_link = next(a for t, a in tags if t == "a")
                self.assertEqual(first_link["href"], "#page-content")
                target = [a for t, a in tags if a.get("id") == "page-content"]
                self.assertEqual(len(target), 1)
                self.assertEqual(target[0]["tabindex"], "-1")
                self.assertEqual(sum(t == "h1" for t, a in tags), 1)

    def test_navigation_current_page_and_accessible_images(self):
        for page in PAGES:
            with self.subTest(page=page):
                tags = Markup(ROOT / page).tags
                self.assertTrue(any(t == "nav" and a.get("aria-label") == "Navegação principal" for t, a in tags))
                current = [a for t, a in tags if t == "a" and a.get("aria-current") == "page"]
                self.assertEqual(len(current), 1)
                self.assertEqual(current[0]["href"].split("/")[-1], Path(page).name)
                self.assertTrue(all("alt" in a for t, a in tags if t == "img"))
                self.assertTrue(all("noopener" in a.get("rel", "").split()
                                    for t, a in tags if t == "a" and a.get("target") == "_blank"))

if __name__ == "__main__":
    unittest.main()
