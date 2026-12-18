"""Verify the Issue #59 theme maker and resource hub against a local build."""
import argparse
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--browser', choices=('chromium', 'firefox', 'webkit'), default='chromium')
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
assert urlsplit(base).hostname in {'127.0.0.1', 'localhost'}
settings = base + 'pages/settings.html'
resources = base + 'pages/preparedness-resources.html'
colors = {
    'primaryColor': '#384e91',
    'secondaryColor': '#eaf0fe',
    'bgColor': '#ffffff',
    'textColor': '#132141',
    'accentColor': '#24427d',
}

with sync_playwright() as play:
    browser = getattr(play, args.browser).launch()
    for width in (390, 1440):
        context = browser.new_context(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
        context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        page = context.new_page()
        page.goto(settings)
        name = page.locator('#appearance-theme-name')
        saved = page.locator('#appearance-saved-theme')
        preview = page.locator('.pnec-live-preview')
        launcher = page.locator('#pnec-bot-fab')
        expect(launcher).to_have_css('background-color', 'rgb(25, 120, 71)')
        for key, value in colors.items():
            page.locator(f'[name="{key}"]').fill(value)
        expect(preview).to_have_css('background-color', 'rgb(255, 255, 255)')
        expect(preview).to_have_css('color', 'rgb(19, 33, 65)')
        expect(preview.locator('.pnec-preview-primary')).to_have_css('background-color', 'rgb(56, 78, 145)')
        expect(preview.locator('.pnec-preview-surface')).to_have_css('background-color', 'rgb(234, 240, 254)')
        expect(preview.locator('#preview-button')).to_have_css('background-color', 'rgb(36, 66, 125)')
        expect(launcher).to_have_css('background-color', 'rgb(25, 120, 71)')
        name.fill('Coastal blue')
        name.press('Enter')
        expect(launcher).to_have_css('background-color', 'rgb(56, 78, 145)')
        assert page.evaluate('PNECPreferences.savedThemeCount()') == 1
        page.reload()
        expect(launcher).to_have_css('background-color', 'rgb(56, 78, 145)')
        page.locator('[data-theme="site-default"]').click()
        saved.select_option(label='Coastal blue')
        expect(launcher).to_have_css('background-color', 'rgb(25, 120, 71)')
        page.get_by_role('button', name='Save preferences').click()
        expect(launcher).to_have_css('background-color', 'rgb(56, 78, 145)')
        page.locator('[name="secondaryColor"]').fill('#132141')
        page.get_by_role('button', name='Save preferences').click()
        expect(page.locator('#appearance-status')).to_contain_text('4.5:1')
        expect(launcher).to_have_css('background-color', 'rgb(56, 78, 145)')
        saved.select_option('')
        saved.select_option(label='Coastal blue')
        name.fill('Coastal')
        page.locator('#appearance-save-theme').click()
        expect(saved.locator('option:checked')).to_have_text('Coastal')
        page.locator('#appearance-delete-theme').click()
        assert page.evaluate('PNECPreferences.savedThemeCount()') == 0
        page.locator('#pnec-appearance-form [type=reset]').click()
        expect(launcher).to_have_css('background-color', 'rgb(25, 120, 71)')

        page.goto(resources)
        guides = page.locator('#preparedness-guides')
        summary = guides.locator('summary')
        expect(guides).not_to_have_attribute('open', '')
        summary.focus()
        summary.press('Enter')
        expect(guides).to_have_attribute('open', '')
        summary.press('Enter')
        page.get_by_role('button', name='Fire safety', exact=True).click()
        expect(guides).to_have_attribute('open', '')
        assert guides.locator('.elementor-widget-image-box:visible').count() > 0
        page.goto(resources + '?from-test=1#poway-risk-context')
        expect(page.locator('#poway-risk-context')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        context.close()
        print(f'PASS {args.browser} {width}px: five tokens, validation, theme CRUD/reload, keyboard/search, deep link', flush=True)
