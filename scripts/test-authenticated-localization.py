"""Collect authenticated fallbacks on a loopback build backed by a marked disposable API."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--api-url', required=True)
parser.add_argument('--roles', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--language', choices=('en','es','hi','ko','ar','zh'))
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
api = args.api_url.rstrip('/')
for endpoint in (base, api):
    assert urlsplit(endpoint).scheme == 'http' and urlsplit(endpoint).hostname == '127.0.0.1'
accounts = json.loads(args.roles.read_text())
assert set(accounts) == {'resident', 'volunteer', 'coordinator', 'staff', 'admin'}
assert all(account['user']['email'].endswith('@example.test') for account in accounts.values())
root = Path(__file__).resolve().parents[1]
routes = ('profile', 'settings', 'dashboard', 'checklist', 'volunteer', 'find-your-neighborhood', 'manage-events', 'admin')
error_cases = {
    'INVALID_CREDENTIALS': 'Incorrect email or password. Please try again.',
    'THEME_INVALID': 'Use a readable palette and a name of up to 60 characters.',
    'WEEKLY_TIP_INVALID': 'Check the tip fields, publication week, and source link.',
    'EVENT_INVALID': 'Unable to save the event. Check the dates and refresh to confirm its status.',
    'QUIZ_INCOMPLETE': 'Answer all ten questions with yes or no.',
    'CHECKLIST_INVALID': 'The checklist could not be saved. Check your selections and try again.',
    'ANNOUNCEMENT_INVALID': 'Check the announcement message, level, and expiry date.',
    'NETWORK_ERROR': 'Cannot reach the PNEC service. The service or network may be unavailable; retry shortly.',
}
result = []
with sync_playwright() as play:
    request = play.request.new_context()
    marker = request.get(api + '/api/local-review').json()
    assert marker['disposable'] and marker['external_providers'] is False
    browser = play.chromium.launch()
    for language in ((args.language,) if args.language else ('en', 'es', 'hi', 'ko', 'ar', 'zh')):
        catalog = {} if language == 'en' else json.loads((root / '_data' / f'pnec_{language}.json').read_text())
        for role, account in accounts.items():
            context = browser.new_context(viewport={'width':1440, 'height':900}, reduced_motion='reduce')
            def route_local(route):
                url = route.request.url
                if url.startswith('http://127.0.0.1:8425/'):
                    return route.continue_(url=api + urlsplit(url).path + ('?' + urlsplit(url).query if urlsplit(url).query else ''))
                return route.continue_() if url.startswith((base, api + '/')) else route.abort()
            context.route('**/*', route_local)
            context.add_init_script(f"""localStorage.setItem('pnec_token', {json.dumps(account['token'])});
                localStorage.setItem('pnec_user', {json.dumps(json.dumps(account['user']))});
                localStorage.setItem('pnec_appearance_v1', {json.dumps(json.dumps({'language':language}))});""")
            page = context.new_page()
            for name in routes:
                response = page.goto(base + f'pages/{name}.html', wait_until='networkidle')
                assert response.ok
                expect(page.locator('html')).to_have_attribute('data-site-language', language)
                expect(page.locator('html')).to_have_attribute('dir', 'rtl' if language == 'ar' else 'ltr')
                expect(page.locator('#navbar-auth-logged-in')).to_be_visible()
                if name == 'manage-events':
                    editor = expect(page.locator('#events-editor'))
                    if role == 'admin':
                        editor.to_be_visible()
                    else:
                        editor.to_be_hidden()
                if name == 'admin' and role == 'admin':
                    page.locator('[data-tab="alerts"]').click()
                    page.locator('#adm-new-alert-btn').click()
                strings = page.locator('[data-source-language=en]:visible').evaluate_all(
                    r'(nodes) => [...new Set(nodes.map(n => n.textContent.trim().replace(/\s+/g, " ")))].filter(Boolean)')
                result.append({'language':language,'role':role,'route':name,'fallbacks':strings})
            localized = page.evaluate("""cases => Object.fromEntries(Object.keys(cases).map(code => [
                code, localizeRequestError({code,message:'PRIVATE fixture detail'})]))""", error_cases)
            for code, english in error_cases.items():
                if language != 'en':
                    assert english in catalog, (language, code)
                assert localized[code] == catalog.get(english, english), (language, code, localized[code])
            if role == 'admin':
                invalid_requests = [
                    ('PUT', '/api/preferences/themes/00000000-0000-4000-8000-000000000001',
                     {'name': '', 'colors': {}}, 'THEME_INVALID'),
                    ('PATCH', '/api/preparedness', {'items': 'invalid'}, 'CHECKLIST_INVALID'),
                    ('POST', '/api/preparedness/weekly', {'week_start': 'not a date'}, 'WEEKLY_TIP_INVALID'),
                    ('POST', '/api/announcements', {'message': ''}, 'ANNOUNCEMENT_INVALID'),
                    ('POST', '/api/events', {'title': ''}, 'EVENT_INVALID'),
                    ('POST', '/api/preparedness/quiz', {'answers': {}}, 'QUIZ_INCOMPLETE'),
                ]
                for method, path, body, code in invalid_requests:
                    observed = page.evaluate('''async ([method, path, body]) => {
                        try {
                            await pnecJsonRequest(API_BASE + path, {method,
                                headers: _getAuthHeaders(), body: JSON.stringify(body)});
                        } catch (error) {
                            return {code: error.code, text: localizeRequestError(error)};
                        }
                    }''', [method, path, body])
                    english = error_cases[code]
                    assert observed == {'code':code, 'text':catalog.get(english, english)}, (language, path, observed)
            context.unroute_all(behavior='wait')
            context.close()
            print(f'PASS {language} {role}: {len(routes)} authenticated routes and {len(error_cases)} safe error messages', flush=True)
            args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
