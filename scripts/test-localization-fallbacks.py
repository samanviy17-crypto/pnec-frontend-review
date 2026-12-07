"""Detect new visible English fallbacks using a loopback-only Jekyll build."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--site', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
assert urlsplit(base).scheme == 'http' and urlsplit(base).hostname in {'localhost', '127.0.0.1'}
assert (args.site / 'index.html').is_file(), args.site
allowlist_path = Path(__file__).with_name('localization-fallbacks.json')
allowed = set(json.loads(allowlist_path.read_text()))
routes = []
for path in sorted(args.site.rglob('*.html')):
    relative = path.relative_to(args.site)
    if 'assets' in relative.parts:
        continue
    route = relative.as_posix().removesuffix('index.html') if relative.name == 'index.html' else relative.as_posix()
    routes.append(route)
report = {}
unexpected = []

with sync_playwright() as play:
    browser = play.chromium.launch()
    for language in ('es', 'hi', 'ko', 'ar', 'zh'):
        context = browser.new_context(viewport={'width':1440,'height':900}, reduced_motion='reduce')
        context.add_init_script(f"localStorage.setItem('pnec_appearance_v1',JSON.stringify({{language:'{language}'}}))")
        context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        page = context.new_page()
        report[language] = {}
        for route in routes:
            response = page.goto(base + route, wait_until='networkidle')
            assert response.ok, (language, route, response.status)
            # The standalone legacy RPG currently has no shared localization runtime.
            if route != 'rpg/latest/':
                assert page.locator('html').get_attribute('data-site-language') == language, (language, route)
                assert page.locator('html').get_attribute('dir') == ('rtl' if language == 'ar' else 'ltr'), (language, route)
            values = page.locator('[data-source-language=en]:visible').evaluate_all(
                r'(nodes)=>[...new Set(nodes.map(n=>n.textContent.trim().replace(/\s+/g," ")))].filter(Boolean)')
            report[language][route] = values
            for value in values:
                fingerprint = sha256(json.dumps([language, route, value], ensure_ascii=False).encode()).hexdigest()
                if fingerprint not in allowed:
                    unexpected.append({'language': language, 'route': route, 'text': value})
        context.unroute_all(behavior='wait')
        context.close()

args.output.write_text(json.dumps({'fallbacks':report, 'unexpected':unexpected}, ensure_ascii=False, indent=2) + '\n')
total = sum(len(values) for pages in report.values() for values in pages.values())
print(f'Checked {len(routes)} routes per locale. {total} visible fallback instances, {len(unexpected)} unexpected.')
assert not unexpected, f'Unexpected English fallback. See {args.output}.'
