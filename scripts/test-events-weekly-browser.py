"""Local browser checks with synthetic public Events and staff editor responses."""
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-url', required=True)
parser.add_argument('--output-dir', type=Path, required=True)
parser.add_argument('--browser', choices=('chromium', 'firefox', 'webkit'), default='chromium')
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
assert urlsplit(base).hostname in ('localhost', '127.0.0.1')
args.output_dir.mkdir(parents=True, exist_ok=True)
future = (datetime.now(ZoneInfo('America/Los_Angeles')) + timedelta(days=2)).replace(tzinfo=None, microsecond=0)
event = {'id':7, 'title':'Synthetic preparedness fair', 'description':'Meet local volunteers & learn.',
         'location':'Community center', 'status':'scheduled', 'featured':True,
         'start_datetime':future.isoformat(), 'end_datetime':(future + timedelta(hours=2)).isoformat(),
         'timezone':'America/Los_Angeles', 'category':'community',
         'start_utc':future.replace(tzinfo=ZoneInfo('America/Los_Angeles')).astimezone(ZoneInfo('UTC')).isoformat(),
         'end_utc':(future + timedelta(hours=2)).replace(tzinfo=ZoneInfo('America/Los_Angeles')).astimezone(ZoneInfo('UTC')).isoformat()}
cancelled = {**event, 'id':8, 'title':'Cancelled fixture', 'status':'cancelled'}
expired = {**event, 'id':9, 'title':'Expired fixture', 'start_datetime':'2000-01-01T12:00:00', 'start_utc':'2000-01-01T20:00:00+00:00'}
empty = False
writes = []


def fixture(route):
    url = route.request.url
    path = urlsplit(url).path
    if url.startswith(base):
        return route.continue_()
    if '/api/' not in path:
        return route.abort()
    if path.endswith('/events/7'):
        return route.fulfill(json={'event':event})
    if path.endswith(('/events','/events/calendar')):
        return route.fulfill(json={'events':[] if empty else [cancelled, expired, event]})
    if path.endswith('/auth/me'):
        return route.fulfill(json={'user':{'id':1,'role':'admin','display_name':'Fixture'}})
    if path.endswith('/preparedness/weekly/manage'):
        return route.fulfill(json={'tips':[{'id':5,'title':'Fixture tip','body':'Review your plan.',
            'threat':'general','week_start':'2026-12-07','published':False,'translations':{}}]})
    if path.endswith('/preparedness/weekly/manage/5'):
        writes.append(route.request.post_data_json)
        return route.fulfill(json={'id':5, **writes[-1]})
    if path.endswith('/preparedness/weekly'):
        arabic = 'lang=ar' in url
        return route.fulfill(json={'week_start':'2026-12-07', 'events':[], 'tips':[{
            'title':'خطة الطوارئ' if arabic else 'Fixture tip',
            'language':'ar' if arabic else 'en','body':'راجع خطتك.' if arabic else 'Review your plan.',
            'source_url':'https://www.ready.gov/plan'}]})
    if path.endswith('/neighborhoods'):
        return route.fulfill(json={'neighborhoods':[]})
    return route.fulfill(json={})


with sync_playwright() as p:
    browser = getattr(p, args.browser).launch()
    for width in (390, 768, 1440):
        context = browser.new_context(viewport={'width':width,'height':940}, reduced_motion='reduce')
        context.route('**/*', fixture)
        page = context.new_page()
        page.goto(base, wait_until='networkidle')
        close = page.locator('#pnec-bot-close')
        if close.is_visible():
            close.click()
        banner = page.locator('#pnec-upcoming-banner')
        expect(banner.locator('a')).to_have_text(event['title'])
        expect(page.locator('#weekly-tip-content h3')).to_have_text('Fixture tip')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=args.output_dir/f'home-{width}.png')
        banner.locator('a').click()
        linked = page.locator('#linked-event')
        expect(linked.locator('details')).to_have_attribute('open','')
        google = linked.get_by_role('link', name='Add to Google Calendar')
        params = parse_qs(urlsplit(google.get_attribute('href')).query)
        assert params['ctz'] == ['America/Los_Angeles']
        assert params['dates'] == ['/'.join(x[:19].replace('-', '').replace(':','') + 'Z' for x in
                                            (event['start_utc'], event['end_utc']))]
        assert params['location'] == [event['location']]
        assert params['details'][0].startswith(event['description'])
        assert params['details'][0].endswith('?event=7')
        page.locator(f'#events-days [data-day="{future.day}"]').click()
        calendar = page.locator('#events-calendar-title').locator('..')
        selected = page.locator('#events-selected-day')
        expect(selected.locator('summary').filter(has_text=event['title'])).to_be_visible()
        left = calendar.bounding_box()
        right = selected.bounding_box()
        assert left is not None and right is not None
        if width == 1440:
            assert right['x'] >= left['x'] + left['width'] - 1 and abs(right['y'] - left['y']) < 2
        if width == 390:
            assert right['y'] >= left['y'] + left['height'] - 1
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=args.output_dir/f'event-{width}.png')
        page.goto(base + 'pages/settings.html')
        page.locator('#site-language').select_option('ar')
        page.locator('#pnec-language-form [type=submit]').click()
        page.goto(base, wait_until='networkidle')
        expect(page.locator('html')).to_have_attribute('dir','rtl')
        expect(page.locator('#weekly-tip-content h3')).to_have_text('خطة الطوارئ')
        page.screenshot(path=args.output_dir/f'home-ar-{width}.png')
        empty = True
        page.reload(wait_until='networkidle')
        expect(banner).to_be_hidden()
        empty = False
        page.goto(base + 'pages/settings.html')
        page.locator('#pnec-language-form [type=reset]').click()
        page.goto(base + 'pages/dashboard.html')
        page.get_by_role('button', name='Edit weekly tip').click()
        previous = len(writes)
        page.get_by_role('button', name='Preview weekly tip').click()
        preview = page.get_by_role('heading', name='Weekly tip preview').locator('..')
        expect(preview.get_by_text('Fixture tip', exact=True)).to_be_visible()
        page.locator('.pnec-preparedness-form [name=title]').fill('Unsaved preview')
        expect(preview.get_by_text('Unsaved preview', exact=True)).to_be_visible()
        assert len(writes) == previous

        page.locator('.pnec-preparedness-form [name=published]').select_option('published')
        page.locator('.pnec-preparedness-form [name=ar-title]').fill('خطة')
        page.locator('.pnec-preparedness-form [name=ar-body]').fill('راجع خطتك.')
        page.get_by_role('button', name='Save weekly tip').click()
        expect(page.get_by_role('status').filter(has_text='Saved.')).to_be_visible()
        assert writes[-1]['published'] is True and writes[-1]['translations']['ar']['title'] == 'خطة'
        page.screenshot(path=args.output_dir/f'tip-editor-{width}.png', full_page=True)
        print(f'PASS {width}px: promotion and empty state, permalink and export, translated feed/RTL, staff editor.', flush=True)
        context.close()
