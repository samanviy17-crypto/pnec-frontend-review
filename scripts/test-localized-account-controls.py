"""Verify localized account and protected calendar states on a loopback build."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
assert urlsplit(base).scheme == 'http' and urlsplit(base).hostname in {'localhost', '127.0.0.1'}

root = Path(__file__).resolve().parents[1]
message = 'All fields except neighborhood are required.'
labels = ('Show password', 'Hide password')
locales = {
    language: json.loads((root / '_data' / f'pnec_{language}.json').read_text())
    for language in ('es', 'hi', 'ko', 'ar', 'zh')
}
locales['en'] = {}

with sync_playwright() as play:
    browser = play.chromium.launch()
    for width in (390, 768, 1440):
        for language, catalog in locales.items():
            context = browser.new_context(viewport={'width': width, 'height': 900})
            context.add_init_script(
                f"localStorage.setItem('pnec_appearance_v1', JSON.stringify({{language:'{language}'}}))"
            )
            context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
            page = context.new_page()
            page.goto(base + 'pages/register.html#register', wait_until='networkidle')
            expect(page.locator('html')).to_have_attribute('data-site-language', language)
            form = page.locator('#register-form')
            toggle = form.locator('.auth-eye-toggle').first
            expect(toggle).to_have_attribute('aria-label', catalog.get(labels[0], labels[0]))
            toggle.click()
            expect(toggle).to_have_attribute('aria-label', catalog.get(labels[1], labels[1]))
            form.locator('#register-name').press('Enter')
            error = page.locator('#register-error')
            expect(error).to_be_visible()
            expect(error).to_have_text(catalog.get(message, message))
            roles = ('guest', 'resident', 'volunteer', 'coordinator', 'staff', 'admin')
            role = roles[(tuple(locales).index(language) + (390, 768, 1440).index(width)) % len(roles)]
            event_endpoints = ('/api/events', '/api/events/calendar')
            error_mode = False
            week_writes = []
            weekly_tip = {'id': 11, 'title': 'Synthetic weekly tip', 'body': 'Fixture text.',
                          'week_start': '2030-04-22', 'threat': 'general', 'published': False}

            def calendar_fixture(route):
                path = urlsplit(route.request.url).path
                if path == '/api/auth/me':
                    if role == 'guest':
                        return route.fulfill(status=401, json={'error': 'Not signed in.'})
                    # Volunteering is a resident activity; there is no volunteer auth role.
                    return route.fulfill(json={'user': {'id': 1, 'display_name': 'Fixture',
                                                       'role': 'resident' if role == 'volunteer' else role}})
                if path == '/api/announcements':
                    return route.fulfill(json={'announcements': [
                        {'id': 7, 'message': 'Synthetic community notice', 'level': 'info'},
                        {'id': 8, 'message': 'Synthetic urgent notice', 'level': 'danger'},
                    ]})
                if path == '/api/preparedness/weekly/manage':
                    return route.fulfill(json={'tips': [weekly_tip]})
                if path == '/api/preparedness/weekly/manage/11':
                    week_writes.append(route.request.post_data_json)
                    return route.fulfill(json={**weekly_tip, **week_writes[-1]})
                if path in event_endpoints:
                    if error_mode:
                        return route.fulfill(status=503, json={})
                    return route.fulfill(json={'events': []})
                return route.fallback()

            context.route('**/api/**', calendar_fixture)
            page.goto(base + 'pages/manage-events.html', wait_until='domcontentloaded')
            banner = page.locator('#pnec-alert-banner')
            normal = banner.locator('article').filter(has_text='Synthetic community notice')
            urgent = banner.locator('article').filter(has_text='Synthetic urgent notice')
            expect(normal.locator('strong')).to_have_text(catalog.get('Community announcement', 'Community announcement'))
            expect(normal.locator('p')).to_have_attribute('translate', 'no')
            dismiss_label = catalog.get('Dismiss community announcement', 'Dismiss community announcement')
            normal.get_by_role('button', name=dismiss_label, exact=True).click()
            expect(normal).to_have_count(0)
            expect(urgent.get_by_role('button')).to_have_count(0)
            visibility = expect(page.locator('#events-editor'))
            if role == 'admin':
                visibility.to_be_visible()
                editor = page.locator('#events-form')
                editor.locator('#events-title').fill('Synthetic fixture')
                editor.locator('#events-start').fill('2030-04-20T10:00')
                editor.locator('#events-end').fill('2030-04-20T09:00')
                editor.locator('button[type=submit]').click()
                key = 'End date and time must be after the start.'
                expect(editor.locator('#events-form-error')).to_have_text(catalog.get(key, key))
            else:
                visibility.to_be_hidden()
                key = 'Administrator access is required to manage events.'
                expect(page.locator('#events-access')).to_have_text(catalog.get(key, key))
            empty = 'No upcoming events.'
            expect(page.locator('#events-upcoming-status')).to_have_text(catalog.get(empty, empty))
            error_mode = True
            page.reload(wait_until='domcontentloaded')
            expect(normal).to_have_count(0)
            expect(urgent).to_be_visible()
            failure = 'Unable to load upcoming events.'
            expect(page.locator('#events-upcoming-status')).to_have_text(catalog.get(failure, failure))
            if role in ('staff', 'admin'):
                page.goto(base + 'pages/dashboard.html', wait_until='domcontentloaded')
                edit_label = catalog.get('Edit weekly tip', 'Edit weekly tip')
                page.get_by_role('button', name=edit_label, exact=True).click()
                editor = page.locator('.pnec-preparedness-form').filter(has=page.locator('[name="ar-title"]'))
                arabic_title = editor.locator('[name="ar-title"]')
                expect(arabic_title).to_have_attribute('lang', 'ar')
                label = f'العربية · {catalog.get("Title", "Title")}'
                expect(arabic_title).to_have_accessible_name(label)
                arabic_title.fill('عنوان تجريبي')
                editor.locator('[name="ar-body"]').fill('نص تجريبي')
                save_label = catalog.get('Save weekly tip', 'Save weekly tip')
                editor.get_by_role('button', name=save_label, exact=True).click()
                expect(page.get_by_role('status').filter(has_text=catalog.get('Saved.', 'Saved.'))).to_be_visible()
                assert week_writes[-1]['translations']['ar']['title'] == 'عنوان تجريبي'
            context.unroute_all(behavior='wait')
            context.close()
            print(f'PASS {language} {width}px ({role}): account, calendar and announcement states; weekly editor for staff roles.', flush=True)
