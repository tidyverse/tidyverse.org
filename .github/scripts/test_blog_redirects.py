import tempfile
import unittest
from pathlib import Path

from blog_redirects import write_redirects


class BlogRedirectsTest(unittest.TestCase):
    def test_replaces_post_and_creates_redirect_for_deployed_only_post(self):
        redirects = {
            "/blog/2017/08/purrr-0.2.3/":
                "https://opensource.posit.co/blog/2017-08-29_purrr-0.2.3/",
            "/blog/2026/04/processx-3-9-0/":
                "https://opensource.posit.co/blog/2026-04-27_processx-3-9-0/",
        }
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp)
            existing = destination / "blog/2017/08/purrr-0.2.3/index.html"
            existing.parent.mkdir(parents=True)
            existing.write_text("Original post", encoding="utf-8")
            asset = existing.with_name("plot.png")
            asset.write_bytes(b"asset")

            write_redirects(redirects, destination)

            for source, target in redirects.items():
                page = (destination / source.strip("/") / "index.html").read_text(
                    encoding="utf-8"
                )
                self.assertNotIn("Original post", page)
                self.assertIn(f'http-equiv="refresh" content="0; url={target}"', page)
                self.assertIn(f'rel="canonical" href="{target}"', page)
                self.assertIn(f'<a href="{target}">', page)
            self.assertEqual(asset.read_bytes(), b"asset")

    def test_rejects_unexpected_routes(self):
        target = "https://opensource.posit.co/blog/2026-04-27_processx-3-9-0/"
        for source, url in [
            ("/blog/2026/04/../", target),
            ("/blog/2026/04/processx-3-9-0/", "https://example.org/"),
        ]:
            with self.subTest(source=source, url=url):
                with self.assertRaises(ValueError):
                    write_redirects({source: url}, Path("unused"))
