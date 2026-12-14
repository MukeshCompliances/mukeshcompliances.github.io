# Checks law_updates.json: every entry is complete, sorted newest first, ids unique.
import json, os, re, unittest
from datetime import date

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FEED = os.path.join(ROOT, 'law_updates.json')
CATS = {'gst', 'it', 'iex', 'tds', 'pf', 'roc'}
IMPACT = {'low', 'med', 'high'}
REQ = ['id', 'cat', 'impact', 'source', 'number', 'title', 'sum', 'who', 'act', 'url', 'addedAt']


# Entries saved before the date rule. Their dates must be filled from the official source;
# no new entry may be added without a date.
KNOWN_UNDATED = {'dgft-iec-bank', 'esic-amnesty-2026', 'it-forms-121-134', 'it-map-guidance-nov-2026'}


class LawFeedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(FEED, encoding='utf-8') as f:
            cls.items = json.load(f)

    def test_feed_not_empty(self):
        self.assertGreater(len(self.items), 0)

    def test_every_entry_has_fields(self):
        for x in self.items:
            for k in REQ:
                self.assertIn(k, x, f"{x.get('id')} missing {k}")
            if x['id'] not in KNOWN_UNDATED:
                self.assertTrue(x.get('date') or x.get('eff'), f"{x['id']} has no date or eff")

    def test_bilingual_text(self):
        for x in self.items:
            for k in ('title', 'sum', 'who', 'act'):
                for lang in ('en', 'hi'):
                    self.assertTrue(x[k].get(lang), f"{x['id']} empty {k}.{lang}")

    def test_enums_and_dates(self):
        for x in self.items:
            self.assertIn(x['cat'], CATS, x['id'])
            self.assertIn(x['impact'], IMPACT, x['id'])
            d = x.get('date') or x.get('eff')
            if d is None:
                self.assertIn(x['id'], KNOWN_UNDATED, x['id'])
                continue
            self.assertRegex(d, r'^\d{4}-\d{2}-\d{2}$', x['id'])
            date.fromisoformat(d)
            self.assertTrue(x['url'].startswith('https://'), x['id'])

    def test_ids_unique(self):
        ids = [x['id'] for x in self.items]
        self.assertEqual(len(ids), len(set(ids)))

    def test_newest_first(self):
        dates = [x.get('date') or x.get('eff') or '' for x in self.items]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_no_client_identifiers(self):
        # Repository is public: no GSTIN / PAN-shaped strings in the feed.
        text = open(FEED, encoding='utf-8').read()
        self.assertIsNone(re.search(r'\b\d{2}[A-Z]{5}\d{4}[A-Z][A-Z0-9]Z[A-Z0-9]\b', text))


if __name__ == '__main__':
    unittest.main(verbosity=1)
