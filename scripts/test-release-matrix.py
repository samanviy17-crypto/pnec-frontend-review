"""Loopback-only smoke coverage for major public and signed-out PNEC routes."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROUTES = (
    '', 'pages/about.html', 'pages/checklist.html', 'pages/kit.html',
    'pages/preparedness-resources.html', 'pages/fire-safety.html',
    'pages/community-events-and-activities.html', 'pages/events-archive.html',
    'pages/manage-events.html', 'pages/volunteer.html', 'pages/find-your-neighborhood.html',
    'pages/programs-and-services.html', 'pages/contact.html', 'pages/register.html',
    'pages/profile.html', 'pages/settings.html', 'pages/dashboard.html', 'pages/admin.html',
    'pages/gallery.html', 'pages/blog.html', 'donation-form/', 'role-quiz/', 'pages/security.html',
)
LOCALES = {'en': 'en-US', 'es': 'es-US', 'hi': 'hi-IN', 'ko': 'ko-KR', 'ar': 'ar', 'zh': 'zh-CN'}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--browser', choices=('chromium', 'firefox', 'webkit'), required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
assert urlsplit(base).hostname in ('127.0.0.1', 'localhost')


def local(route):
    url = route.request.url
    if url.startswith(base):
        return route.continue_()
    path = urlsplit(url).path
    headers = {'Access-Control-Allow-Origin': urlsplit(base).scheme + '://' + urlsplit(base).netloc,
               'Access-Control-Allow-Credentials': 'true'}
    if path.endswith('/auth/me'):
        return route.fulfill(status=401, headers=headers, json={'error': 'Fixture signed out'})
    if path.endswith('/preparedness/weekly'):
        return route.fulfill(headers=headers, json={'week_start':'2026-12-07', 'tips':[], 'events':[]})
    if path.endswith(('/events', '/events/calendar')):
        return route.fulfill(headers=headers, json={'events':[]})
    return route.abort()


rows = []
with sync_playwright() as playwright:
    browser = getattr(playwright, args.browser).launch()
    for width in (390, 768, 1440):
        for locale, tag in LOCALES.items():
            context = browser.new_context(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
            context.route('**/*', local)
            context.add_init_script(f"localStorage.setItem('pnec_appearance_v1', JSON.stringify({{language: '{locale}'}}))")
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            for route in ROUTES:
                errors.clear()
                response = page.goto(base + route)
                row = {'route':route or '/', 'locale':locale, 'width':width, 'http':response.status,
                       'lang':page.locator('html').get_attribute('lang'),
                       'dir':page.locator('html').get_attribute('dir'), 'errors':errors[:],
                       'overflow':page.evaluate('document.documentElement.scrollWidth > innerWidth'),
                       'visible_english_fallbacks': page.locator('main [data-source-language=en]:visible').count()}
                row['pass'] = response.ok and row['lang'] == tag and row['dir'] == ('rtl' if locale == 'ar' else 'ltr') and not row['errors'] and not row['overflow']
                rows.append(row)
                if not row['pass']:
                    print(row, flush=True)
            context.unroute_all(behavior='wait')
            context.close()
    browser.close()

args.output.write_text(json.dumps(rows, indent=2) + '\n')
passed = sum(row['pass'] for row in rows)
print(f'{args.browser}: {passed}/{len(rows)} route, viewport and language checks passed.')
assert passed == len(rows)
