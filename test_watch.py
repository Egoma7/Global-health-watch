import unittest, json
from datetime import date
from watch import changes, collect


class WatchTests(unittest.TestCase):
    def test_edits(self):
        seen = {}

        def check(t):
            return next(changes([dict(url="url", title=t)], seen))["flag"]

        self.assertEqual(
            [check("A"), check("A"), check("B")], ["New listing", "", "Updated listing"]
        )

    def test_site(self):
        for site, path in [("UNICEF", "press-releases"), ("Africa CDC", "news-item")]:
            item = f'<div>10 May 2025<h3><a href="/{path}/example">An example headline</a></h3></div>'
            self.assertEqual(len(collect(site, item * 2, date.today())), 1)

    def test_invalid(self):
        for url in [
            "https://example.org/news-item/example",
            "javascript:void(0)/news-item/",
        ]:
            with self.assertRaises(ValueError):
                collect(
                    "Africa CDC",
                    f'<a href="{url}">An example headline 10 May 2025</a>',
                    date.today(),
                )

    def test_cdc(self):
        data = {
            "response": {
                "docs": [
                    dict(
                        title_txt="Example",
                        permalink="https://www.cdc.gov/example",
                        cdc_article_date_dt="2025-01-01T00:00:00Z",
                    )
                ]
            }
        }
        self.assertEqual(
            collect("US CDC", json.dumps(data), date.today())[0]["date"], "2025-01-01"
        )

    def test_who(self):
        data = {
            "value": [
                dict(Title="Example", PublicationDate="2025-01-01", UrlName="example")
            ]
        }
        self.assertTrue(
            collect("WHO", json.dumps(data), date.today())[0]["url"].endswith(
                "/item/example"
            )
        )
        with self.assertRaises(ValueError):
            collect("WHO", json.dumps(data), date(2024, 1, 1))
