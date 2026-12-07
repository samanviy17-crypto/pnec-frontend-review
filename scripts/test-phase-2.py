"""Smoke-test print, additional locales, and optional disposable account themes."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--output-dir', type=Path, required=True)
parser.add_argument('--browser', choices=('chromium', 'firefox', 'webkit'), default='chromium')
parser.add_argument('--resident-credentials', type=Path)
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
assert urlsplit(base).hostname in {'127.0.0.1', 'localhost'}
args.output_dir.mkdir(parents=True, exist_ok=True)
settings = base + 'pages/settings.html'

with sync_playwright() as p:
    browser = getattr(p, args.browser).launch()
    for width in (390, 768, 1440):
        context = browser.new_context(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
        context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        context.add_init_script('''
            window.samples = [];
            window.voices = ['en-US', 'hi-IN', 'ko-KR', 'ar-SA', 'cmn-CN'].map(lang => ({
              lang, name: lang, voiceURI: lang
            }));
            window.SpeechSynthesisUtterance = class { constructor(text) { this.text = text; } };
            Object.defineProperty(window, 'speechSynthesis', {value: Object.assign(new EventTarget(), {
              getVoices: () => window.voices, cancel() {},
              speak(u) { samples.push({text:u.text, lang:u.lang}); setTimeout(() => u.onend?.(), 0); }
            })});
            window.print = () => window.dispatchEvent(new Event('beforeprint'));
        ''')
        page = context.new_page()
        page.goto(settings)
        for code, tag, voice, heading in [
            ('hi', 'hi-IN', 'hi-IN', 'प्राथमिकताएँ'),
            ('ko', 'ko-KR', 'ko-KR', '환경설정'),
            ('ar', 'ar', 'ar-SA', 'التفضيلات'),
            ('zh', 'zh-CN', 'cmn-CN', '偏好设置'),
        ]:
            page.locator('#site-language').select_option(code)
            page.locator('#pnec-language-form [type=submit]').click()
            expect(page.locator('html')).to_have_attribute('lang', tag)
            expect(page.locator('html')).to_have_attribute('dir', 'rtl' if code == 'ar' else 'ltr')
            expect(page.locator('main h1')).to_have_text(heading)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.locator('#pnec-audio-form [name=enabled]').check()
            page.locator('#pnec-audio-form [type=submit]').click()
            page.locator('[data-speech=test]').click()
            assert page.evaluate('samples.at(-1).lang') == voice
            if code == 'ar':
                page.screenshot(path=args.output_dir/f'arabic-settings-{width}.png', full_page=True)
        page.locator('#pnec-language-form [type=reset]').click()
        for route in ('checklist', 'kit'):
            page.goto(base + f'pages/{route}.html')
            print_button = page.locator('[data-print-checklist]')
            items = page.locator('[data-print-item]')
            items.first.wait_for()
            first = items.first.locator('input, [role=checkbox]').first
            first.click()
            if route == 'checklist':
                page.locator('.checklist-cat-header').first.press('Enter')
                expect(page.locator('.checklist-cat-header').first).to_have_attribute('aria-expanded','false')
            else:
                page.locator('#pnec-kit-filter').fill('No matching print fixture')
                assert not items.first.is_visible()
            print_button.click()
            page.emulate_media(media='print')
            output = page.locator('.pnec-print-checklist')
            expect(output).to_be_visible()
            expect(output.locator('li')).to_have_count(items.count())
            expect(output.get_by_role('img', name='Checked', exact=True)).to_have_count(1)
            expect(page.locator('#pnec-site-header')).to_be_hidden()
            expect(page.locator('#pnec-bot-fab')).to_be_hidden()
            page.screenshot(path=args.output_dir/f'print-{route}-{width}.png', full_page=True)
            if width == 1440 and args.browser == 'chromium':
                page.pdf(path=args.output_dir/f'print-{route}.pdf')
            page.emulate_media(media='screen')
        page.goto(base + 'pages/checklist.html')
        guest_item = page.locator('#cb-water')
        guest_item.set_checked(True)
        page.reload()
        expect(guest_item).to_be_checked()
        print(f'PASS {width}px: four locales and sample voices, Arabic flow, print and guest persistence.', flush=True)
        context.unroute_all(behavior='wait')
        context.close()

    if args.resident_credentials:
        resident = json.loads(args.resident_credentials.read_text())
        api = resident['backend'].replace('localhost','127.0.0.1')
        assert urlsplit(api).hostname == '127.0.0.1' and resident['email'].endswith('@example.test')

        def login():
            context = browser.new_context(viewport={'width':1440,'height':900})
            context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
            context.route('http://127.0.0.1:8425/**',
                          lambda route: route.continue_(url=api + urlsplit(route.request.url).path))
            page = context.new_page()
            page.goto(base + 'pages/register.html#login')
            page.locator('#login-email').fill(resident['email'])
            page.locator('#login-password').fill(resident['password'])
            with page.expect_response(lambda response: response.url.endswith('/api/auth/login')) as response:
                page.locator('#login-submit-btn').click()
            assert response.value.ok
            page.goto(settings)
            expect(page.locator('#appearance-save-account-theme')).to_be_visible()
            return context, page

        first, page = login()
        checklist = base + 'pages/checklist.html'
        page.goto(checklist)
        expect(page.locator('#kit-sync-status')).to_have_text('Saved to your account.')
        water = page.locator('#cb-water')
        saved_water = not water.is_checked()
        with page.expect_response(lambda response: response.url.endswith('/api/preparedness')
                                  and response.request.method == 'PATCH') as save:
            water.set_checked(saved_water)
        assert save.value.ok
        expect(page.locator('#kit-sync-status')).to_have_text('Saved to your account.')
        page.goto(settings)
        expect(page.locator('#appearance-save-account-theme')).to_be_visible()
        page.locator('#appearance-theme-name').fill('Cross-device fixture')
        page.locator('#appearance-save-account-theme').click()
        expect(page.locator('#appearance-status')).to_have_text('Named theme saved and applied.')
        first.unroute_all(behavior='wait')
        first.close()
        second, page = login()
        page.goto(checklist)
        expect(page.locator('#kit-sync-status')).to_have_text('Saved to your account.')
        assert page.locator('#cb-water').is_checked() == saved_water
        page.goto(settings)
        themes = page.locator('#appearance-saved-theme')
        themes.select_option(label='Cross-device fixture')
        page.locator('#appearance-theme-name').fill('Renamed fixture')
        page.locator('#appearance-save-account-theme').click()
        expect(themes.locator('option:checked')).to_have_text('Renamed fixture')
        page.locator('section[aria-labelledby=customize-heading]').screenshot(path=args.output_dir/'account-theme.png')
        page.locator('#appearance-delete-theme').click()
        expect(themes.locator('option')).to_have_count(1)
        second.unroute_all(behavior='wait')
        second.close()
        print('PASS: account checklist persists and account theme CRUD works across two browser contexts.', flush=True)
