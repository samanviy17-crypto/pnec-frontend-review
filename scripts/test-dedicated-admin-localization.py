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
locales = ('en', 'es', 'hi', 'ko', 'ar', 'zh')
parser.add_argument('--language', choices=locales, action='append', help='Run selected locales during fixture development.')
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
    health_status = 200
    restore_allowed = False
    history_status = 200
    diff_variant = {}
    restores = []
    publishes = []
    revision = '<p>Synthetic historical content</p>'
    fail_publish = True
    origin = f'{urlsplit(base).scheme}://{urlsplit(base).netloc}'
    headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true'}

    def offline_provider(route):
        operation = urlsplit(route.request.url).path.rsplit('/', 1)[-1]
        if operation == 'health' and health_status != 200:
            if health_status == 0:
                return route.abort()
            return route.fulfill(status=health_status, headers=headers, json={'message': 'private fixture detail'})
        if operation == 'history' and history_status != 200:
            return route.fulfill(status=history_status, headers=headers,
                                 json={'error': 'GROQ_TIMEOUT', 'detail': 'Synthetic provider diagnostic'})
        if operation == 'rollback' and route.request.method == 'POST':
            restores.append(route.request.post_data_json)
            return route.fulfill(status=200 if restore_allowed else 503, headers=headers,
                                 json={'ok': restore_allowed, 'commit_sha': 'restored'})
        if operation == 'file' and route.request.method == 'POST':
            publishes.append(route.request.post_data_json)
            return route.fulfill(status=409 if fail_publish else 200, headers=headers, json={
                'ok': not fail_publish, 'content_sha': 'new-synthetic-sha', 'commit_sha': 'fixture',
            })
        payloads = {
            'file-at': {'ok': True, 'content': revision},
            'health': {'auth': {'ok': True}, 'github': {'ok': connected, 'full_name': 'synthetic/site'},
                       'groq': {'ok': False}},
            'file': {'ok': True, 'content': original, 'sha': 'offline-fixture'},
            'history': {'ok': True, 'items': [{'short_sha': 'fixture', 'sha': 'fixture',
                                               'message': 'Synthetic history entry'}]},
            'diff': {'ok': True, 'path': 'fixture.html', 'lines_added': 1, 'lines_removed': 0,
                     'diff': '+Synthetic editor draft', **diff_variant},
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
    path = item.get_attribute('data-path')
    label = item.locator('.ae-page-item-text').inner_text()
    draft = '<p>Synthetic stored draft</p>'
    draft_key = 'pnec_editor_draft:' + path
    load_prompt = catalog.get('admin.editor.loadDraft', 'You have a draft for “{page}”. Load it instead of the GitHub version?')
    reload_prompt = catalog.get('admin.editor.reloadDiscard', 'Reloading from GitHub will discard your unsaved changes. Continue?')

    def confirm_action(button, accepted):
        observed = []
        def resolve(dialog):
            observed.append(dialog.message)
            dialog.accept() if accepted else dialog.dismiss()
        page.on('dialog', resolve)
        button.click()
        return observed, resolve

    for accept in (False, True):
        page.evaluate('([key, value]) => localStorage.setItem(key, value)', [draft_key, draft])
        dialogs, listener = confirm_action(item, accept)
        expect(page.locator('#ae-source')).to_have_value(draft if accept else original)
        page.remove_listener('dialog', listener)
        assert dialogs == [load_prompt.replace('{page}', label)]
    for accept in (False, True):
        dialogs, listener = confirm_action(page.locator('#ae-reload'), accept)
        expect(page.locator('#ae-source')).to_have_value(original if accept else draft)
        page.remove_listener('dialog', listener)
        assert dialogs == [reload_prompt]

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
    def compare():
        page.locator('.ae-editor-tab[data-tab="source"]').click()
        page.locator('.ae-editor-tab[data-tab="diff"]').click()

    diff_summary = page.locator('#ae-diff-summary')
    diff_variant = {'identical': True}
    compare()
    expect(diff_summary).to_have_text(localized('Editor matches GitHub. Nothing to publish.'))
    diff_variant = {'new_file': True}
    compare()
    summary = catalog.get('admin.editor.diffNew', 'New file: {path} · {count} lines')
    expect(diff_summary).to_have_text(summary.replace('{path}', 'fixture.html').replace('{count}', '1'))
    diff_variant = {}
    page.locator('.ae-editor-tab[data-tab="source"]').click()
    page.locator('#ae-source').fill('x' * 500_001)
    page.locator('.ae-editor-tab[data-tab="diff"]').click()
    summary = catalog.get('admin.editor.diffTooLarge',
                          'The file ({size}) is too large to compare. Review its source before publishing.')
    expect(diff_summary).to_have_text(summary.replace('{size}', '488 KB'))
    page.locator('.ae-editor-tab[data-tab="source"]').click()
    page.locator('#ae-source').fill('<p>Synthetic editor draft</p>')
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
    samples = '<div><span></div>' + ''.join(f'</x-{n}>' for n in range(6))
    page.locator('#ae-source').fill(samples)
    lint.clear()
    page.once('dialog', cancel_lint)
    page.locator('#ae-publish').click()
    implicit = catalog.get('admin.editor.lintImplicit', '{close} on line {line} implicitly closes {open} from line {start}.')
    stray = catalog.get('admin.editor.lintStray', 'The closing tag {tag} on line {line} has no matching opening tag.')
    more = catalog.get('admin.editor.lintMore', 'More warnings: {count}')
    lines = [implicit.replace('{close}', '</div>').replace('{line}', '1').replace('{open}', '<span>').replace('{start}', '1')]
    lines.extend(stray.replace('{tag}', f'</x-{n}>').replace('{line}', '1') for n in range(4))
    lines.append(more.replace('{count}', '2'))
    assert lint == [confirmation.replace('{warnings}', '• ' + '\n• '.join(lines))]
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
    page.locator('#ae-source').fill('<p>Synthetic unsaved preview edit</p>')
    page.locator('.ae-editor-tab[data-tab="history"]').click()
    preview_button = page.locator('.ae-history-row [data-action="preview"]')
    key = 'Loading this revision will replace your unsaved changes. Continue?'
    for accept in (False, True):
        dialogs, listener = confirm_action(preview_button, accept)
        expect(page.locator('#ae-source')).to_have_value(revision if accept else '<p>Synthetic unsaved preview edit</p>')
        page.remove_listener('dialog', listener)
        assert dialogs == [catalog.get('admin.editor.previewDiscard', key)]
    key = catalog.get('admin.editor.revisionLoaded', 'Loaded commit {commit}. Review it before publishing, or reload to abandon it.')
    expect(page.locator('#ae-toast')).to_have_text(key.replace('{commit}', 'fixture'))
    page.locator('#ae-publish').click()
    publish = page.locator('#ae-pub-confirm')
    expect(publish).to_be_enabled()
    summary = catalog.get('admin.editor.diffSummary', 'Editing {page} · +{added} / −{removed} lines')
    expect(page.locator('#ae-pub-summary')).to_have_text(summary.replace('{page}', label).replace('{added}', '1').replace('{removed}', '0'))
    publish.click()
    conflict = catalog.get('admin.editor.conflict', 'The file changed on GitHub. Reload it and reapply your edits.')
    expect(page.locator('#ae-toast')).to_have_text(conflict)
    expect(page.locator('#ae-source')).to_have_value(revision)
    fail_publish = False
    publish.click()
    expect(page.locator('#ae-publish-dlg')).to_be_hidden()
    expect(page.locator('#ae-toast')).to_contain_text(catalog.get('admin.editor.published', 'Published. The site will rebuild in a few minutes.'))
    assert len(publishes) == 2
    assert all(body['content'] == revision and body['expected_sha'] == 'offline-fixture' for body in publishes)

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
    ai_status = 502

    def ai_provider(route):
        assert route.request.method == 'POST'
        assert route.request.post_data_json['description'] == 'Synthetic editor request'
        if ai_code == 'OFFLINE':
            return route.abort()
        if ai_code == 'MALFORMED':
            return route.fulfill(headers=headers, body='<html>offline fixture</html>')
        if ai_code:
            return route.fulfill(status=ai_status, headers=headers, json={'error': ai_code, 'detail': 'private fixture diagnostic'})
        return route.fulfill(headers=headers, json={
            'ok': True, 'prompt': 'Synthetic generated prompt', 'target_ai': 'claude',
            'target_ai_label': 'Claude', 'page_path': 'pages/checklist.html', 'page_bytes': 1024,
        })

    page.route('**/api/admin/ai/prompt-engineer', ai_provider)
    title_label = page.locator('#ae-editor-title').inner_text()
    page.locator('#ae-ai-open').click()
    page.locator('#ae-ai-path').fill('pages/checklist.html')
    page.locator('#ae-ai-description').fill('Synthetic editor request')
    generate = page.locator('#ae-ai-generate')
    toast = page.locator('#ae-toast')
    expect(page.locator('html')).to_have_attribute('dir', 'rtl' if page.locator('html').get_attribute('lang') == 'ar' else 'ltr')
    page.evaluate('''() => {
        const original = window.fetch;
        window.fetch = (url, options) => {
            if (!String(url).endsWith('/api/admin/ai/prompt-engineer')) return original(url, options);
            window.fetch = original;
            return new Promise((resolve, reject) => {
                options.signal.addEventListener('abort', () => {
                    document.body.dataset.fixtureAborted = 'true';
                    reject(new DOMException('Fixture canceled', 'AbortError'));
                }, {once: true});
            });
        };
    }''')
    generate.click()
    expect(page.locator('#ae-ai-thinking')).to_have_attribute('aria-hidden', 'false')
    expect(generate).to_be_disabled()
    page.locator('#ae-ai-cancel-gen').click()
    expect(page.locator('body')).to_have_attribute('data-fixture-aborted', 'true')
    expect(toast).to_have_text(catalog.get('admin.ai.cancelled', 'Cancelled.'))
    expect(page.locator('#ae-ai-thinking')).to_have_attribute('aria-hidden', 'true')
    expect(generate).to_be_enabled()
    for ai_code, ai_status, key, english in (
        ('PAGE_NOT_FOUND', 404, 'admin.editor.repositoryFileMissing', 'File not found in the repository. Check its path or refresh the list.'),
        ('CONFLICT', 409, 'admin.editor.conflict', 'The file changed on GitHub. Reload it and reapply your edits.'),
        ('FORBIDDEN', 403, 'Administrator session expired — sign in again.', None),
        ('GROQ_TIMEOUT', 504, 'admin.editor.providerTimeout', 'The service took too long to respond. Try again.'),
        ('GROQ_AUTH', 502, 'admin.editor.aiUnavailable', 'AI is unavailable. Contact a site administrator.'),
        ('GROQ_NOT_CONFIGURED', 503, 'admin.editor.aiUnavailable', 'AI is unavailable. Contact a site administrator.'),
        ('GITHUB_ERROR', 502, 'GitHub is unavailable. Contact a site administrator.', None),
        ('INVALID_PATH', 400, 'admin.editor.invalidPath', 'Enter a repository-relative path such as pages/about.html.'),
        ('INVALID_DESCRIPTION', 400, 'admin.editor.invalidDescription', 'Enter a description of up to 4,000 characters.'),
        ('UNKNOWN', 502, 'admin.editor.providerRetry', 'The editor service could not complete the request. Try again.'),
        ('OFFLINE', 0, 'Could not reach the PNEC API.', None),
        ('MALFORMED', 200, 'Could not reach the PNEC API.', None),
    ):
        assert not catalog or key in catalog
        with page.expect_request('**/api/admin/ai/prompt-engineer'):
            generate.click()
        expect(toast).to_have_text(catalog.get(key, english or key))
        expect(generate).to_be_enabled()
        expect(page.locator('#ae-ai-thinking')).to_have_attribute('aria-hidden', 'true')
    ai_code = None
    generate.click()
    expect(page.locator('#ae-ai-output')).to_have_value('Synthetic generated prompt')
    page.evaluate('''() => {
        Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {
            writeText: () => Promise.reject(new Error('offline fixture'))
        }});
        document.execCommand = () => false;
    }''')
    page.locator('#ae-ai-copy').click()
    expect(toast).to_have_text(catalog.get('admin.ai.copyFailed', 'Could not copy. Select the prompt and use Cmd/Ctrl+C.'))
    page.evaluate('''() => Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {
        writeText: (text) => {document.body.dataset.fixtureClipboard = text; return Promise.resolve();}
    }})''')
    page.locator('#ae-ai-copy').click()
    expect(toast).to_have_text(catalog.get('admin.ai.promptCopied', 'Prompt copied. Paste it into the AI tab.'))
    expect(page.locator('body')).to_have_attribute('data-fixture-clipboard', 'Synthetic generated prompt')
    prompt_result = catalog.get('admin.ai.result', 'Prompt for {provider}')
    expect(page.locator('#ae-ai-result-title')).to_have_text(prompt_result.replace('{provider}', 'Claude'))
    stale = catalog.get('admin.ai.staleTarget', 'This prompt is for {previous}. Generate it again for {selected}.')
    page.locator('[data-target-card=gemini]').click()
    expect(page.locator('#ae-ai-stale-hint-text')).to_have_text(stale.replace('{previous}', 'Claude').replace('{selected}', 'Gemini'))
    page.locator('[data-target-card=claude]').click()
    expect(page.locator('#ae-ai-stale-hint')).to_be_hidden()
    step = 'Open the AI in a new tab and copy the prompt.'
    assert not catalog or step in catalog
    expect(page.locator('#ae-ai-steps li')).to_have_count(5)
    expect(page.locator('#ae-ai-steps li').first).to_have_text(catalog.get(step, step))
    page.locator('#ae-ai-paste-details summary').click()
    paste = page.locator('#ae-ai-paste-input')
    page.locator('#ae-ai-paste-preview').click()
    expect(toast).to_have_text(localized('Paste the AI response first.'))
    paste.fill('```html\n```')
    page.locator('#ae-ai-paste-preview').click()
    expect(toast).to_have_text(catalog.get('admin.ai.emptyPaste', 'The response contains no usable content.'))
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
    page.locator('#ae-ai-open').click()
    history = page.locator('#ae-ai-history-details')
    history.locator('summary').click()
    history_item = history.get_by_role('button', name=re.compile('Synthetic editor request'))
    reuse = catalog.get('admin.ai.historyReuse', 'Reuse prompt for {path} with {provider}. Description: {description}')
    expect(history_item).to_have_attribute('aria-label', reuse.replace('{path}', 'pages/checklist.html').replace('{provider}', 'Claude').replace('{description}', 'Synthetic editor request'))
    history_item.press('Enter')
    key = catalog.get('admin.ai.historyLoaded', 'Loaded the request from history. Edit it to generate a new prompt.')
    expect(page.locator('#ae-toast')).to_have_text(key)
    history.locator('summary').click()
    clear_history = page.locator('#ae-ai-history-clear')
    for accept in (False, True):
        dialogs, listener = confirm_action(clear_history, accept)
        page.remove_listener('dialog', listener)
        key = 'Clear recent prompts from this browser?'
        assert dialogs == [catalog.get(key, key)]
        if accept:
            expect(history).to_be_hidden()
        else:
            expect(history).to_be_visible()
    ai_code = 'GROQ_RATE_LIMITED'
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
    for health_status, key, message in (
        (404, 'admin.editor.apiMissing', 'The editor API is unavailable. Contact a site administrator.'),
        (401, 'Administrator login required. Sign in with your account and retry.', None),
        (403, 'Administrator login required. Sign in with your account and retry.', None),
        (503, 'admin.editor.providerRetry', 'The editor service could not complete the request. Try again.'),
        (0, 'Could not reach the PNEC API.', None),
    ):
        page.reload(wait_until='networkidle')
        page.locator('#ae-auth-submit').click()
        expect(page.locator('#ae-auth-error.is-visible')).to_have_text(catalog.get(key, message or key))
    health_status = 200
    connected = True
    page.reload(wait_until='networkidle')
    expect(sidebar.first).to_be_visible()
    return ['source filtering', 'stored draft confirmation', 'reload confirmation', 'revision preview confirmation', 'offline publish conflict and retry', 'draft edit', 'switch discard confirmation', 'diff changed, identical, new, and oversized', 'populated history', 'restore confirmation cancel', 'restore failure', 'restore success', 'confirmation cancel', 'publish lint confirmation', 'provider timeout feedback', 'AI cancellation, provider failures, recovery, result and rate-limit cooldown', 'AI history reuse and clear confirmation', 'localized clipboard failure and recovery', 'upload validation, provider rejection and success', 'paste full, partial, warning dismissal and application', 'provider unavailable', 'health startup denied, missing, unavailable and recovered']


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

            drag = catalog.get('Drag to reorder', 'Drag to reorder')
            expect(row.locator('.an-handle')).to_have_attribute('title', drag)
            expect(row.locator('.an-handle')).to_have_attribute('aria-label', drag)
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
            marker.dispatch_event('pointerdown', {'clientX': x, 'clientY': y})
            page.locator('body').dispatch_event('pointermove', {'clientX': x, 'clientY': -100})
            page.locator('body').dispatch_event('pointerup')
            expect(marker).to_have_class(re.compile('is-warning'))
            count = page.evaluate('new Intl.NumberFormat(document.documentElement.lang).format(1)')
            warning = catalog.get('admin.hotspots.outside', 'Markers outside the map: {count}')
            expect(page.locator('#amh-warn-count')).to_contain_text(warning.replace('{count}', count))
        page.locator(f'#{prefix}-save').click()
        failed = 'Save failed'
        expect(page.locator(f'#{prefix}-toast')).to_have_text(catalog.get(failed, failed))
        assert len(writes) == 1
        if is_nav:
            assert 'Synthetic third' in writes[0]['content']
        else:
            assert json.loads(writes[0]['content'])['neighborhoods'][0]['y'] == 0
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
            page.once('dialog', lambda dialog: dialog.accept())
            page.locator('.an-item .is-danger').first.click()
            expect(page.locator('.an-item')).to_have_count(1)
            expect(page.locator('#title-0')).to_have_value('Synthetic second')
            extra = ['remove confirmation dismissed and accepted', 'write conflict and reload']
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
        marker = page.locator('#ama-stage circle[data-id]').first
        bounds = marker.bounding_box()
        assert bounds
        original_x = marker.get_attribute('cx')
        marker.dispatch_event('pointerdown', {'clientX': bounds['x'], 'clientY': bounds['y']})
        page.locator('body').dispatch_event('pointermove', {'clientX': bounds['x'] + 50, 'clientY': bounds['y'] + 30})
        page.locator('body').dispatch_event('pointerup')
        expect(marker).not_to_have_attribute('cx', original_x)
        with page.expect_download() as export:
            page.locator('#ama-export').click()
        assert json.loads(Path(export.value.path()).read_text())['neighborhoods']
        expect(page.locator('#ama-toast')).to_contain_text('poway-neighborhoods.json')
        confirmation = 'Reset all alignments to the loaded baseline? Your current changes will be lost.'
        dialogs = []

        def accept_reset(dialog):
            dialogs.append(dialog.message)
            dialog.accept()

        def dismiss_reset(dialog):
            dialogs.append(dialog.message)
            dialog.dismiss()

        page.once('dialog', dismiss_reset)
        page.locator('#ama-reset').click()
        assert dialogs == [catalog.get(confirmation, confirmation)]
        expect(marker).not_to_have_attribute('cx', original_x)
        dialogs.clear()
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
        page.evaluate('''() => {
            const {id} = JSON.parse(localStorage.getItem('pnec_user'));
            const timestamp = Date.now();
            localStorage.setItem('pnec_bot_v1:' + id, JSON.stringify({version: 1, conversations: [{
                updatedAt: timestamp, messages: [
                    {role: 'user', content: 'Wildfire fixture', timestamp},
                    {role: 'assistant', content: 'Synthetic feedback', timestamp, feedback: 'down'}
                ]
            }]}));
        }''')
        page.locator('#aa-refresh').dispatch_event('click')
        expect(page.locator('.aa-source-pill')).to_have_text(catalog.get('Local (this browser only)', 'Local (this browser only)'))
        expect(page.locator('.aa-bar-label')).to_have_text(catalog.get('Wildfire prep', 'Wildfire prep'))
        expect(page.locator('.aa-recent')).to_contain_text('Synthetic feedback')
        page.evaluate('''() => localStorage.removeItem('pnec_bot_v1:' + JSON.parse(localStorage.getItem('pnec_user')).id)''')
        page.locator('#aa-refresh').dispatch_event('click')
        empty = 'No data yet'
        expect(page.locator('.aa-empty h3')).to_have_text(catalog.get(empty, empty))
        return ['populated charts', 'local export', 'refresh', 'provider failure with populated local and empty fallback']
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
        label = catalog.get('Locked accounts', 'Locked accounts')
        lockout = page.locator('.as-tile').filter(has_text=label)
        expect(lockout.locator('.as-tile-value')).to_have_text('1')
        note = 'Auto-unlock after 15 min'
        expect(lockout.locator('.as-tile-foot')).to_have_text(catalog.get(note, note))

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
    deny_role = True
    deny_deactivation = True
    deactivations = []
    deny_toggle = True
    def role_api(route):
        if route.request.method == 'PATCH':
            if route.request.url.endswith('/910/deactivate'):
                deactivations.append(910)
                if deny_deactivation:
                    return route.fulfill(status=403, headers=headers, json={'message': 'private fixture detail'})
                fixture_user['is_active'] = False
                return route.fulfill(headers=headers, json={'user': fixture_user})
            assert route.request.url.endswith('/910/role')
            if deny_role:
                return route.fulfill(status=403, headers=headers, json={'message': 'private fixture detail'})
            fixture_user['role'] = route.request.post_data_json['role']
            return route.fulfill(headers=headers, json={'user': fixture_user})
        return route.fulfill(headers=headers, json={'users': [fixture_user]})
    alerts = []

    def announcement_api(route):
        method = route.request.method
        if method == 'POST':
            alerts.append({'id': 901, **route.request.post_data_json})
            return route.fulfill(status=201, headers=headers, json={'announcement': alerts[0]})
        if method == 'PATCH':
            assert route.request.url.endswith('/901')
            data = route.request.post_data_json
            if set(data) == {'is_active'} and deny_toggle:
                return route.fulfill(status=403, headers=headers, json={'message': 'private fixture detail'})
            alerts[0].update(data)
            return route.fulfill(headers=headers, json={'announcement': alerts[0]})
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
    key = 'You do not have permission to do this.'
    expect(page.locator('#adm-toast')).to_have_text(catalog.get(key, key))
    expect(page.locator('#user-role-modal')).to_be_visible()
    assert fixture_user['role'] == 'resident'
    deny_role = False
    page.locator('#user-role-modal button').last.click()
    expected = 'Role updated.'
    expect(page.locator('#adm-toast')).to_have_text(catalog.get(expected, expected))
    assert fixture_user['role'] == 'coordinator'

    def confirmation_click(button, message, accept):
        dialogs = []
        def handle(dialog):
            assert dialog.type == 'confirm'
            dialogs.append(dialog.message)
            dialog.accept() if accept else dialog.dismiss()
        page.once('dialog', handle)
        button.click()
        assert not catalog or message in catalog
        assert dialogs == [catalog.get(message, message)]

    deactivate = page.locator('#users-tbody .btn-danger')
    question = 'Deactivate this user? They will no longer be able to log in.'
    confirmation_click(deactivate, question, False)
    assert fixture_user['is_active'] and not deactivations
    confirmation_click(deactivate, question, True)
    expect(page.locator('#adm-toast')).to_have_text(catalog.get(key, key))
    assert fixture_user['is_active']
    deny_deactivation = False
    confirmation_click(deactivate, question, True)
    key = 'User deactivated.'
    assert not catalog or key in catalog
    expect(page.locator('#adm-toast')).to_have_text(catalog.get(key, key))
    expect(deactivate).to_have_count(0)
    assert not fixture_user['is_active'] and deactivations == [910, 910]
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
    page.locator('#alerts-tbody button[onclick^="admEditAlert"]').click()
    expect(page.locator('#alert-modal-title')).to_have_text(catalog.get('Edit Alert', 'Edit Alert'))
    page.locator('#alert-message').fill('Edited synthetic alert')
    page.locator('#alert-save-btn').click()
    expect(page.locator('#adm-toast')).to_have_text(catalog.get('Alert updated.', 'Alert updated.'))
    assert alerts[0]['message'] == 'Edited synthetic alert'
    toggle = page.locator('#alerts-tbody button[onclick^="admToggleAlert"]')
    initial_active = alerts[0]['is_active']
    toggle.click()
    permission = 'You do not have permission to do this.'
    expect(page.locator('#adm-toast')).to_have_text(catalog.get(permission, permission))
    assert alerts[0]['is_active'] == initial_active
    deny_toggle = False
    for state in (not initial_active, initial_active):
        action = 'Activate' if state else 'Deactivate'
        expect(toggle).to_have_text(catalog.get(action, action))
        toggle.click()
        key = 'Alert activated.' if state else 'Alert deactivated.'
        assert not catalog or key in catalog
        expect(page.locator('#adm-toast')).to_have_text(catalog.get(key, key))
        assert alerts[0]['is_active'] == state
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
    legacy_events = []
    event_denied = True

    def legacy_events_api(route):
        method = route.request.method
        if method != 'GET' and event_denied:
            return route.fulfill(status=403, headers=headers, json={'message': 'private fixture detail'})
        if method == 'POST':
            legacy_events.append({'id': 901, **route.request.post_data_json})
        elif method == 'PATCH':
            assert route.request.url.endswith('/901')
            legacy_events[0].update(route.request.post_data_json)
        elif method == 'DELETE':
            assert route.request.url.endswith('/901')
            legacy_events.clear()
            return route.fulfill(status=204, headers=headers)
        return route.fulfill(headers=headers, json={'events': legacy_events})

    page.route(re.compile(r'/api/events(?:[/?]|$)'), legacy_events_api)
    page.locator('[data-tab="events"]').click()
    page.locator('#adm-new-event-btn').click()
    expect(page.locator('#event-modal-title')).to_have_text(catalog.get('New Event', 'New Event'))
    submit = page.locator('#event-save-btn')
    for message, field, value in (
        ('Title is required.', '#event-title', 'Legacy synthetic event'),
        ('Date is required.', '#event-date', '2099-05-05T12:30'),
    ):
        submit.click()
        expect(page.locator('#adm-toast')).to_have_text(catalog.get(message, message))
        page.locator(field).fill(value)
    submit.click()
    key = 'You do not have permission to do this.'
    expect(page.locator('#adm-toast')).to_have_text(catalog.get(key, key))
    expect(page.locator('#event-title')).to_have_value('Legacy synthetic event')
    assert not legacy_events
    event_denied = False
    submit.click()
    expect(page.locator('#adm-toast')).to_have_text(catalog.get('Event created!', 'Event created!'))
    assert legacy_events[0]['title'] == 'Legacy synthetic event'
    page.locator('#events-tbody button[onclick^="admEditEvent"]').click()
    expect(page.locator('#event-modal-title')).to_have_text(catalog.get('Edit Event', 'Edit Event'))
    page.locator('#event-title').fill('Updated legacy event')
    submit.click()
    expect(page.locator('#adm-toast')).to_have_text(catalog.get('Event updated.', 'Event updated.'))
    assert legacy_events[0]['title'] == 'Updated legacy event'
    page.once('dialog', lambda dialog: dialog.dismiss())
    page.locator('#events-tbody .btn-danger').click()
    assert len(legacy_events) == 1
    dialogs.clear()
    page.once('dialog', confirm_delete)
    page.locator('#events-tbody .btn-danger').click()
    key = 'Delete this event? This cannot be undone.'
    assert dialogs == [catalog.get(key, key)]
    expect(page.locator('#adm-toast')).to_have_text(catalog.get('Event deleted.', 'Event deleted.'))
    assert not legacy_events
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
    return ['populated users', 'role form and update', 'user deactivation cancellation, denial and success', 'alert form validation', 'alert submission and update', 'alert activation and deactivation denial and recovery', 'legacy events validation, permission denial, create, edit and delete', 'alert deletion confirmation and result', 'FAQ and media deletion cancel, 404, success']


def exercise_settings_and_blog(page, catalog, language):
    origin = f'{urlsplit(base).scheme}://{urlsplit(base).netloc}'
    headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true'}
    toast = page.locator('#adm-toast')
    forbidden = 'You do not have permission to do this.'
    invalid = 'Please check your information and try again.'
    unavailable = 'The PNEC backend is unavailable or returned a server error. Please retry shortly.'
    load_error = 'Could not load this tool. Reload to try again.'

    def copy(key, english=None):
        return catalog[key] if catalog else english or key

    def notice(message):
        expect(toast).to_have_text(copy(message))

    # Use the backend's entire metadata roster, supplying only synthetic setting values.
    response = page.request.get(api + '/api/site-config')
    assert response.ok
    metadata = response.json()['meta']
    assert metadata
    settings = {key: {'key': key, **entry, 'value': f'Synthetic {key}'} for key, entry in metadata.items()}
    unrelated = settings['brand_tagline']['value']
    pending_status = 403
    settings_writes = []

    def settings_api(route):
        if route.request.method == 'PATCH':
            assert urlsplit(route.request.url).path.endswith('/brand_name')
            payload = route.request.post_data_json
            settings_writes.append(payload)
            if pending_status != 200:
                return route.fulfill(status=pending_status, headers=headers, json={'detail': 'private fixture detail'})
            settings['brand_name'].update(payload)
        return route.fulfill(headers=headers, json={'entries': list(settings.values())})

    page.route('**/api/site-config**', settings_api)
    page.goto(base + 'pages/admin.html', wait_until='networkidle')
    expect(page.locator('html')).to_have_attribute('dir', 'rtl' if language == 'ar' else 'ltr')
    expect(page.locator('#tab-overview h2')).to_have_text(copy('Dashboard Overview'))
    expect(page.locator('[data-tab="users"]')).to_have_accessible_name(copy('Users'))
    expect(page.locator('[data-tab="blog"]')).to_have_accessible_name(copy('Blog'))
    page.locator('[data-tab="settings"]').click()
    panels = page.locator('#adm-settings-panels')
    expect(panels.locator('.adm-config-row')).to_have_count(len(metadata))
    for key, fields in metadata.items():
        label = copy(f'admin.config.{key}.label', fields['label'])
        description = copy(f'admin.config.{key}.description', fields['description'])
        row = panels.locator(f'#cfg-row-{key}')
        expect(row.get_by_role('textbox')).to_have_accessible_name(label)
        expect(row.get_by_role('textbox')).to_have_accessible_description(description)
        expect(row.get_by_role('textbox')).to_have_value(f'Synthetic {key}')
    expect(panels.locator('[data-source-language]')).to_have_count(0)

    brand = panels.locator('#cfg-row-brand_name')
    entry = brand.get_by_role('textbox')
    save = brand.get_by_role('button', name=copy('Save'), exact=True)
    original = settings['brand_name']['value']
    entry.fill('Unsaved setting')
    page.locator('[data-tab="overview"]').click()
    assert not settings_writes and settings['brand_name']['value'] == original
    page.locator('[data-tab="settings"]').click()
    for pending_status, message in ((403, forbidden), (400, invalid), (503, unavailable), (200, 'Setting saved.')):
        entry.fill('Synthetic change')
        save.click()
        notice(message)
        expect(entry).to_have_value('Synthetic change')
        assert settings['brand_name']['value'] == ('Synthetic change' if pending_status == 200 else original)
    assert settings['brand_tagline']['value'] == unrelated
    assert settings_writes == [{'value': 'Synthetic change'}] * 4

    posts = {}
    writes = []
    write_status = 403
    post_read_status = 503

    def blog_api(route):
        method = route.request.method
        path = urlsplit(route.request.url).path
        if method == 'GET':
            if path.endswith('/blog'):
                return route.fulfill(headers=headers, json={'posts': list(posts.values())})
            if post_read_status != 200:
                return route.fulfill(status=post_read_status, headers=headers, json={'detail': 'private detail'})
            return route.fulfill(headers=headers, json={'post': posts[701]})
        writes.append(method)
        if write_status != 200:
            return route.fulfill(status=write_status, headers=headers, json={'detail': 'private detail'})
        if method == 'POST':
            posts[701] = {'id': 701, 'slug': 'synthetic-post', **route.request.post_data_json}
        elif method == 'PATCH':
            assert path.endswith('/701')
            posts[701].update(route.request.post_data_json)
        else:
            assert method == 'DELETE' and path.endswith('/701')
            del posts[701]
            return route.fulfill(status=204, headers=headers)
        return route.fulfill(headers=headers, json={'post': posts[701]})

    page.route(re.compile(r'/api/blog(?:[/?]|$)'), blog_api)
    page.locator('[data-tab="blog"]').click()
    new_post = page.locator('#adm-new-post-btn')
    modal = page.locator('#blog-modal')
    submit = page.locator('#blog-save-btn')
    content = page.locator('#blog-content')
    new_post.click()
    expect(page.locator('#blog-title')).to_have_accessible_name(copy('Title *'))
    expect(content).to_have_accessible_name(copy('Content (HTML supported)'))
    submit.click()
    notice('Title is required.')
    page.locator('#blog-title').fill('Synthetic test post')
    submit.click()
    notice('Content is required.')
    assert not writes
    content.fill('Original synthetic body')
    for write_status, message in ((403, forbidden), (400, invalid), (200, 'Post created!')):
        submit.click()
        notice(message)
        if write_status != 200:
            expect(content).to_have_value('Original synthetic body')
            assert not posts
    expect(modal).to_be_hidden()
    assert posts[701]['published'] is False
    table = page.locator('#blog-tbody')
    edit = table.get_by_role('button', name=copy('Edit'), exact=True)
    edit.click()
    status = page.locator('#blog-content-status')
    expect(status.get_by_role('status')).to_have_text(copy(load_error))
    expect(submit).to_be_disabled()
    post_read_status = 200
    status.get_by_role('button', name=copy('Reload these tools')).click()
    expect(content).to_have_value('Original synthetic body')
    expect(submit).to_be_enabled()
    content.fill('Discarded body')
    modal.get_by_role('button', name=copy('Cancel'), exact=True).click()
    assert posts[701]['content'] == 'Original synthetic body'
    edit.click()
    expect(content).to_have_value('Original synthetic body')
    content.fill('Revised body')
    submit.click()
    notice('Post updated.')
    assert posts[701]['content'] == 'Revised body'

    for active, action, message in (
        (True, 'Publish', 'Post published.'), (False, 'Unpublish', 'Post unpublished.'),
    ):
        write_status = 403
        table.get_by_role('button', name=copy(action), exact=True).click()
        notice(forbidden)
        assert posts[701]['published'] is not active
        write_status = 200
        table.get_by_role('button', name=copy(action), exact=True).click()
        notice(message)
        assert posts[701]['published'] is active

    delete = table.get_by_role('button', name=copy('Delete'), exact=True)
    dialogs = []

    def cancel(dialog):
        assert dialog.type == 'confirm'
        dialogs.append(dialog.message)
        dialog.dismiss()

    page.once('dialog', cancel)
    delete.click()
    assert dialogs == [copy('admin.blog.deleteNamed', 'Delete “{title}”? This cannot be undone.')
                       .replace('{title}', posts[701]['title'])]
    assert writes.count('DELETE') == 0
    for write_status, message in ((403, forbidden), (200, 'Post deleted.')):
        page.once('dialog', lambda dialog: dialog.accept())
        delete.click()
        notice(message)
        assert bool(posts) == (write_status != 200)
    page.unroute_all(behavior='wait')
    return [
        f'{len(metadata)} backend settings labels, descriptions and accessible field names',
        'settings cancellation and permission, validation, service failure and successful retry',
        'legacy blog create permission, validation and successful retry',
        'legacy blog edit load failure and recovery, cancellation, and update',
        'legacy blog publish and unpublish denial and recovery',
        'legacy blog delete dialog cancellation, denial and success',
    ]


def exercise_events_and_tips(page, catalog, language):
    origin = f'{urlsplit(base).scheme}://{urlsplit(base).netloc}'
    headers = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true'}
    events = []
    tips = []
    reject = False
    deny_write = False
    unavailable = True
    reject_tip_refresh = False
    deny_tip_read = False
    writes = []

    def workflow(route):
        path = urlsplit(route.request.url).path
        method = route.request.method
        is_event = path.startswith('/api/events')
        items = events if is_event else tips
        if method == 'GET':
            if is_event and unavailable:
                return route.fulfill(status=503, headers=headers, json={'message': 'Synthetic outage'})
            if deny_tip_read and path == '/api/preparedness/weekly/manage':
                return route.fulfill(status=403, headers=headers, json={'message': 'private fixture detail'})
            if reject_tip_refresh and path == '/api/preparedness/weekly/manage':
                return route.fulfill(status=503, headers=headers, json={'message': 'Offline fixture'})
            return route.fulfill(headers=headers, json={'events' if is_event else 'tips': items})
        if is_event and deny_write:
            return route.fulfill(status=403, headers=headers, json={})
        if reject:
            return route.fulfill(status=400, headers=headers, json={
                'code': 'EVENT_INVALID' if is_event else 'WEEKLY_TIP_INVALID',
                'message': 'Synthetic diagnostic must not be shown'})
        if is_event and method == 'POST':
            text(page.locator('#events-action-status'), 'Saving event…')
            expect(page.locator('#events-form [type=submit]')).to_be_disabled()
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

    deny_tip_read = True
    page.goto(base + 'pages/dashboard.html', wait_until='networkidle')
    key = 'Could not load this tool. Reload to try again.'
    expect(page.get_by_role('alert').filter(has_text=catalog.get(key, key))).to_have_count(1)
    deny_tip_read = False
    reject_tip_refresh = True
    page.get_by_role('button', name=catalog.get('Reload these tools', 'Reload these tools')).click()
    expect(page.get_by_role('alert').filter(has_text=catalog.get(key, key))).to_have_count(1)
    reject_tip_refresh = False
    page.get_by_role('button', name=catalog.get('Reload these tools', 'Reload these tools')).click()
    expect(page.locator('html')).to_have_attribute('dir', 'rtl' if language == 'ar' else 'ltr')
    expect(page.locator('html')).to_have_attribute('data-site-language', language)
    weekly = page.locator('.community-tools section').filter(
        has=page.get_by_role('heading', name=catalog.get('Manage weekly preparedness tips', 'Manage weekly preparedness tips')))
    weekly.get_by_role('button', name=catalog.get('Create weekly tip', 'Create weekly tip')).click()
    form = weekly.locator('form')
    before_validation = len(writes)
    form.locator('[type=submit]').click()
    assert form.locator('[name=title]').evaluate('(input) => input.validity.valueMissing')
    assert len(writes) == before_validation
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
            'weekly draft create', 'weekly tip publish and update translations', 'weekly saved with list refresh failure', 'weekly initial denial and outage with retry', 'weekly native required validation']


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
    for language in args.language or locales:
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
                prompts = []
                def insert_link(dialog):
                    prompts.append(dialog.message)
                    dialog.accept('https://example.test/fixture' if len(prompts) == 1 else 'Synthetic link')
                page.on('dialog', insert_link)
                page.locator('.ab-tool[data-action=link]').click()
                page.remove_listener('dialog', insert_link)
                assert prompts == [catalog.get(prompt, prompt), catalog.get('Link text', 'Link text')]
                expect(page.locator('#ab-content')).to_have_value(re.compile('https://example.test/fixture'))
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
                reject_upload = True
                def upload(route):
                    payload = route.request.post_data_json
                    assert base64.b64decode(payload['content_b64']) == upload_bytes
                    return route.fulfill(status=503 if reject_upload else 200, json={'ok': not reject_upload})
                page.route('**/api/admin/publish/upload', upload)
                with page.expect_file_chooser() as chooser:
                    page.locator('#ab-cover-upload').click()
                chooser.value.set_files({'name': 'fixture.png', 'mimeType': 'image/png', 'buffer': upload_bytes})
                message = 'Upload failed.'
                expect(toast).to_have_text(catalog.get(message, message))
                expect(page.locator('#ab-cover-url')).to_have_value('')
                reject_upload = False
                with page.expect_file_chooser() as chooser:
                    page.locator('#ab-cover-upload').click()
                chooser.value.set_files({'name': 'fixture.png', 'mimeType': 'image/png', 'buffer': upload_bytes})
                expect(page.locator('#ab-cover-url')).to_have_value(re.compile(r'/assets/images/uploads/.*_fixture.png'))
                expect(page.locator('#ab-cover-preview img')).to_have_attribute('alt', catalog.get('Cover preview', 'Cover preview'))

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
                interactions = ['toolbar title and accessible name', 'link prompt dismissal and insertion', 'form validation', 'save synthetic draft', 'offline upload failure and recovery', 'update draft', 'rejected write', 'confirm deletion', 'delete draft']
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
            results.append({'language': language, 'route': 'settings-and-legacy-blog',
                            'interactions': exercise_settings_and_blog(page, catalog, language), 'fallbacks': []})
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
                if route.request.method == 'POST':
                    data = route.request.post_data_json
                    assert data['neighborhood_id'] == neighborhood and data['capacity'] == 4
                    shifts.append({'id': 903, 'claimed_count': 0, 'closed': False, **data})
                if route.request.method == 'PATCH':
                    assert urlsplit(route.request.url).path.endswith('/901')
                    shifts[0].update(route.request.post_data_json)
                return route.fulfill(headers=headers, json={'tasks': shifts})

            page.route(re.compile(r'/api/volunteer/tasks(?:[/?]|$)'), coordinator_tasks)
            page.route('**/api/neighborhoods', lambda route: route.fulfill(headers=headers,
                json={'neighborhoods': [{'id': neighborhood, 'name': 'Synthetic assigned neighborhood'}]}))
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
            eligible.get_by_role('button', name=catalog.get(reopen, reopen), exact=True).click()
            expect(eligible.get_by_role('button', name=catalog.get(close, close), exact=True)).to_be_visible()
            assert not shifts[0]['closed']
            post = page.locator('.community-tools form').filter(has=page.locator('[name=capacity]'))
            for field, value in {'title': 'Synthetic coordinator shift', 'starts_at': '2099-09-12T15:30', 'capacity': '4'}.items():
                post.locator(f'[name={field}]').fill(value)
            expect(post.locator('[name=neighborhood_id]')).to_have_value(str(neighborhood))
            post.locator('[type=submit]').click()
            expect(page.locator('.community-tools article').filter(has_text='Synthetic coordinator shift')).to_be_visible()

            hazard = {'id': 901, 'name': 'Synthetic reporter', 'location': 'Synthetic trail',
                      'created_at': '2099-09-12T15:30:00Z', 'status': 'open', 'category': 'tree',
                      'neighborhood_id': neighborhood, 'description': 'Synthetic fallen branch'}
            denied = True

            def coordination_api(route):
                if '/hazards' in route.request.url:
                    if route.request.method == 'PATCH':
                        assert route.request.url.endswith('/901')
                        if denied:
                            return route.fulfill(status=403, headers=headers, json={'message': 'private fixture diagnostic'})
                        hazard.update(route.request.post_data_json)
                    return route.fulfill(headers=headers, json={'hazards': [hazard]})
                return route.fulfill(headers=headers, json={'check_ins': [
                    {'name': 'Synthetic check-in', 'status': 'safe', 'neighborhood_id': neighborhood,
                     'updated_at': '2099-09-12T15:30:00Z', 'note': 'Synthetic note'},
                ]})

            page.route(re.compile(r'/api/(check-ins|hazards)(?:[/?]|$)'), coordination_api)
            page.goto(base + 'pages/dashboard.html', wait_until='networkidle')
            expect(page.locator('html')).to_have_attribute('dir', 'rtl' if language == 'ar' else 'ltr')
            heading = catalog.get('community.checkin', '{name}: {status}').replace(
                '{name}', 'Synthetic check-in').replace('{status}', catalog.get('Safe', 'Safe'))
            expect(page.get_by_role('heading', name=heading, exact=True)).to_be_visible()
            card = page.locator('#hazard-reporting article').filter(has_text='Synthetic trail')
            expect(card).to_contain_text(catalog.get('Downed tree', 'Downed tree'))
            action = card.get_by_role('button', name=catalog.get('Mark reviewing', 'Mark reviewing'), exact=True)
            action.click()
            key = 'You do not have permission to do this.'
            expect(card.get_by_role('status')).to_have_text(catalog.get(key, key))
            assert hazard['status'] == 'open'
            denied = False
            action.click()
            expect(card.get_by_role('button', name=catalog.get('Mark open', 'Mark open'), exact=True)).to_be_visible()
            assert hazard['status'] == 'reviewing'
            card.get_by_role('button', name=catalog.get('Mark resolved', 'Mark resolved'), exact=True).click()
            expect(action).to_be_visible()
            assert hazard['status'] == 'resolved'
            expect(page.get_by_role('heading', name=catalog.get('Manage weekly preparedness tips',
                'Manage weekly preparedness tips'), exact=True)).to_have_count(0)
            results.append({'language': language, 'route': 'coordinator-dashboard', 'fallbacks': [],
                            'interactions': ['scoped shift creation, close and reopen', 'other shift control absent', 'scoped check-in display', 'hazard permission failure and successful status changes', 'weekly admin hidden']})
            page.unroute_all(behavior='wait')
            context.unroute_all(behavior='wait')
            context.close()
        args.output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n')
        print(f'PASS {language}: {len(tools)} dedicated routes and applicable interactions', flush=True)
