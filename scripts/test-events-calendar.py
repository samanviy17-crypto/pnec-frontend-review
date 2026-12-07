"""Exercise the built Events hub against the disposable local Flask backend."""

import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4
from zoneinfo import ZoneInfo

from playwright.sync_api import expect, sync_playwright


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--admin-credentials', type=Path, required=True)
parser.add_argument('--output-dir', type=Path, help='Write screenshots of synthetic test data')
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
credentials = json.loads(args.admin_credentials.read_text())
api = credentials['backend'].rstrip('/').replace('://localhost:', '://127.0.0.1:')
for url in (base, api):
    assert urlsplit(url).scheme == 'http' and urlsplit(url).hostname in {'localhost', '127.0.0.1'}
assert credentials['email'].endswith('@example.test')
hub = base + 'pages/community-events-and-activities.html'
archive = base + 'pages/events-archive.html'
manage = base + 'pages/manage-events.html'
now = datetime.now(ZoneInfo('America/Los_Angeles'))
year, month = (now.year + (now.month == 12), now.month % 12 + 1)
event_day = f'{year:04d}-{month:02d}-15'
title = f'Synthetic Events test {uuid4().hex[:8]}'
if args.output_dir:
    args.output_dir.mkdir(parents=True, exist_ok=True)


def capture(page_or_locator, name):
    if args.output_dir:
        page_or_locator.screenshot(path=args.output_dir / f'{name}.png', animations='disabled')


def block_external(route):
    if route.request.url.startswith((base, api + '/')):
        route.continue_()
    elif route.request.url.startswith('http://127.0.0.1:8425/'):
        route.continue_(url=route.request.url.replace('http://127.0.0.1:8425', api, 1))
    else:
        route.abort()


with sync_playwright() as playwright:
    request = playwright.request.new_context()
    assert request.get(api + '/api/local-review').json()['disposable'] is True
    assert request.get(api + '/api/ready').json()['schema_revision'] == '0006_events_weekly_content'
    browser = playwright.chromium.launch()
    for width in (320, 390, 768, 1280):
        context = browser.new_context(viewport={'width': width, 'height': 850})
        context.route('**/*', block_external)
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(hub)
        expect(page.get_by_role('heading', name='Events', exact=True, level=1)).to_be_visible()
        expected_nav = page.locator('[data-category-link="events"]')
        if width <= 1050:
            page.get_by_role('button', name='Open navigation').click()
        expect(expected_nav).to_be_visible()
        expect(expected_nav).to_have_attribute('aria-current', 'true')
        if width <= 1050:
            page.keyboard.press('Escape')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        columns = page.locator('#pnec-community-calendar > .ocs__split')
        assert 'ocs__split--aside-end' in columns.get_attribute('class')
        track_sizes = columns.evaluate('(el) => getComputedStyle(el).gridTemplateColumns.split(" ").map(parseFloat)')
        if width == 1280:
            assert len(track_sizes) == 2 and track_sizes[0] > track_sizes[1] and 224 <= track_sizes[1] <= 288
        else:
            assert len(track_sizes) == 1
        expect(page.locator('#events-add')).to_be_hidden()
        page.get_by_role('button', name='Next month').click()
        expect(page.locator('#events-month')).to_contain_text(str(year))
        expect(page.locator('#events-month-status')).to_have_text('No events this month.')
        page.locator('[data-day="15"]').focus()
        page.keyboard.press('Enter')
        expect(page.locator('[data-day="15"]')).to_have_attribute('aria-pressed', 'true')
        expect(page.get_by_text('No events on this day.')).to_be_visible()
        page.get_by_role('button', name='Previous month').click()
        expect(page.locator('#events-selected-day')).to_be_hidden()
        page.locator('main').get_by_role('link', name='Past Events and Articles').click()
        expect(page).to_have_url(archive)
        expect(page.locator('[data-category-link="events"]')).to_have_attribute('aria-current', 'true')
        assert not errors, errors
        context.close()
    print('PASS: public Events navigation, keyboard calendar, empty states and four viewport widths')

    context = browser.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Tokyo')
    context.route('**/*', block_external)
    page = context.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('dialog', lambda dialog: dialog.accept())
    page.goto(hub)
    result = page.evaluate(
        '({email, password}) => loginUser(email, password, false).then(result => result.user.role)',
        {key: credentials[key] for key in ('email', 'password')},
    )
    assert result == 'admin'
    page.goto(manage)
    expect(page.locator('#events-editor')).to_be_visible()
    expect(page.locator('[data-category-link="events"]')).to_have_attribute('aria-current', 'true')
    page.goto(hub)
    expect(page.get_by_role('button', name='Create event')).to_be_visible()
    page.get_by_role('button', name='Create event').click()
    expect(page.get_by_label('Event title')).to_be_focused()
    assert [label.strip() for label in page.locator('#events-form label').all_text_contents()] == [
        'Event title', 'Start date and time', 'End date and time', 'Category', 'Location', 'Description', 'Feature on homepage',
    ]
    assert page.locator('#events-category-filter option').all_text_contents() == [
        'All categories', 'Community', 'Training', 'Meeting', 'Drill', 'Other',
    ]
    page.get_by_label('Event title').fill(title)
    page.get_by_label('Start date and time').fill(event_day + 'T13:30')
    page.get_by_label('End date and time').fill(event_day + 'T13:00')
    page.locator('#events-form-category').select_option('training')
    page.get_by_role('button', name='Save event').click()
    expect(page.get_by_role('alert').filter(has_text='End date and time must be after the start.')).to_be_visible()
    page.get_by_label('End date and time').fill(event_day + 'T14:30')
    page.get_by_label('Location').fill('Synthetic training room')
    page.get_by_label('Description').fill('Synthetic <em>description</em>')
    capture(page.locator('#events-editor'), 'creation-form')
    page.get_by_role('button', name='Save event').click()
    expect(page.locator('#events-action-status')).to_have_text('Event created.')
    page.reload()
    upcoming = page.locator('#events-list-container')
    entry = upcoming.locator('details').filter(has_text=title)
    expect(entry).to_be_visible()
    event_id = entry.get_attribute('data-event-id')
    assert request.get(api + f'/api/events/{event_id}').json()['event']['start_datetime'] == event_day + 'T13:30:00'
    page.get_by_role('button', name='Next month').click()
    expect(page.locator('[data-day="15"] .events-day-dot')).to_be_visible()
    page.locator('[data-day="15"]').click()
    day_entry = page.locator('#calendar-event-sidebar details').filter(has_text=title)
    if args.output_dir:
        capture(page, 'desktop-calendar')
        mobile = browser.new_context(viewport={'width': 390, 'height': 844}, has_touch=True)
        mobile.route('**/*', block_external)
        mobile_page = mobile.new_page()
        mobile_page.goto(hub)
        mobile_page.get_by_role('button', name='Next month').click()
        expect(mobile_page.locator('[data-day="15"] .events-day-dot')).to_be_visible()
        capture(mobile_page, 'mobile-calendar')
        mobile.close()
    day_entry.locator('summary').click()
    expect(day_entry.get_by_role('group', name='Event details')).to_be_visible()
    expect(day_entry.get_by_text('Synthetic <em>description</em>')).to_be_visible()
    expect(day_entry.get_by_text('1:30 PM', exact=False)).to_be_visible()
    assert day_entry.locator('em').count() == 0
    capture(page.locator('#events-selected-day'), 'event-details')
    page.locator('#events-category-filter').select_option('drill')
    expect(page.locator('#events-upcoming-status')).to_have_text('No upcoming events.')
    expect(page.locator('[data-day="15"] .events-day-dot')).to_have_count(0)
    page.locator('#events-category-filter').select_option('training')
    expect(page.locator('[data-day="15"] .events-day-dot')).to_be_visible()
    entry.locator('summary').click()
    entry.get_by_role('button', name='Edit event').click()
    page.get_by_label('Event title').fill(title + ' edited')
    page.get_by_role('button', name='Save event').click()
    expect(page.locator('#events-action-status')).to_have_text('Event updated.')
    expect(entry).to_contain_text(title + ' edited')
    entry.locator('summary').click()
    entry.get_by_role('button', name='Cancel event').click()
    expect(entry.locator('summary')).to_contain_text('Cancelled')
    page.reload()
    expect(entry.locator('summary')).to_contain_text('Cancelled')
    assert request.get(api + f'/api/events/{event_id}').json()['event']['status'] == 'cancelled'
    capture(page, 'crud-persistence')
    entry.locator('summary').click()
    entry.get_by_role('button', name='Delete event').click()
    expect(page.locator('#events-action-status')).to_have_text('Event deleted.')
    page.reload()
    expect(page.locator('#events-upcoming-status')).to_have_text('No upcoming events.')
    assert request.get(api + f'/api/events/{event_id}').status == 404
    print('PASS: admin create, edit, cancel, delete, validation, category filtering and reload persistence via Flask')

    event_requests = lambda url: urlsplit(url).path in {'/api/events', '/api/events/calendar'}
    pending = []
    page.route(event_requests, lambda route: pending.append(route))
    page.reload()
    expect(page.locator('#events-month-status')).to_have_text('Loading events…')
    expect(page.locator('#events-upcoming-status')).to_have_text('Loading events…')
    for _ in range(100):
        if len(pending) == 2:
            break
        page.wait_for_timeout(50)
    assert len(pending) == 2
    for route in pending:
        route.abort()
    expect(page.locator('#events-month-status')).to_have_text('Unable to load the calendar.')
    expect(page.locator('#events-upcoming-status')).to_have_text('Unable to load upcoming events.')
    page.unroute(event_requests)
    page.get_by_role('button', name='Retry loading events').click()
    expect(page.locator('#events-upcoming-status')).to_have_text('No upcoming events.')
    page.evaluate("""() => {
      const voice = {name: 'Synthetic Spanish voice', lang: 'es-US', voiceURI: 'synthetic-es'};
      window.speechSynthesis.getVoices = () => [voice];
      window.speechSynthesis.speak = utterance => {
        window.eventsSpoken = {text: utterance.text, language: utterance.lang};
      };
      Object.defineProperty(SpeechSynthesisUtterance.prototype, 'voice', {set() {}});
      window.PNECPreferences.update({language: 'es', audio: {...window.PNECPreferences.get().audio, enabled: true}});
    }""")
    expect(page.get_by_role('heading', name='Próximos eventos')).to_be_visible()
    expect(page.locator('#events-upcoming-status')).to_have_text('No hay próximos eventos.')
    page.locator('[data-speech="page"]').click()
    assert page.evaluate('eventsSpoken.language') == 'es-US'
    assert 'Eventos' in page.evaluate('eventsSpoken.text')
    assert not errors, errors
    print('PASS: loading, API error and retry, Spanish preferences, and shared text-to-speech dispatch')
    browser.close()
