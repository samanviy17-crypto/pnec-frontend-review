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
    history_status = 200
    restores = []
    origin = f'{urlsplit(base).scheme}://{urlsplit(base).netloc}'
    headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true'}

    def offline_provider(route):
        operation = urlsplit(route.request.url).path.rsplit('/', 1)[-1]
        if operation == 'history' and history_status != 200:
            return route.fulfill(status=history_status, headers=headers,
                                 json={'error': 'GROQ_TIMEOUT', 'detail': 'Synthetic provider diagnostic'})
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
    clipboard_messages = (
        'Image uploaded and path copied.',
        'Image uploaded. Copy the path below.',
    )
    page.route('**/api/admin/publish/upload', lambda route: route.fulfill(headers=headers, json={'ok': True}))
    for reject, message in enumerate(clipboard_messages):
        page.evaluate('''reject => Object.defineProperty(navigator, "clipboard", {
            configurable: true,
            value: {writeText: () => reject ? Promise.reject(new Error('offline fixture')) : Promise.resolve()}
        })''', reject)
        page.locator('#ae-upload-input').set_input_files({
            'name': 'clipboard.png', 'mimeType': 'image/png', 'buffer': b'Synthetic image',
        })
        expect(page.locator('#ae-toast')).to_contain_text(localized(message))
        expect(page.locator('#ae-toast code')).to_contain_text('clipboard.png')
    page.evaluate('delete navigator.clipboard')
    page.unroute('**/api/admin/publish/upload')
    page.locator('#ae-page-filter').fill('checklist')
    item = page.locator('.ae-page-item:not(.is-hidden)').first
    expect(item).to_be_visible()
    item.click()
    expect(page.locator('#ae-source')).to_have_value(original)
    page.locator('#ae-source').fill('<p>Synthetic editor draft</p>')
    page.locator('#ae-page-filter').fill('')
    other = page.locator('.ae-page-item:not(.is-active)').first
    target_label = other.locator('.ae-page-item-text').inner_text()
    switches = []
    def keep_draft(dialog):
        switches.append(dialog.message)
        dialog.dismiss()
    page.once('dialog', keep_draft)
    other.click()
    template = catalog.get('admin.editor.switchDiscard', 'Discard unsaved changes and open “{page}”?')
    assert switches == [template.replace('{page}', target_label)]
    expect(page.locator('#ae-source')).to_have_value('<p>Synthetic editor draft</p>')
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
    page.locator('#ae-source').fill('<div>')
    lint = []

    def cancel_lint(dialog):
        lint.append(dialog.message)
        dialog.dismiss()

    page.once('dialog', cancel_lint)
    page.locator('#ae-publish').click()
    unclosed = catalog.get('admin.editor.lintUnclosed', 'The tag {tag} opened on line {line} is unclosed.')
    confirmation = catalog.get('admin.editor.lintConfirmation',
        'Possible problems were found in the HTML. Publish anyway?\n\n{warnings}')
    assert lint == [confirmation.replace('{warnings}', '• ' + unclosed.replace('{tag}', '<div>').replace('{line}', '1'))]
    page.locator('#ae-source').fill('<p>Synthetic editor draft</p>')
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
    history_status = 504
    page.locator('.ae-editor-tab[data-tab="history"]').click()
    timeout = 'The service took too long to respond. Try again.'
    assert not catalog or 'admin.editor.providerTimeout' in catalog
    expect(page.locator('#ae-history-pane')).to_have_text(catalog.get('admin.editor.providerTimeout', timeout))
    upload = page.locator('#ae-upload-input')
    for file, mime, content, message in (
        ('fixture.txt', 'text/plain', b'Synthetic invalid upload', 'Choose a PNG, JPEG, WebP, SVG or GIF image.'),
        ('fixture.png', 'image/png', b'x' * 5_000_001, 'Image too large (max 5 MB).'),
    ):
        upload.set_input_files({'name': file, 'mimeType': mime, 'buffer': content})
        assert not catalog or message in catalog
        expect(page.locator('#ae-toast')).to_have_text(catalog.get(message, message))

    upload_fails = True
    requests_sent = []

    def upload_provider(route):
        data = route.request.post_data_json
        assert base64.b64decode(data['content_b64']) == b'Synthetic image bytes'
        assert data['path'].startswith('assets/images/uploads/')
        requests_sent.append(data['path'])
        return route.fulfill(status=502 if upload_fails else 200, headers=headers,
                             json={'ok': not upload_fails, 'commit_sha': 'fixture'})

    page.route('**/api/admin/publish/upload', upload_provider)
    image = {'name': 'offline-fixture.png', 'mimeType': 'image/png', 'buffer': b'Synthetic image bytes'}
    page.evaluate("""() => {
        window.fixtureReadAsDataURL = FileReader.prototype.readAsDataURL;
        FileReader.prototype.readAsDataURL = function () {
            queueMicrotask(() => this.dispatchEvent(new Event('error')));
        };
    }""")
    upload.set_input_files(image)
    expect(page.locator('#ae-toast')).to_have_text(localized('Could not read file.'))
    assert not requests_sent
    page.evaluate('() => { FileReader.prototype.readAsDataURL = window.fixtureReadAsDataURL; delete window.fixtureReadAsDataURL; }')
    upload.set_input_files(image)
    expect(page.locator('#ae-toast')).to_have_text(localized('Upload failed.'))
    upload_fails = False
    upload.set_input_files(image)
    expect(page.locator('#ae-toast')).to_contain_text(localized('Image inserted.'))
    expect(page.locator('#ae-source')).to_have_value(re.compile('offline-fixture.png'))
    assert len(requests_sent) == 2

    ai_code = None

    def ai_provider(route):
        assert route.request.method == 'POST'
        assert route.request.post_data_json['description'] == 'Synthetic editor request'
        if ai_code:
            return route.fulfill(status=502, headers=headers, json={'error': ai_code})
        return route.fulfill(headers=headers, json={
            'ok': True, 'prompt': 'Synthetic generated prompt', 'target_ai': 'claude',
            'target_ai_label': 'Claude', 'page_path': 'pages/checklist.html', 'page_bytes': 1024,
        })

    page.route('**/api/admin/ai/prompt-engineer', ai_provider)
    title_label = page.locator('#ae-editor-title').inner_text()
    page.locator('#ae-ai-open').click()
    page.locator('#ae-ai-path').fill('pages/checklist.html')
    page.locator('#ae-ai-description').fill('Synthetic editor request')
    page.locator('#ae-ai-generate').click()
    expect(page.locator('#ae-ai-output')).to_have_value('Synthetic generated prompt')
    prompt_result = catalog.get('admin.ai.result', 'Prompt for {provider}')
    expect(page.locator('#ae-ai-result-title')).to_have_text(prompt_result.replace('{provider}', 'Claude'))
    step = 'Open the AI in a new tab and copy the prompt.'
    assert not catalog or step in catalog
    expect(page.locator('#ae-ai-steps li')).to_have_count(5)
    expect(page.locator('#ae-ai-steps li').first).to_have_text(catalog.get(step, step))
    page.locator('#ae-ai-paste-details summary').click()
    paste = page.locator('#ae-ai-paste-input')
    paste.fill('<!doctype html><html><body>Fixture</body></html>')
    expect(page.locator('#ae-ai-paste-status')).to_have_class(re.compile('is-valid'))
    paste.fill('<p>Fixture fragment</p>')
    page.locator('#ae-ai-paste-preview').click()
    title = catalog.get('Partial preview', 'Partial preview')
    preview = page.frame_locator('#ae-ai-paste-iframe')
    expect(preview.locator('pre')).to_have_text('<p>Fixture fragment</p>')
    assert preview.locator('title').text_content() == title
    paste.fill('Synthetic prose without tags')
    expect(page.locator('#ae-ai-paste-status')).to_have_class(re.compile('is-invalid'))
    dialogs = []

    def cancel_paste(dialog):
        dialogs.append(dialog.message)
        dialog.dismiss()

    page.once('dialog', cancel_paste)
    page.locator('#ae-ai-paste-apply').click()
    warning = 'The pasted content does not look like HTML or Liquid. Apply it anyway? You can continue if you are editing a different file type.'
    assert dialogs == [catalog.get('admin.editor.nonHtmlPaste', warning)]
    fragment = '<p>Applied synthetic fragment</p>'
    paste.fill(fragment)
    confirmations = []

    def accept_paste(dialog):
        confirmations.append(dialog.message)
        dialog.accept()

    page.once('dialog', accept_paste)
    page.locator('#ae-ai-paste-apply').click()
    template = catalog.get('admin.editor.replaceDraft',
        'Replace “{page}”? Unsaved changes will be overwritten. You can review the result before publishing.')
    assert confirmations == [template.replace('{page}', title_label)]
    expect(page.locator('#ae-source')).to_have_value(fragment)
    expect(page.locator('#ae-toast')).to_have_text(localized('Applied. Review the source and refresh the preview before publishing.'))
    ai_code = 'GROQ_RATE_LIMITED'
    page.locator('#ae-ai-open').click()
    page.locator('#ae-ai-path').fill('pages/checklist.html')
    page.locator('#ae-ai-description').fill('Synthetic editor request')
    button = page.locator('#ae-ai-generate')
    button.click()
    expect(button).to_be_disabled()
    expect(button).to_have_attribute('data-cooldown', '1')
    message = catalog.get('admin.editor.providerQuota', 'The AI provider limited requests. Wait briefly and try again.')
    expect(page.locator('#ae-toast')).to_have_text(message)
    connected = False
    page.reload(wait_until='networkidle')
    expect(page.locator('#ae-health-msg')).to_have_text(localized('GitHub is unavailable. Contact a site administrator.'))
    return ['source filtering', 'draft edit', 'switch discard confirmation', 'diff', 'populated history', 'restore confirmation cancel', 'restore failure', 'restore success', 'confirmation cancel', 'publish lint confirmation', 'provider timeout feedback', 'AI result and rate-limit cooldown', 'upload validation, provider rejection and success', 'paste full, partial, warning dismissal and application', 'provider unavailable']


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
        conflict = False
        def offline_editor(route):
            operation = urlsplit(route.request.url).path.rsplit('/', 1)[-1]
            if route.request.method == 'POST':
                assert operation == 'file'
                writes.append(route.request.post_data_json)
                if conflict:
                    return route.fulfill(status=409, headers=headers, json={'ok': False})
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
            row = page.locator('.an-item').first
            for name in ('Move up', 'Move down', 'Delete this nav item'):
                assert not catalog or name in catalog
                expect(row.get_by_role('button', name=catalog.get(name, name), exact=True)).to_have_count(1)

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
        extra = []
        if is_nav:
            messages = []

            def keep_item(dialog):
                messages.append(dialog.message)
                dialog.dismiss()

            page.once('dialog', keep_item)
            page.locator('.an-item .is-danger').first.click()
            removal = catalog.get('admin.nav.remove', 'Remove “{item}” from navigation?')
            assert messages == [removal.replace('{item}', 'Synthetic saved')]
            expect(page.locator('#title-0')).to_have_value('Synthetic saved')
            conflict = True
            page.locator('#title-0').fill('Synthetic conflicting edit')
            page.locator('#an-save').click()
            message = 'Someone else updated the nav file. Reloading.'
            expect(page.locator('#an-toast')).to_have_text(catalog.get(message, message))
            expect(page.locator('#title-0')).to_have_value('Synthetic first')
            extra = ['remove confirmation dismissed', 'write conflict and reload']
        return (['edit', 'validation', 'reorder'] if is_nav else ['drag marker', 'coordinate feedback']) + [
            'offline write error', 'discard confirmation', 'offline save success'] + extra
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
        page.locator('#aa-refresh').dispatch_event('click')
        empty = 'No data yet'
        expect(page.locator('.aa-empty h3')).to_have_text(catalog.get(empty, empty))
        return ['populated charts', 'local export', 'refresh', 'provider failure and empty fallback']
    if tool == 'admin-security':
        available = True
        locked = True
        reject_unlock = True
        email = 'synthetic-lockout@example.test'
        def security(route):
            nonlocal locked
            operation = urlsplit(route.request.url).path.rsplit('/', 1)[-1]
            if operation == 'unlock':
                assert route.request.post_data_json == {'email': email}
                if reject_unlock:
                    return route.fulfill(status=503, headers=headers, json={'message': 'Synthetic provider error'})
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

        failure_dialogs = []

        def reject_flow(dialog):
            if dialog.type == 'confirm':
                confirm_unlock(dialog)
            else:
                assert dialog.type == 'alert'
                failure_dialogs.append(dialog.message)
                dialog.dismiss()

        page.on('dialog', reject_flow)
        page.locator('[data-unlock]').click()
        expect(page.locator('[data-unlock]')).to_be_enabled()
        page.remove_listener('dialog', reject_flow)
        failure = 'Could not unlock the account. Try again.'
        assert failure_dialogs == [catalog.get(failure, failure)]
        assert locked
        dialogs.clear()
        reject_unlock = False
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
        return ['populated details', 'search', 'empty results', 'unlock confirmation', 'unlock rejected', 'unlock success', 'API failure']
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
    for tab, plural, name_key, confirm_key, not_found, missing_message, success in (
        ('faq', 'faqs', 'question', 'Delete this FAQ entry?', 'FAQ_ENTRY_NOT_FOUND',
         'This FAQ entry no longer exists.', 'FAQ entry deleted.'),
        ('media', 'posts', 'title', 'Delete this media post? This cannot be undone.', 'MEDIA_POST_NOT_FOUND',
         'This media post no longer exists.', 'Media deleted.'),
    ):
        entries = [{'id': 901, name_key: 'Synthetic target'}, {'id': 902, name_key: 'Synthetic neighbor'}]
        attempts = []
        reject = True

        def content_api(route):
            if route.request.method == 'DELETE':
                assert urlsplit(route.request.url).path.endswith('/901')
                attempts.append(901)
                if reject:
                    return route.fulfill(status=404, headers=headers, json={'code': not_found})
                entries.pop(0)
                return route.fulfill(status=204, headers=headers)
            return route.fulfill(headers=headers, json={plural: entries})

        matcher = re.compile(rf'/api/{tab}(?:[/?]|$)')
        page.route(matcher, content_api)
        page.locator(f'[data-tab="{tab}"]').click()
        table = page.locator(f'#{tab}-tbody')
        target = table.get_by_role('row').filter(has_text='Synthetic target').locator('button')
        dismissed = []

        def cancel_delete(dialog):
            dismissed.append(dialog.message)
            dialog.dismiss()

        page.once('dialog', cancel_delete)
        target.click()
        assert dismissed == [catalog.get(confirm_key, confirm_key)]
        assert not attempts
        page.once('dialog', lambda dialog: dialog.accept())
        target.click()
        assert not catalog or missing_message in catalog
        expect(page.locator('#adm-toast')).to_have_text(catalog.get(missing_message, missing_message))
        reject = False
        page.once('dialog', lambda dialog: dialog.accept())
        target.click()
        assert not catalog or success in catalog
        expect(page.locator('#adm-toast')).to_have_text(catalog.get(success, success))
        expect(table).to_contain_text('Synthetic neighbor')
        expect(target).to_have_count(0)
        assert attempts == [901, 901]
        page.unroute_all(behavior='wait')

    page.unroute_all(behavior='wait')
    return ['populated users', 'role form and update', 'alert form validation', 'alert submission', 'alert deletion confirmation and result', 'FAQ and media deletion cancel, 404, success']


def exercise_events_and_tips(page, catalog, language):
    origin = f'{urlsplit(base).scheme}://{urlsplit(base).netloc}'
    headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true'}
    events = []
    tips = []
    reject = False
    deny_write = False
    unavailable = True
    reject_tip_refresh = False
    writes = []

    def workflow(route):
        path = urlsplit(route.request.url).path
        method = route.request.method
        is_event = path.startswith('/api/events')
        items = events if is_event else tips
        if method == 'GET':
            if is_event and unavailable:
                return route.fulfill(status=503, headers=headers, json={'message': 'Synthetic outage'})
            if reject_tip_refresh and path == '/api/preparedness/weekly/manage':
                return route.fulfill(status=503, headers=headers, json={'message': 'Offline fixture'})
            return route.fulfill(headers=headers, json={'events' if is_event else 'tips': items})
        if is_event and deny_write:
            return route.fulfill(status=403, headers=headers, json={})
        if reject:
            return route.fulfill(status=400, headers=headers, json={
                'code': 'EVENT_INVALID' if is_event else 'WEEKLY_TIP_INVALID',
                'message': 'Synthetic diagnostic must not be shown'})
        data = route.request.post_data_json if method != 'DELETE' else {}
        writes.append((method, path, data))
        if method == 'POST':
            items.append({'id': 711, **({'status': 'scheduled'} if is_event else {}), **data})
        elif method == 'PATCH':
            items[0].update(data)
        else:
            items.clear()
        payload = {'event': items[0]} if is_event and items else (items[0] if items else {})
        return route.fulfill(headers=headers, json=payload)

    def text(locator, key):
        assert not catalog or key in catalog, key
        expect(locator).to_have_text(catalog.get(key, key))

    def confirm(key, button, accept):
        messages = []

        def handle(dialog):
            assert dialog.type == 'confirm'
            messages.append(dialog.message)
            dialog.accept() if accept else dialog.dismiss()

        page.once('dialog', handle)
        button.click()
        assert not catalog or key in catalog, key
        assert messages == [catalog.get(key, key)]

    page.route(re.compile(r'/api/(?:events|preparedness/weekly)(?:[/?]|$)'), workflow)
    page.goto(base + 'pages/manage-events.html', wait_until='networkidle')
    expect(page.locator('html')).to_have_attribute('dir', 'rtl' if language == 'ar' else 'ltr')
    expect(page.locator('html')).to_have_attribute('data-site-language', language)
    form = page.locator('#events-form')
    expect(form).to_be_visible()
    text(page.locator('#events-upcoming-status'), 'Unable to load upcoming events.')
    unavailable = False
    page.locator('#events-retry').click()
    text(page.locator('#events-upcoming-status'), 'No upcoming events.')
    action = page.locator('#events-action-status')
    form.locator('[name=title]').fill('Synthetic event')
    form.locator('[name=start_datetime]').fill('2099-01-05T12:00')
    form.locator('[name=end_datetime]').fill('2099-01-05T11:00')
    form.locator('[type=submit]').click()
    text(page.locator('#events-form-error'), 'End date and time must be after the start.')
    assert not writes
    form.locator('[name=end_datetime]').fill('2099-01-05T13:00')
    reject = True
    form.locator('[type=submit]').click()
    text(page.locator('#events-form-error'), 'Unable to save the event. Check the dates and refresh to confirm its status.')
    reject = False
    deny_write = True
    form.locator('[type=submit]').click()
    text(page.locator('#events-form-error'), 'Administrator access is required to manage events.')
    assert not writes
    deny_write = False
    with page.expect_response(lambda response: urlsplit(response.url).path == '/api/events'
                              and response.request.method == 'POST') as created:
        form.locator('[type=submit]').click()
    assert created.value.ok, created.value.status
    assert len(events) == 1
    text(action, 'Event created.')
    cards = page.locator('#events-list-container details[data-event-id="711"]')
    card = cards.first
    card.locator('summary').click()
    edit = card.locator('button').first
    edit.click()
    form.locator('[name=title]').fill('Synthetic edited event')
    form.locator('[type=submit]').click()
    text(action, 'Event updated.')
    assert events[0]['title'] == 'Synthetic edited event'
    card = cards.first
    cancel = card.get_by_role('button', name=catalog.get('Cancel event', 'Cancel event'), exact=True)
    if not cancel.is_visible():
        card.locator('summary').click()
    confirm('Cancel this event?', cancel, False)
    assert events[0]['status'] == 'scheduled'
    confirm('Cancel this event?', cancel, True)
    text(action, 'Event cancelled.')
    assert events[0]['status'] == 'cancelled'
    remove = card.get_by_role('button', name=catalog.get('Delete event', 'Delete event'), exact=True)
    if not remove.is_visible():
        card.locator('summary').click()
    confirm('Permanently delete this event?', remove, False)
    assert events[0]['status'] == 'cancelled'
    confirm('Permanently delete this event?', remove, True)
    text(action, 'Event deleted.')
    assert not events

    page.goto(base + 'pages/dashboard.html', wait_until='networkidle')
    expect(page.locator('html')).to_have_attribute('dir', 'rtl' if language == 'ar' else 'ltr')
    expect(page.locator('html')).to_have_attribute('data-site-language', language)
    weekly = page.locator('.community-tools section').filter(
        has=page.get_by_role('heading', name=catalog.get('Manage weekly preparedness tips', 'Manage weekly preparedness tips')))
    weekly.get_by_role('button', name=catalog.get('Create weekly tip', 'Create weekly tip')).click()
    form = weekly.locator('form')
    form.locator('[name=title]').fill('Synthetic weekly title')
    form.locator('[name=body]').fill('Synthetic weekly body')
    form.locator('[name=week_start]').fill('2099-01-05')
    reject = True
    form.locator('[type=submit]').click()
    text(weekly.get_by_role('status').last, 'Check the tip fields, publication week, and source link.')
    reject = False
    form.locator('[type=submit]').click()
    text(weekly.get_by_role('status').last, 'Saved.')
    assert not tips[0]['published']
    weekly.get_by_role('button', name=catalog.get('Edit weekly tip', 'Edit weekly tip')).click()
    form.locator('[name=published]').select_option('published')
    form.locator('[name=ar-title]').fill('عنوان تجريبي')
    form.locator('[name=ar-body]').fill('نص تجريبي')
    form.locator('[type=submit]').click()
    text(weekly.get_by_role('status').last, 'Saved.')
    assert tips[0]['published'] and tips[0]['translations']['ar']['title'] == 'عنوان تجريبي'
    reject_tip_refresh = True
    form.locator('[name=title]').fill('Synthetic saved before refresh failed')
    form.locator('[type=submit]').click()
    notice = 'Saved. Reload to refresh the weekly tip list.'
    text(weekly.get_by_role('status').filter(has_text=catalog.get(notice, notice)), notice)
    assert tips[0]['title'] == 'Synthetic saved before refresh failed'
    page.unroute_all(behavior='wait')
    return ['event read failure and retry', 'event permission denied', 'event invalid dates', 'event API rejection', 'event create', 'event update',
            'event cancel dismissed and accepted', 'event delete', 'weekly tip API rejection',
            'weekly draft create', 'weekly tip publish and update translations', 'weekly saved with list refresh failure']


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
                bold = 'Bold (Cmd/Ctrl-B)'
                expect(page.locator('.ab-tool[data-wrap^="<strong>"]')).to_have_attribute('title', catalog.get(bold, bold))
                expect(page.locator('.ab-tool[data-wrap^="<strong>"]')).to_have_attribute('aria-label', catalog.get(bold, bold))
                link_prompts = []

                def stop_link(dialog):
                    assert dialog.type == 'prompt'
                    link_prompts.append(dialog.message)
                    dialog.dismiss()

                page.once('dialog', stop_link)
                page.locator('.ab-tool[data-action=link]').click()
                prompt = 'Link URL (https://…)'
                assert link_prompts == [catalog.get(prompt, prompt)]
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
                interactions = ['toolbar title and accessible name', 'link prompt', 'form validation', 'save synthetic draft', 'offline upload', 'update draft', 'rejected write', 'confirm deletion', 'delete draft']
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
                row.get_by_role('button').click()
                expect(row.locator('.av-detail')).to_be_visible()
                failed_route = '**/api/volunteer/interests?*'
                page.route(failed_route, lambda route: route.fulfill(status=503, json={},
                    headers={'Access-Control-Allow-Origin': f'{urlsplit(base).scheme}://{urlsplit(base).netloc}',
                             'Access-Control-Allow-Credentials': 'true'}))
                page.locator('#av-refresh').click()
                label = 'Could not load volunteer submissions. Try again.'
                expect(page.locator('#av-load-error')).to_have_text(catalog.get(label, label))
                expect(page.locator('#av-load-error')).to_be_visible()
                page.unroute_all(behavior='wait')
                expect(row.locator('.av-detail')).to_be_visible()
                page.locator('#av-refresh').click()
                expect(page.locator('#av-load-error')).to_be_hidden()
                expect(row.locator('.av-detail')).to_be_visible()
                search.fill(name + ' no results')
                expect(page.locator('.av-empty h3')).to_have_text(catalog.get('No matching submissions', 'No matching submissions'))
                interactions = ['search', 'populated', 'expand', 'validation dialog', 'persist note',
                                'status update', 'role filter', 'empty', 'expanded API failure and retry']
            fallbacks = page.locator('main [data-source-language=en]:visible').evaluate_all(
                r'nodes => [...new Set(nodes.map(n => n.textContent.trim().replace(/\s+/g, " ")))].filter(Boolean)')
            results.append({'language': language, 'route': tool, 'interactions': interactions, 'fallbacks': fallbacks})
        if args.editor_fixtures:
            results.append({'language': language, 'route': 'admin',
                            'interactions': exercise_admin_hub(page, catalog), 'fallbacks': []})
            results.append({'language': language, 'route': 'events-and-weekly',
                            'interactions': exercise_events_and_tips(page, catalog, language), 'fallbacks': []})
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
        if args.editor_fixtures:
            context = browser.new_context()
            account = accounts['coordinator']
            configure(context, account, language)
            page = context.new_page()
            neighborhood = account['user']['neighborhood_id']
            assert neighborhood is not None
            shifts = [
                {'id': 901, 'title': 'Synthetic assigned shift', 'description': '',
                 'neighborhood_id': neighborhood, 'starts_at': '2099-01-05T18:00:00Z',
                 'claimed_count': 0, 'capacity': 3, 'closed': False},
                {'id': 902, 'title': 'Synthetic other shift', 'description': '',
                 'neighborhood_id': neighborhood + 1, 'starts_at': '2099-01-05T18:00:00Z',
                 'claimed_count': 0, 'capacity': 3, 'closed': False},
            ]
            origin = f'{urlsplit(base).scheme}://{urlsplit(base).netloc}'
            headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true'}

            def coordinator_tasks(route):
                if route.request.method == 'PATCH':
                    assert urlsplit(route.request.url).path.endswith('/901')
                    shifts[0].update(route.request.post_data_json)
                return route.fulfill(headers=headers, json={'tasks': shifts})

            page.route(re.compile(r'/api/volunteer/tasks(?:[/?]|$)'), coordinator_tasks)
            page.goto(base + 'pages/volunteer.html', wait_until='networkidle')
            eligible = page.locator('.community-tools article').filter(has_text='Synthetic assigned shift')
            ineligible = page.locator('.community-tools article').filter(has_text='Synthetic other shift')
            close = 'Close shift'
            reopen = 'Reopen shift'
            assert not catalog or {close, reopen} <= catalog.keys()
            expect(ineligible).to_be_visible()
            expect(ineligible.get_by_role('button', name=catalog.get(close, close), exact=True)).to_have_count(0)
            eligible.get_by_role('button', name=catalog.get(close, close), exact=True).click()
            expect(eligible.get_by_role('button', name=catalog.get(reopen, reopen), exact=True)).to_be_visible()
            assert shifts[0]['closed'] and not shifts[1]['closed']
            page.goto(base + 'pages/dashboard.html', wait_until='networkidle')
            expect(page.get_by_role('heading', name=catalog.get('Manage weekly preparedness tips',
                'Manage weekly preparedness tips'), exact=True)).to_have_count(0)
            results.append({'language': language, 'route': 'coordinator-dashboard', 'fallbacks': [],
                            'interactions': ['assigned shift close', 'other shift control absent', 'weekly admin hidden']})
            page.unroute_all(behavior='wait')
            context.unroute_all(behavior='wait')
            context.close()
        args.output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n')
        print(f'PASS {language}: {len(tools)} dedicated routes and applicable interactions', flush=True)
