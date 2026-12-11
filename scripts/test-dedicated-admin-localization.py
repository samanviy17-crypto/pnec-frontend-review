"""Exercise dedicated admin pages and volunteer workflows on a disposable site."""
import argparse
import base64
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from playwright.sync_api import Error, expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--api-url', required=True)
parser.add_argument('--roles', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--screenshots', type=Path)
parser.add_argument('--editor-fixtures', action='store_true')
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
    try:
        if url.startswith('http://127.0.0.1:8425/'):
            return route.continue_(url=api + url.removeprefix('http://127.0.0.1:8425'))
        return route.continue_() if url.startswith((base, api + '/')) else route.abort()
    except Error as error:
        # Chromium can report a canceled navigation request to both route levels.
        if 'Route is already handled!' not in str(error):
            raise


def exercise_editor(page, catalog, original):
    def localized(key):
        return catalog.get(key, key)

    connected = True
    restore_allowed = False
    restores = []
    origin = f'{urlsplit(base).scheme}://{urlsplit(base).netloc}'
    headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true'}

    def offline_provider(route):
        operation = urlsplit(route.request.url).path.rsplit('/', 1)[-1]
        if operation == 'rollback' and route.request.method == 'POST':
            restores.append(route.request.post_data_json)
            return route.fulfill(status=200 if restore_allowed else 503, headers=headers,
                                 json={'ok': restore_allowed, 'commit_sha': 'restored'})
        payloads = {
            'health': {'auth': {'ok': True}, 'github': {'ok': connected, 'full_name': 'synthetic/site'},
                       'groq': {'ok': False}},
            'file': {'ok': True, 'content': original, 'sha': 'offline-fixture'},
            'history': {'ok': True, 'items': [{'short_sha': 'fixture', 'sha': 'fixture',
                                               'message': 'Synthetic history entry'}]},
            'diff': {'ok': True, 'path': 'fixture.html', 'lines_added': 1, 'lines_removed': 0,
                     'diff': '+Synthetic editor draft'},
        }
        if operation not in payloads or (route.request.method != 'GET' and operation != 'diff'):
            return route.abort()
        return route.fulfill(headers=headers, json=payloads[operation])

    page.route('**/api/admin/publish/**', offline_provider)
    page.reload(wait_until='networkidle')
    sidebar = page.locator('.ae-page-item')
    expect(sidebar.first).to_be_visible()
    page.locator('#ae-page-filter').fill('checklist')
    item = page.locator('.ae-page-item:not(.is-hidden)').first
    expect(item).to_be_visible()
    item.click()
    expect(page.locator('#ae-source')).to_have_value(original)
    page.locator('#ae-source').fill('<p>Synthetic editor draft</p>')
    page.locator('.ae-editor-tab[data-tab="diff"]').click()
    expect(page.locator('#ae-diff-pre')).to_contain_text('Synthetic editor draft')
    page.locator('.ae-editor-tab[data-tab="history"]').click()
    expect(page.locator('.ae-history-msg')).to_have_text('Synthetic history entry')
    restore_dialogs = []

    def cancel_restore(dialog):
        assert dialog.type == 'confirm'
        restore_dialogs.append(dialog.message)
        dialog.dismiss()

    page.once('dialog', cancel_restore)
    page.locator('.ae-history-row [data-action="restore"]').click()
    confirmation = catalog.get('admin.editor.restoreConfirmation',
        'Restore “{page}” to commit {commit}? This creates a new commit on main and preserves existing history.')
    title = page.locator('#ae-editor-title').inner_text()
    assert restore_dialogs == [confirmation.replace('{page}', title).replace('{commit}', 'fixture')]
    assert not restores
    page.once('dialog', lambda dialog: dialog.accept())
    page.locator('.ae-history-row [data-action="restore"]').click()
    expect(page.locator('#ae-toast')).to_have_text(localized('Could not restore the revision. Try again.'))
    assert restores[-1]['sha'] == 'fixture'
    page.locator('.ae-editor-tab[data-tab="source"]').click()
    page.locator('#ae-publish').click()
    expect(page.locator('#ae-publish-dlg')).to_be_visible()
    page.locator('#ae-pub-cancel').click()
    expect(page.locator('#ae-publish-dlg')).to_be_hidden()
    page.locator('#ae-source').fill(original)
    page.locator('.ae-editor-tab[data-tab="history"]').click()
    restore_allowed = True
    page.once('dialog', lambda dialog: dialog.accept())
    page.locator('.ae-history-row [data-action="restore"]').click()
    expect(page.locator('#ae-toast')).to_contain_text(localized('Revision restored. Reloading file…'))
    assert len(restores) == 2
    connected = False
    page.reload(wait_until='networkidle')
    expect(page.locator('#ae-health-msg')).to_have_text(localized('GitHub is unavailable. Contact a site administrator.'))
    return ['source filtering', 'draft edit', 'diff', 'populated history', 'restore confirmation cancel', 'restore failure', 'restore success', 'confirmation cancel', 'provider unavailable']


def exercise_secondary_tools(page, tool, catalog):
    origin = f'{urlsplit(base).scheme}://{urlsplit(base).netloc}'
    headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true'}
    if tool in ('admin-nav', 'admin-map-hotspots'):
        is_nav = tool == 'admin-nav'
        initial = ('- title: "Synthetic first"\n  url: "/pages/first.html"\n'
                   '- title: "Synthetic second"\n  url: "/pages/second.html"\n') if is_nav else json.dumps({
            'neighborhoods': [{'id': 9, 'name': 'Synthetic area', 'number': 9, 'x': 0.3, 'y': 0.4,
                               'polygon': [[0.3, 0.4], [0.31, 0.4], [0.3, 0.41]]}]})
        writes = []
        allow_save = False
        def offline_editor(route):
            operation = urlsplit(route.request.url).path.rsplit('/', 1)[-1]
            if route.request.method == 'POST':
                assert operation == 'file'
                writes.append(route.request.post_data_json)
                return route.fulfill(status=200 if allow_save else 503, headers=headers, json={'ok': allow_save, 'file_sha': 'saved-fixture'})
            payload = {'health': {'auth': {'ok': True}},
                       'file': {'ok': True, 'content': initial, 'sha': 'fixture'},
                       'pages': {'ok': True, 'pages': []}}
            return route.fulfill(headers=headers, json=payload[operation])
        page.route('**/api/admin/publish/**', offline_editor)
        page.reload(wait_until='networkidle')
        prefix = 'an' if is_nav else 'amh'
        if is_nav:
            expect(page.locator('#title-0')).to_have_value('Synthetic first')
            page.locator('#an-add').click()
            page.locator('#title-2').fill('')
            page.locator('#an-save').click()
            validation = 'Title is required.'
            expect(page.locator('#an-toast')).to_have_text(catalog.get(validation, validation))
            assert writes == []
            page.locator('#title-2').fill('Synthetic third')
            page.locator('.an-item').nth(2).locator('button').first.click()
            expect(page.locator('#title-1')).to_have_value('Synthetic third')
        else:
            marker = page.locator('#amh-svg circle')
            marker.scroll_into_view_if_needed()
            bounds = marker.bounding_box()
            assert bounds
            x, y = bounds['x'] + bounds['width'] / 2, bounds['y'] + bounds['height'] / 2
            marker.dispatch_event('pointerdown', {'clientX': x, 'clientY': y})
            page.locator('body').dispatch_event('pointermove', {'clientX': x + 22, 'clientY': y + 10})
            page.locator('body').dispatch_event('pointerup')
            expect(page.locator('#amh-card-title')).to_contain_text('Synthetic area')
        page.locator(f'#{prefix}-save').click()
        failed = 'Save failed'
        expect(page.locator(f'#{prefix}-toast')).to_have_text(catalog.get(failed, failed))
        assert len(writes) == 1
        if is_nav:
            assert 'Synthetic third' in writes[0]['content']
        else:
            assert json.loads(writes[0]['content'])['neighborhoods'][0]['x'] != 0.3
        confirmation = 'Discard your unsaved changes?' if is_nav else 'Discard your unsaved hotspot changes?'
        dialogs = []
        def discard(dialog):
            dialogs.append(dialog.message)
            dialog.accept()
        page.once('dialog', discard)
        page.locator(f'#{prefix}-revert').click()
        assert dialogs == [catalog.get(confirmation, confirmation)]
        allow_save = True
        if is_nav:
            page.locator('#title-0').fill('Synthetic saved')
        else:
            page.locator('#amh-list li').first.click()
            page.locator('#amh-card-reset').click()
        page.locator(f'#{prefix}-save').click()
        saved = 'Saved. Changes will be visible after the next site build.'
        expect(page.locator(f'#{prefix}-toast')).to_have_text(catalog.get(saved, saved))
        assert len(writes) == 2
        return (['edit', 'validation', 'reorder'] if is_nav else ['drag marker', 'coordinate feedback']) + [
            'offline write error', 'discard confirmation', 'offline save success']
    if tool == 'admin-map-align':
        neighborhood = page.locator('#ama-quick-name')
        expect(neighborhood).not_to_be_empty()
        initial = neighborhood.inner_text()
        page.keyboard.press('ArrowRight')
        expect(neighborhood).not_to_have_text(initial)
        page.keyboard.press('ArrowLeft')
        expect(neighborhood).to_have_text(initial)
        page.locator('#ama-stage').click(position={'x': 12, 'y': 12})
        expect(page.locator('#ama-quick-done')).to_have_text('1')
        page.locator('[data-mode="drag"]').click()
        expect(page.locator('#ama-list li.is-aligned')).to_have_count(1)
        with page.expect_download() as export:
            page.locator('#ama-export').click()
        assert json.loads(Path(export.value.path()).read_text())['neighborhoods']
        expect(page.locator('#ama-toast')).to_contain_text('poway-neighborhoods.json')
        confirmation = 'Reset all alignments to the loaded baseline? Your current changes will be lost.'
        dialogs = []

        def accept_reset(dialog):
            dialogs.append(dialog.message)
            dialog.accept()

        page.once('dialog', accept_reset)
        page.locator('#ama-reset').click()
        assert dialogs == [catalog.get(confirmation, confirmation)]
        expect(page.locator('#ama-list li.is-aligned')).to_have_count(0)
        return ['keyboard next and previous', 'pointer alignment', 'drag mode', 'export', 'reset confirmation']
    if tool == 'admin-chatbot-analytics':
        populated = True
        def analytics(route):
            data = {'totalConvos': 1, 'totalMsgs': 2, 'topics': {'Synthetic topic': 1},
                    'hours': [0] * 23 + [1], 'fbUp': 1}
            return route.fulfill(status=200 if populated else 503, headers=headers, json=data if populated else {})
        page.route('**/api/chat/analytics', analytics)
        page.reload(wait_until='networkidle')
        expect(page.locator('.aa-bar-label')).to_have_text('Synthetic topic')
        expect(page.locator('.aa-hour-cell')).to_have_count(24)
        one = page.evaluate("new Intl.NumberFormat(document.documentElement.lang).format(1)")
        hour = catalog.get('admin.analytics.hourMessages', 'Messages: {count}')
        expect(page.locator('.aa-hour-cell').last).to_have_attribute('title', hour.replace('{count}', one))
        with page.expect_download() as export:
            page.locator('#aa-export-data').click()
        assert json.loads(Path(export.value.path()).read_text())['totalMsgs'] == 2
        populated = False
        page.locator('#aa-refresh').click()
        empty = 'No data yet'
        expect(page.locator('.aa-empty h3')).to_have_text(catalog.get(empty, empty))
        return ['populated charts', 'local export', 'refresh', 'provider failure and empty fallback']
    if tool == 'admin-security':
        available = True
        locked = True
        email = 'synthetic-lockout@example.test'
        def security(route):
            nonlocal locked
            operation = urlsplit(route.request.url).path.rsplit('/', 1)[-1]
            if operation == 'unlock':
                assert route.request.post_data_json == {'email': email}
                locked = False
                return route.fulfill(headers=headers, json={'ok': True})
            lockouts = [{'email': email, 'unlock_in_sec': 120}] if locked else []
            responses = {'summary': {'last_7d': {'total_events': 1}, 'currently_locked': lockouts},
                         'events': {'events': [{'kind': 'login_failed', 'severity': 'warning',
                                               'detail': 'Synthetic security event'}]},
                         'lockouts': {'lockouts': lockouts}}
            return route.fulfill(status=200 if available else 503, headers=headers,
                                 json=responses.get(operation, {}) if available else {})
        page.route('**/api/security/**', security)
        page.reload(wait_until='networkidle')
        expect(page.locator('.as-event-detail')).to_have_text('Synthetic security event')
        page.locator('#as-filter-q').fill('does not match')
        empty = 'No events match the current filters.'
        expect(page.locator('.as-events .as-empty')).to_contain_text(catalog.get(empty, empty))
        page.locator('#as-filter-q').fill('synthetic')
        expect(page.locator('.as-event-detail')).to_have_text('Synthetic security event')
        dialogs = []

        def confirm_unlock(dialog):
            dialogs.append(dialog.message)
            dialog.accept()

        page.once('dialog', confirm_unlock)
        page.locator('[data-unlock]').click()
        template = catalog.get('admin.security.unlockConfirmation',
            'Unlock {email}? This clears the lockout immediately and resets the failed-attempt counter.')
        assert dialogs == [template.replace('{email}', email)]
        expect(page.locator('[data-unlock]')).to_have_count(0)
        available = False
        page.locator('#as-refresh-btn').click()
        error = 'Could not load the security dashboard.'
        expect(page.locator('.as-not-admin h2')).to_have_text(catalog.get(error, error))
        return ['populated details', 'search', 'empty results', 'unlock confirmation', 'unlock success', 'API failure']
    return []


def exercise_admin_hub(page, catalog):
    fixture_user = {'id': 910, 'display_name': "Synthetic O'Neil", 'email': 'role-fixture@example.test',
                    'role': 'resident', 'is_active': True}
    origin = f'{urlsplit(base).scheme}://{urlsplit(base).netloc}'
    headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true'}
    def role_api(route):
        if route.request.method == 'PATCH':
            assert route.request.url.endswith('/910/role')
            fixture_user['role'] = route.request.post_data_json['role']
            return route.fulfill(headers=headers, json={'user': fixture_user})
        return route.fulfill(headers=headers, json={'users': [fixture_user]})
    alerts = []

    def announcement_api(route):
        method = route.request.method
        if method == 'POST':
            alerts.append({'id': 901, **route.request.post_data_json})
            return route.fulfill(status=201, headers=headers, json={'announcement': alerts[0]})
        if method == 'DELETE':
            assert route.request.url.endswith('/901')
            alerts.clear()
            return route.fulfill(headers=headers, json={'ok': True})
        return route.fulfill(headers=headers, json={'announcements': alerts})

    page.route('**/api/announcements**', announcement_api)
    page.route('**/api/admin/users**', role_api)
    page.goto(base + 'pages/admin.html', wait_until='networkidle')
    page.locator('[data-tab="users"]').click()
    page.locator('[data-role-target="910"]').click()
    name = fixture_user['display_name']
    role_target = catalog.get('admin.users.roleTarget', 'Updating role for {name}')
    expect(page.locator('#role-modal-desc')).to_have_text(role_target.replace('{name}', name))
    page.locator('#role-modal-select').select_option('coordinator')
    page.locator('#user-role-modal button').last.click()
    expected = 'Role updated.'
    expect(page.locator('#adm-toast')).to_have_text(catalog.get(expected, expected))
    assert fixture_user['role'] == 'coordinator'
    page.locator('[data-tab="alerts"]').click()
    page.locator('#adm-new-alert-btn').click()
    page.locator('#alert-save-btn').click()
    validation = 'Message is required.'
    expect(page.locator('#adm-toast')).to_have_text(catalog.get(validation, validation))
    page.locator('#alert-message').fill('Synthetic alert')
    page.locator('#alert-save-btn').click()
    posted = 'Alert posted!'
    expect(page.locator('#adm-toast')).to_have_text(catalog.get(posted, posted))
    expect(page.locator('#alerts-tbody')).to_contain_text('Synthetic alert')
    dialogs = []

    def confirm_delete(dialog):
        dialogs.append(dialog.message)
        dialog.accept()

    page.once('dialog', confirm_delete)
    page.locator('#alerts-tbody .btn-danger').click()
    confirmation = 'Delete this alert? It will disappear from the site immediately.'
    assert dialogs == [catalog.get(confirmation, confirmation)]
    deleted = 'Alert deleted.'
    expect(page.locator('#adm-toast')).to_have_text(catalog.get(deleted, deleted))
    assert not alerts
    page.unroute_all(behavior='wait')
    return ['populated users', 'role form and update', 'alert form validation', 'alert submission', 'alert deletion confirmation and result']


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
        if args.editor_fixtures and language != 'en':
            required = {
                'admin.editor.restoreConfirmation', 'Revision restored. Reloading file…',
                'Could not restore the revision. Try again.',
                'Reset all alignments to the loaded baseline? Your current changes will be lost.',
                'admin.security.unlockConfirmation', 'admin.analytics.hourMessages',
                'Saved. Changes will be visible after the next site build.',
                'Delete this alert? It will disappear from the site immediately.',
                'Alert posted!', 'Alert deleted.',
            }
            assert required <= catalog.keys(), (language, sorted(required - catalog.keys()))
        context = browser.new_context(reduced_motion='reduce')
        configure(context, accounts['admin'], language)
        page = context.new_page()
        name = f'Synthetic Phase 9 {uuid4().hex}'
        fixture = request.post(api + '/api/volunteer/submit', data={
            'name': name, 'email': f'{uuid4().hex}@example.test',
            'role': 'cert_volunteer', 'message': 'Synthetic volunteer message'})
        assert fixture.ok
        for tool in tools:
            response = page.goto(base + f'pages/{tool}.html', wait_until='networkidle')
            assert response.ok
            expect(page.locator('html')).to_have_attribute('data-site-language', language)
            expect(page.locator('html')).to_have_attribute('dir', 'rtl' if language == 'ar' else 'ltr')
            interactions = []
            if args.editor_fixtures and tool in ('admin-nav', 'admin-map-hotspots', 'admin-map-align', 'admin-chatbot-analytics', 'admin-security'):
                interactions = exercise_secondary_tools(page, tool, catalog)
                page.unroute_all(behavior='wait')
            if tool == 'admin-editor' and args.editor_fixtures:
                interactions = exercise_editor(page, catalog, '<p>Synthetic baseline</p>')
                page.unroute_all(behavior='wait')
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
                upload_bytes = b'Synthetic offline cover'
                def upload(route):
                    payload = route.request.post_data_json
                    assert base64.b64decode(payload['content_b64']) == upload_bytes
                    return route.fulfill(json={'ok': True})
                page.route('**/api/admin/publish/upload', upload)
                with page.expect_file_chooser() as chooser:
                    page.locator('#ab-cover-upload').click()
                chooser.value.set_files({'name': 'fixture.png', 'mimeType': 'image/png', 'buffer': upload_bytes})
                expect(page.locator('#ab-cover-url')).to_have_value(re.compile(r'/assets/images/uploads/.*_fixture.png'))
                message = 'Cover set. Save the post to commit.'
                expect(toast).to_have_text(catalog.get(message, message))
                page.unroute_all(behavior='wait')
                page.locator('#ab-content').fill('Edited synthetic draft')
                with page.expect_response(lambda res: '/api/blog/' in res.url and res.request.method == 'PATCH') as pending:
                    page.locator('#ab-save').click()
                assert pending.value.ok and pending.value.json()['post']['content'] == 'Edited synthetic draft'
                def reject_patch(route):
                    if route.request.method == 'PATCH':
                        return route.fulfill(status=503, json={})
                    return route.fallback()
                page.route('**/api/blog/*', reject_patch)
                page.locator('#ab-content').fill('Rejected synthetic draft')
                page.locator('#ab-save').click()
                message = 'Save failed'
                expect(toast).to_have_text(catalog.get(message, message))
                page.unroute_all(behavior='wait')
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
                interactions = ['form validation', 'save synthetic draft', 'offline upload', 'update draft', 'rejected write', 'confirm deletion', 'delete draft']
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
                role_filter = page.locator('#av-role-filter')
                role_filter.select_option('ham_radio_operator')
                expect(row).to_be_hidden()
                role_filter.select_option('cert_volunteer')
                expect(row).to_be_visible()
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
                page.unroute_all(behavior='wait')
                interactions = ['search', 'populated', 'expand', 'validation dialog', 'persist note',
                                'status update', 'role filter', 'empty', 'API failure']
            fallbacks = page.locator('main [data-source-language=en]:visible').evaluate_all(
                r'nodes => [...new Set(nodes.map(n => n.textContent.trim().replace(/\s+/g, " ")))].filter(Boolean)')
            results.append({'language': language, 'route': tool, 'interactions': interactions, 'fallbacks': fallbacks})
        if args.editor_fixtures:
            results.append({'language': language, 'route': 'admin',
                            'interactions': exercise_admin_hub(page, catalog), 'fallbacks': []})
        context.unroute_all(behavior='wait')
        context.close()
        context = browser.new_context()
        configure(context, accounts['resident'], language)
        page = context.new_page()
        page.goto(base + 'pages/admin-volunteer.html')
        message = 'Administrator login required. Sign in with your account and retry.'
        expect(page.locator('#av-auth-error.is-visible')).to_have_text(catalog.get(message, message))
        expect(page.locator('#av-app')).to_be_hidden()
        context.unroute_all(behavior='wait')
        context.close()
        args.output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n')
        print(f'PASS {language}: {len(tools)} dedicated routes and applicable interactions', flush=True)
