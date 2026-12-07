"""Exercise dedicated admin pages and volunteer workflows on a disposable site."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--api-url', required=True)
parser.add_argument('--roles', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--screenshots', type=Path)
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
api = args.api_url.rstrip('/')
for endpoint in (base, api):
    assert urlsplit(endpoint).scheme == 'http' and urlsplit(endpoint).hostname == '127.0.0.1'
accounts = json.loads(args.roles.read_text())
assert all(account['user']['email'].endswith('@example.test') for account in accounts.values())
tools = sorted(path.stem for path in (Path(__file__).resolve().parents[1] / 'pages').glob('admin-*.html'))
source = Path(__file__).resolve().parents[1]
results = []


def local_request(route):
    url = route.request.url
    if url.startswith('http://127.0.0.1:8425/'):
        return route.continue_(url=api + url.removeprefix('http://127.0.0.1:8425'))
    return route.continue_() if url.startswith((base, api + '/')) else route.abort()


def configure(context, account, language):
    context.route('**/*', local_request)
    context.add_init_script(f"""localStorage.setItem('pnec_token', {json.dumps(account['token'])});
        localStorage.setItem('pnec_user', {json.dumps(json.dumps(account['user']))});
        localStorage.setItem('pnec_appearance_v1', {json.dumps(json.dumps({'language': language}))});""")


with sync_playwright() as play:
    request = play.request.new_context()
    marker = request.get(api + '/api/local-review').json()
    assert marker['disposable'] and marker['external_providers'] is False
    browser = play.chromium.launch()
    for language in ('en', 'es', 'hi', 'ko', 'ar', 'zh'):
        catalog = {} if language == 'en' else json.loads((source / '_data' / f'pnec_{language}.json').read_text())
        context = browser.new_context(reduced_motion='reduce')
        configure(context, accounts['admin'], language)
        page = context.new_page()
        name = f'Synthetic Phase 9 {uuid4().hex}'
        fixture = request.post(api + '/api/volunteer/submit', data={
            'name': name, 'email': f'{uuid4().hex}@example.test',
            'role': 'cert_volunteer', 'message': 'Synthetic volunteer message'})
        assert fixture.ok
        for tool in tools:
            response = page.goto(base + f'pages/{tool}.html')
            assert response.ok
            expect(page.locator('html')).to_have_attribute('data-site-language', language)
            expect(page.locator('html')).to_have_attribute('dir', 'rtl' if language == 'ar' else 'ltr')
            interactions = []
            if tool == 'admin-blog':
                page.locator('#ab-new').click()
                page.locator('#ab-save').click()
                toast = page.locator('#ab-toast')
                message = 'Title is required.'
                expect(toast).to_have_text(catalog.get(message, message))
                page.locator('#ab-title').fill(name)
                page.locator('#ab-content').fill('Synthetic Phase 9 draft')
                with page.expect_response(lambda res: urlsplit(res.url).path == '/api/blog' and res.request.method == 'POST') as pending:
                    page.locator('#ab-save').click()
                assert pending.value.ok
                assert pending.value.json()['post']['published'] is False
                message = 'Draft saved.'
                expect(toast).to_contain_text(catalog.get(message, message))
                message = 'Delete this post? This action cannot be undone.'
                dialogs = []
                def accept_deletion(dialog):
                    dialogs.append(dialog.message)
                    dialog.accept()
                page.once('dialog', accept_deletion)
                with page.expect_response(lambda res: '/api/blog/' in res.url and res.request.method == 'DELETE') as pending:
                    page.locator('#ab-delete').click()
                assert pending.value.ok
                assert dialogs == [catalog.get(message, message)]
                message = 'Deleted.'
                expect(toast).to_have_text(catalog.get(message, message))
                interactions = ['form validation', 'save synthetic draft', 'confirm deletion', 'delete draft']
            if tool == 'admin-volunteer':
                search = page.locator('#av-search')
                with page.expect_response(lambda res: '/api/volunteer/interests?' in res.url and 'q=' in res.url):
                    search.fill(name)
                expect(page.locator('.av-row')).to_have_count(1)
                row = page.locator('.av-row').filter(has_text=name)
                expect(row).to_be_visible()
                expect(row.locator('.av-status-pill')).to_have_text(catalog.get('New', 'New'))
                row.get_by_role('button').click()
                detail = row.locator('.av-detail')
                expect(detail.locator('textarea')).to_have_attribute('placeholder', catalog.get('Add an admin note', 'Add an admin note'))
                note_button = detail.locator('[data-action="add-note"]')
                page.once('dialog', lambda dialog: (results.append({
                    'language': language, 'route': tool, 'dialog': dialog.message}), dialog.accept()))
                note_button.click()
                assert results[-1]['dialog'] == catalog.get('Type a note first.', 'Type a note first.')
                detail.locator('textarea').fill('Synthetic Phase 9 note')
                with page.expect_response(lambda res: '/api/volunteer/interests/' in res.url and res.request.method == 'PATCH') as pending:
                    note_button.click()
                assert pending.value.ok
                expect(row.locator('.av-detail')).to_be_hidden()
                row.get_by_role('button').click()
                expect(row.locator('.av-notes-box')).to_contain_text('Synthetic Phase 9 note')
                if args.screenshots and language in ('en', 'ar'):
                    args.screenshots.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=args.screenshots / f'volunteer-{language}.png', animations='disabled')
                with page.expect_response(lambda res: '/api/volunteer/interests/' in res.url and res.request.method == 'PATCH') as pending:
                    detail.locator('[data-value="contacted"]').click()
                assert pending.value.ok
                expect(row.locator('.av-status-pill')).to_have_text(catalog.get('Contacted', 'Contacted'))
                search.fill(name + ' no results')
                expect(page.locator('.av-empty h3')).to_have_text(catalog.get('No matching submissions', 'No matching submissions'))
                failed_route = '**/api/volunteer/interests?*'
                page.route(failed_route, lambda route: route.fulfill(status=503, json={},
                    headers={'Access-Control-Allow-Origin': f'{urlsplit(base).scheme}://{urlsplit(base).netloc}',
                             'Access-Control-Allow-Credentials': 'true'}))
                page.locator('#av-refresh').click()
                label = 'Could not load volunteer submissions. Try again.'
                expect(page.locator('#av-load-error')).to_have_text(catalog.get(label, label))
                expect(page.locator('#av-load-error')).to_be_visible()
                page.unroute(failed_route)
                interactions = ['search', 'populated', 'expand', 'validation dialog', 'persist note',
                                'status update', 'empty', 'API failure']
            fallbacks = page.locator('main [data-source-language=en]:visible').evaluate_all(
                r'nodes => [...new Set(nodes.map(n => n.textContent.trim().replace(/\s+/g, " ")))].filter(Boolean)')
            results.append({'language': language, 'route': tool, 'interactions': interactions, 'fallbacks': fallbacks})
        context.close()
        context = browser.new_context()
        configure(context, accounts['resident'], language)
        page = context.new_page()
        page.goto(base + 'pages/admin-volunteer.html')
        message = 'Administrator login required. Sign in with your account and retry.'
        expect(page.locator('#av-auth-error.is-visible')).to_have_text(catalog.get(message, message))
        expect(page.locator('#av-app')).to_be_hidden()
        context.close()
        args.output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n')
        print(f'PASS {language}: {len(tools)} route renders, volunteer workflow and role denial', flush=True)
