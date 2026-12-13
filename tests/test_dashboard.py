"""Browser smoke tests; geocoding is mocked to keep CI deterministic."""
import functools
import http.server
import os
from pathlib import Path
import threading
import unittest
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1] / 'public'

class DashboardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
        cls.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.context = self.browser.new_context(accept_downloads=True)
        self.page = self.context.new_page()
        self.errors = []
        self.page.on('pageerror', lambda e: self.errors.append(str(e)))
        self.page.route('https://geocoding-api.open-meteo.com/**', lambda route: route.fulfill(json={'results': [{'name': 'Osaka', 'admin1': 'Osaka', 'country': 'Japan'}]}))
        self.page.goto(self.url)

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.errors, [])

    def test_city_dropdown(self):
        p = self.page
        p.locator('#country').fill('Jap')
        p.locator('#countryList').get_by_role('button', name='Japan', exact=True).click()
        p.locator('#city').fill('Osa')
        with p.expect_request(lambda r: 'countryCode=JP' in r.url):
            p.locator('#city').fill('Osak')
        expect(p.locator('#cityStatus')).to_contain_text('live matches')
        p.locator('#cityList').get_by_role('button', name='Osaka, Japan').click()
        expect(p.locator('#heading')).to_contain_text('Osaka Japan')

    def test_itinerary_budget_and_persistence(self):
        p = self.page
        p.locator('#start').fill('2027-01-01')
        p.locator('#end').fill('2027-01-05')
        expect(p.locator('#duration')).to_have_text('5 days')
        p.locator('#budget').fill('10000')
        p.locator('#activity').fill('Beach visit')
        p.locator('#cost').fill('2000')
        p.locator('#saveActivity').click()
        expect(p.locator('#count')).to_have_text('1')
        expect(p.locator('#remaining')).to_contain_text('8,000')
        p.locator('#entries').get_by_role('button', name='Edit').click()
        p.locator('#cost').fill('3000')
        p.locator('#saveActivity').click()
        expect(p.locator('#perPerson')).to_contain_text('1,500')
        p.reload()
        expect(p.locator('#entries')).to_contain_text('Beach visit')
        expect(p.locator('#total')).to_contain_text('3,000')
        with p.expect_download() as download:
            p.locator('#export').click()
        self.assertEqual(download.value.suggested_filename, 'itinerary.csv')
        self.assertIn('Beach visit', Path(download.value.path()).read_text(encoding='utf-8-sig'))
        p.locator('#entries').get_by_role('button', name='Delete').click()
        expect(p.locator('#count')).to_have_text('0')
