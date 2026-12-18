"""Detect new visible English fallbacks using a loopback-only Jekyll build."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

languages = ('es', 'hi', 'ko', 'ar', 'zh')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--site', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--width', type=int, default=1440)
parser.add_argument('--baseline', type=Path, help='Baseline JSON from a comparable route audit')
parser.add_argument('--language', action='append', choices=languages, help='Run a targeted locale batch')
parser.add_argument('--route', action='append', help='Limit an incremental check to a built route (use / for the homepage)')
parser.add_argument('--classification', type=Path, help='Reviewed source-string classification JSON')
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
if args.route:
    selected = {route.removeprefix('/') for route in args.route}
    assert selected <= set(routes), sorted(selected - set(routes))
    routes = [route for route in routes if route in selected]
report = {}
unexpected = []
inventory = []
classification = {}
if args.classification:
    for row in json.loads(args.classification.read_text()):
        assert row['source'] not in classification, row['source']
        classification[row['source']] = row


def content_category(route, source):
    if source in {'Poway Neighborhood Emergency Corps', 'PNEC'}:
        return 'organization name'
    if source == 'contact@example.test':
        return 'synthetic fixture address'
    if source.startswith('Your account could not be checked. Cannot reach the local PNEC backend'):
        return 'synthetic fixture error'
    if route in {'pages/fire-safety.html', 'pages/checklist.html', 'pages/kit.html'}:
        return 'interface or preparedness guidance; classify before translation'
    if route == 'pages/events-archive.html':
        return 'archive copy or interface; editorial review may apply'
    return 'unclassified; verify ownership and meaning'


with sync_playwright() as play:
    browser = play.chromium.launch()
    for language in args.language or languages:
        context = browser.new_context(viewport={'width':args.width,'height':900}, reduced_motion='reduce')
        context.add_init_script(f"localStorage.setItem('pnec_appearance_v1',JSON.stringify({{language:'{language}'}}))")
        context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        page = context.new_page()
        report[language] = {}
        for route in routes:
            response = page.goto(base + route, wait_until='networkidle')
            assert response.ok, (language, route, response.status)
            root = page.locator('html')
            assert root.get_attribute('data-site-language') == language, (language, route)
            assert root.get_attribute('dir') == ('rtl' if language == 'ar' else 'ltr'), (language, route)
            entries = page.locator('[data-source-language=en]:visible').evaluate_all(
                r"""nodes => nodes.map(node => {
                    const component = node.closest(
                        '[data-community-tools], dialog, [role="dialog"], section, form, nav, header, footer, main'
                    );
                    return {
                        text: node.textContent.trim().replace(/\s+/g, ' '),
                        component: component?.id || component?.dataset.communityTools
                            || component?.getAttribute('aria-label') || component?.localName || node.localName,
                    };
                })""")
            values = list(dict.fromkeys(entry['text'] for entry in entries if entry['text']))
            seen = set()
            for entry in entries:
                key = (entry['component'], entry['text'])
                if key in seen or not entry['text']:
                    continue
                seen.add(key)
                classified = classification.get(entry['text'])
                inventory.append(dict(
                    language=language, route=route,
                    category=classified['category'] if classified else content_category(route, entry['text']),
                    reason=classified['reason'] if classified else None, **entry,
                ))
            report[language][route] = values
            for value in values:
                fingerprint = sha256(json.dumps([language, route, value], ensure_ascii=False).encode()).hexdigest()
                if fingerprint not in allowed:
                    unexpected.append({'language': language, 'route': route, 'text': value})
        context.unroute_all(behavior='wait')
        context.close()

report_data = {'fallbacks': report, 'unexpected': unexpected, 'inventory': inventory}
if args.classification:
    report_data['remaining_translatable'] = sorted({
        entry['text'] for entry in inventory if entry['category'] in {'interface', 'informational'}
    })
    report_data['unclassified'] = sorted({entry['text'] for entry in inventory if not entry['reason']})
if args.baseline:
    original = json.loads(args.baseline.read_text())['fallbacks']
    differences = {}
    for language, pages in report.items():
        before = {(route, value) for route, values in original[language].items() if route in pages for value in values}
        after = {(route, value) for route, values in pages.items() for value in values}
        differences[language] = {'original': len(before), 'remaining': len(after),
                                 'absent_from_current_snapshot': len(before - after),
                                 'new_to_current_snapshot': len(after - before),
                                 'remaining_unique_strings': len({value for _, value in after})}
    report_data['comparison'] = differences
args.output.write_text(json.dumps(report_data, ensure_ascii=False, indent=2) + '\n')
total = sum(len(values) for pages in report.values() for values in pages.values())
print(f'Checked {len(routes)} routes per locale. {total} visible fallback instances, {len(unexpected)} unexpected.')
assert not unexpected, f'Unexpected English fallback. See {args.output}.'
