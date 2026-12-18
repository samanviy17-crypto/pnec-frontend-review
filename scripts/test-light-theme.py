"""Verify the shared palette, theme choices and resident surfaces in Chromium."""
import argparse
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--output-dir', type=Path, required=True)
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
args.output_dir.mkdir(parents=True, exist_ok=True)
presets = ('site-default', 'midnight', 'light', 'green', 'sepia', 'cyberpunk', 'ocean', 'sunset')
white, pale, tint, orange, ink = ('rgb(255, 255, 255)', 'rgb(238, 248, 239)', 'rgb(216, 243, 223)',
                                 'rgb(255, 173, 99)', 'rgb(18, 54, 36)')
routes = {
    'pages/checklist.html': [('.checklist-hero', tint), ('.checklist-category', white)],
    'pages/preparedness-resources.html': [('.pnec-task-panel', tint), ('.pnec-preparedness .ocs-card', white)],
    'pages/community-events-and-activities.html': [],
    'pages/profile.html': [],
    'pages/settings.html': [('.pnec-preference-card', white), ('#preview-button', orange)],
    'pages/register.html': [('.auth-form-stack', white), ('#login-submit-btn', orange)],
    'pages/volunteer.html': [('#vol-submit-btn', orange)],
    'role-quiz/': [('#quiz-shell', pale), ('.start-btn', orange)],
}

with sync_playwright() as play:
    browser = play.chromium.launch()
    for width in (390, 820, 1440):
        context = browser.new_context(viewport={'width': width, 'height': 768 if width == 1440 else 900}, color_scheme='dark', reduced_motion='reduce')
        context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        page = context.new_page()
        page.goto(base, wait_until='networkidle')
        expect(page.locator('html')).to_have_attribute('data-appearance-resolved', 'light')
        expect(page.locator('html')).to_have_css('color-scheme', 'light')
        expect(page.locator('#pnec-site-header')).to_have_css('background-color', 'rgb(255, 255, 255)')
        expect(page.locator('.pnec-hero')).to_have_css('background-color', tint)
        expect(page.locator('.pnec-about-preview')).to_have_css('background-color', tint)
        expect(page.locator('.pnec-action').first).to_have_css('background-color', 'rgb(255, 255, 255)')
        expect(page.locator('.pnec-hero-copy h1')).to_have_css('color', ink)
        expect(page.locator('.pnec-hero-actions .primary')).to_have_css('background-color', orange)
        assert page.locator('.pnec-hero-backgrounds img.is-current').evaluate('image => image.naturalWidth > 0')
        assert page.locator('.pnec-hero-backgrounds img:not(.is-current)[src]').count() == 0
        assert page.locator('.pnec-hero-pause').is_hidden()
        assert page.locator('.pnec-photo-credit summary').is_visible()
        if width >= 1000:
            # A flush bottom edge fits. Check every action inside the actual short viewport.
            cards = page.locator('.pnec-actions .pnec-action')
            expect(cards).to_have_count(4)
            for element in [page.locator('.pnec-actions'), *cards.all()]:
                expect(element).to_be_visible()
                expect(element).to_be_in_viewport(ratio=1)
                assert element.evaluate('el => el.getBoundingClientRect().bottom <= innerHeight')
        close = page.locator('#pnec-bot-close')
        if close.is_visible():
            close.click()
        page.locator('#pnec-bot-fab').click()
        expect(page.locator('#pnec-bot-panel')).to_have_css('background-color', 'rgb(255, 255, 255)')
        close.click()
        page.screenshot(path=str(args.output_dir / f'light-home-{width}.png'))
        for route, surfaces in routes.items():
            assert page.goto(base + route, wait_until='domcontentloaded').status == 200
            expect(page.locator('#pnec-site-header')).to_have_css('background-color', 'rgb(255, 255, 255)')
            expect(page.locator('body')).to_have_css('background-color', pale)
            expect(page.locator('body')).to_have_css('color', ink)
            for selector, color in surfaces:
                expect(page.locator(selector).first).to_have_css('background-color', color)
            if route == 'pages/preparedness-resources.html':
                page.screenshot(path=str(args.output_dir / f'light-resources-{width}.png'))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, route)
        page.goto(base + 'pages/settings.html')
        for preset in presets:
            page.locator(f'[data-theme="{preset}"]').click()
            expect(page.locator('#appearance-contrast')).to_contain_text('Good contrast.')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, preset)
            sample = page.locator(f'[data-theme="{preset}"] .ocs__prefs-swatch-sample')
            text = sample.evaluate('element => getComputedStyle(element).color')
            page.goto(base, wait_until='domcontentloaded')
            expect(page.locator('.pnec-hero-copy h1')).to_have_css('color', text)
            header_surface = page.locator('#pnec-site-header').evaluate('element => getComputedStyle(element).backgroundColor')
            expect(page.locator('.pnec-hero')).to_have_css('background-color', tint if preset == 'site-default' else header_surface)
            expect(page.locator('.pnec-action').first).to_have_css('background-color', header_surface)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, preset, 'home')
            page.goto(base + 'pages/preparedness-resources.html', wait_until='domcontentloaded')
            expect(page.locator('.pnec-preparedness .ocs-card').first).to_have_css('background-color', header_surface)
            expect(page.locator('#preparedness-journey')).to_have_css('color', text)
            page.goto(base + 'pages/settings.html', wait_until='domcontentloaded')
        page.locator('#appearance-theme').select_option('dark')
        page.goto(base, wait_until='networkidle')
        expect(page.locator('html')).to_have_attribute('data-appearance-resolved', 'dark')
        assert page.locator('html').evaluate("element => element.classList.contains('pb-theme-dark')")
        expect(page.locator('#pnec-site-header')).to_have_css('background-color', 'rgb(23, 38, 56)')
        if close.is_visible():
            close.click()
        page.screenshot(path=str(args.output_dir / f'saved-dark-{width}.png'))
        page.goto(base + 'pages/settings.html')
        page.locator('[data-theme="site-default"]').click()
        expect(page.locator('html')).to_have_attribute('data-appearance-resolved', 'light')
        page.locator('#appearance-theme').select_option('system')
        expect(page.locator('[data-theme="site-default"]')).to_have_attribute('aria-pressed', 'false')
        page.goto(base, wait_until='networkidle')
        assert page.evaluate("JSON.parse(localStorage.getItem('pnec_appearance_v1')).theme") == 'system'
        expect(page.locator('html')).to_have_attribute('data-appearance-resolved', 'dark')
        expect(page.locator('.pnec-hero')).to_have_css('background-color', 'rgb(20, 46, 64)')
        expect(page.locator('.pnec-action').first).to_have_css('background-color', 'rgb(23, 38, 56)')
        page.goto(base + 'pages/settings.html')
        page.locator('[data-theme="site-default"]').click()
        expect(page.locator('[data-theme="site-default"]')).to_have_attribute('aria-pressed', 'true')
        page.goto(base, wait_until='networkidle')
        expect(page.locator('.pnec-hero')).to_have_css('background-color', tint)
        expect(page.locator('.pnec-action').first).to_have_css('background-color', white)
        page.goto(base + 'pages/settings.html')
        page.locator('#pnec-appearance-form button[type="reset"]').click()
        expect(page.locator('html')).to_have_attribute('data-appearance-resolved', 'light')
        context.unroute_all(behavior='wait')
        context.close()
        print(f'PASS at {width}px', flush=True)
