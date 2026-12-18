document.addEventListener('DOMContentLoaded', () => {
  const hub = document.getElementById('pnec-community-calendar');
  if (!hub) return;

  const locale = window.PNECLocale;
  const linked = document.getElementById('linked-event');
  let linkedEvent = null;
  const linkedId = new URLSearchParams(location.search).get('event');
  const byId = id => document.getElementById(id);
  const add = byId('events-add');
  const editor = byId('events-editor');
  const form = byId('events-form');
  const filter = byId('events-category-filter');
  const calendar = byId('events-days');
  const dayPanel = byId('events-selected-day');
  const cardTemplate = byId('events-card-template');
  const retry = byId('events-retry');
  const actionStatus = byId('events-action-status');
  const formError = byId('events-form-error');
  const pacificToday = new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'America/Los_Angeles', year: 'numeric', month: '2-digit', day: '2-digit',
  }).format(new Date());
  const asDate = iso => new Date(iso.length === 10 ? iso + 'T00:00:00Z' : iso + 'Z');
  // Format wall-clock values without shifting them to the visitor's timezone.
  const format = (date, options) => new Intl.DateTimeFormat(locale.language, {
    ...options, timeZone: 'UTC',
  }).format(date);
  const dayOptions = {weekday: 'long', month: 'long', day: 'numeric', year: 'numeric'};
  const dateTimeOptions = {dateStyle: 'medium', timeStyle: 'short'};
  const isoDay = date => date.toISOString().slice(0, 10);
  const eventStart = event => event.start_datetime || event.date;
  const makeDate = (year, month, day) => {
    const date = new Date(0);
    date.setUTCFullYear(year, month, day);
    return date;
  };

  const month = asDate(pacificToday);
  month.setUTCDate(1);
  let selectedDay = null;
  let picks;
  let monthEvents = [];
  let upcomingEvents = [];
  let monthMessage = 'Loading events…';
  let upcomingMessage = 'Loading events…';
  let requestId = 0;
  let isAdmin = false;
  let busy = false;
  let editingId = null;
  let editorTrigger = null;
  const dayButtons = new Map();

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function action(text, handler) {
    const button = element('button', locale.t(text), 'ocs__btn');
    button.type = 'button';
    button.addEventListener('click', handler);
    button.disabled = busy;
    return button;
  }

  function setBusy(value) {
    busy = value;
    add.disabled = value;
    form.querySelector('fieldset').disabled = value;
    hub.querySelectorAll('.events-entry button').forEach(button => { button.disabled = value; });
  }

  function showEditor(event, trigger) {
    if (!isAdmin || busy) return;
    editingId = event?.id ?? null;
    editorTrigger = trigger;
    form.reset();
    form.elements.category.value = 'community';
    if (event) {
      form.elements.featured.checked = Boolean(event.featured);
      for (const field of ['title', 'category', 'location', 'description', 'start_datetime', 'end_datetime']) {
        form.elements[field].value = event[field] ?? (field === 'start_datetime' ? event.date : '');
      }
    }
    locale.text(byId('events-editor-title'), event ? hub.dataset.editLabel : hub.dataset.createLabel);
    locale.text(formError, '');
    editor.hidden = false;
    form.elements.title.focus();
  }

  function closeEditor(focusTarget) {
    editor.hidden = true;
    editingId = null;
    focusTarget.focus();
  }

  async function save(method, id, data, message) {
    if (busy) return;
    setBusy(true);
    locale.text(actionStatus, 'Saving event…');
    locale.text(formError, '');
    let result;
    try {
      result = await writeEvent(method, id, data);
    } catch (error) {
      setBusy(false);
      const failure = [401, 403].includes(error.status)
        ? 'Administrator access is required to manage events.'
        : requestErrorKey(error, 'Unable to save the event. Check the dates and refresh to confirm its status.');
      locale.text(actionStatus, failure);
      if (!editor.hidden) locale.text(formError, failure);
      return;
    }
    setBusy(false);
    if (editor.hidden) add.focus();
    else closeEditor(add);
    locale.text(actionStatus, message);
    if (linkedId && String(id) === linkedId) {
      linkedEvent = result.event || null;
      if (!linkedEvent) {
        linked.lastElementChild.replaceChildren();
        locale.text(linked.firstElementChild, 'This event is no longer available.');
      }
    }
    await loadEvents();
  }

  function eventList(container, events) {
    const open = new Set([...container.querySelectorAll('details[open]')].map(node => node.dataset.eventId));
    const entries = events.map(event => {
      const details = cardTemplate.content.firstElementChild.cloneNode(true);
      const body = details.querySelector('.events-entry-body');
      body.setAttribute('aria-label', locale.t(body.dataset.detailsLabel));
      details.dataset.eventId = event.id;
      details.open = container === linked.lastElementChild || open.has(String(event.id));
      const summary = details.querySelector('summary');
      const title = element('span', event.title);
      title.setAttribute('translate', 'no');
      summary.append(title);
      if (event.status === 'cancelled') summary.append(element('span', locale.t('Cancelled'), 'events-cancelled'));

      const start = eventStart(event);
      const summaryDate = element('time', format(asDate(start), {dateStyle: 'medium'}), 'events-summary-date');
      summaryDate.dateTime = start;
      summary.append(summaryDate);
      const time = element('time', format(asDate(start), dateTimeOptions));
      time.dateTime = start;
      const date = element('p');
      date.append(time);
      if (event.end_datetime) {
        const end = element('time', format(asDate(event.end_datetime), dateTimeOptions));
        end.dateTime = event.end_datetime;
        date.append(' – ', end);
      }
      date.append(' · ', locale.t('Pacific Time'));
      const category = [...filter.options].find(option => option.value === (event.category || 'community'));
      const fields = {
        dates: date, category: category ? element('p', category.textContent) : null,
        location: event.location ? element('p', event.location) : null,
        description: event.description ? element('p', event.description) : null,
      };
      for (const key of body.dataset.fieldOrder.split(',')) {
        const field = Object.hasOwn(fields, key) ? fields[key] : null;
        if (!field) continue;
        if (key === 'location' || key === 'description') field.setAttribute('translate', 'no');
        body.append(field);
      }

      const hasExportTimes = !Object.hasOwn(event, 'start_utc') ||
        (event.start_utc && (!event.end_datetime || event.end_utc));
      if (event.status !== 'cancelled' && hasExportTimes) {
        const startInstant = event.start_utc ? new Date(event.start_utc) : asDate(start);
        const endInstant = event.end_datetime
          ? (event.end_utc ? new Date(event.end_utc) : asDate(event.end_datetime))
          : new Date(startInstant.getTime() + 3600000);
        const dates = [startInstant, endInstant].map(value =>
          value.toISOString().slice(0, 19).replace(/[-:]/g, '') + (event.start_utc ? 'Z' : ''));
        const permalink = new URL(linked.dataset.eventPage, window.location.origin);
        permalink.searchParams.set('event', event.id);
        const params = new URLSearchParams({
          action: 'TEMPLATE', text: event.title,
          details: [event.description, permalink.href].filter(Boolean).join('\n\n'),
          location: event.location || '', ctz: event.timezone || 'America/Los_Angeles',
          dates: dates.join('/'),
        });
        const link = element('a', locale.t('Add to Google Calendar'), 'ocs__btn');
        link.href = `https://calendar.google.com/calendar/render?${params}`;
        link.target = '_blank';
        link.rel = 'noopener';
        body.append(link);
      }

      if (isAdmin) {
        const controls = element('div', '', 'ocs__links');
        controls.append(action(hub.dataset.editLabel, click => showEditor(event, click.currentTarget)));
        if (event.status !== 'cancelled') controls.append(action('Cancel event', () => {
          if (window.confirm(locale.t('Cancel this event?'))) {
            save('PATCH', event.id, {status: 'cancelled'}, 'Event cancelled.');
          }
        }));
        controls.append(action('Delete event', () => {
          if (window.confirm(locale.t('Permanently delete this event?'))) {
            save('DELETE', event.id, undefined, 'Event deleted.');
          }
        }));
        body.append(controls);
      }
      picks?.attach(body,event);
      return details;
    });
    container.replaceChildren(...entries);
  }

  function occursOn(event, day) {
    const start = eventStart(event);
    return start.slice(0, 10) === day || (
      start < day && event.end_datetime && event.end_datetime > day + 'T00:00:00'
    );
  }

  function renderSelectedDay() {
    dayPanel.hidden = selectedDay === null;
    for (const [day, button] of dayButtons) button.setAttribute('aria-pressed', String(day === selectedDay));
    if (selectedDay === null) return;
    const date = makeDate(month.getUTCFullYear(), month.getUTCMonth(), selectedDay);
    byId('events-day-title').textContent = format(date, dayOptions);
    const list = byId('calendar-event-sidebar');
    const day = isoDay(date);
    const events = picks
      ? picks.buildDaySelection(monthEvents,day,filter.value,picks.getIds(),occursOn).rows.map(row=>row.event)
      : monthEvents.filter(event => occursOn(event, day));
    if (events.length) eventList(list, events);
    else if (monthMessage === 'Loading events…' || monthMessage === 'Unable to load the calendar.') list.replaceChildren();
    else list.replaceChildren(element('p', locale.t('No events on this day.')));
  }

  function renderCalendar() {
    const year = month.getUTCFullYear();
    const index = month.getUTCMonth();
    byId('events-month').textContent = format(month, {year: 'numeric', month: 'long'});
    byId('cal-prev-btn').disabled = year === 1 && index === 0;
    byId('cal-next-btn').disabled = year === 9999 && index === 11;
    byId('events-weekdays').replaceChildren(...Array.from({length: 7}, (_, day) =>
      element('span', format(makeDate(2024, 0, day + 7), {weekday: 'short'}), 'calendar-weekday')));

    const activeDay = document.activeElement?.dataset.day;
    dayButtons.clear();
    const cells = Array.from({length: month.getUTCDay()}, () => element('span'));
    const total = makeDate(year, index + 1, 0).getUTCDate();
    for (let day = 1; day <= total; day++) {
      const date = makeDate(year, index, day);
      const calendarDate = isoDay(date);
      const hasEvents = monthEvents.some(event => occursOn(event, calendarDate));
      const button = element('button', String(day), 'ocs__btn calendar-day');
      button.type = 'button';
      button.dataset.day = day;
      if (calendarDate === pacificToday) button.setAttribute('aria-current', 'date');
      const label = format(date, dayOptions);
      button.setAttribute('aria-label', hasEvents ? locale.t('events.dayCount', '{date}, has events', {date: label}) : label);
      if (hasEvents) {
        const dot = element('span', '', 'events-day-dot');
        dot.setAttribute('aria-hidden', 'true');
        button.append(dot);
      }
      button.addEventListener('click', () => {
        selectedDay = day;
        renderSelectedDay();
      });
      dayButtons.set(day, button);
      cells.push(button);
    }
    calendar.replaceChildren(...cells);
    if (activeDay) dayButtons.get(Number(activeDay))?.focus();
    renderSelectedDay();
  }

  function renderMonth() {
    renderCalendar();
    locale.text(byId('events-month-status'), monthMessage);
  }

  function renderUpcoming() {
    locale.text(byId('events-upcoming-status'), upcomingMessage);
    eventList(byId('events-list-container'), upcomingEvents);
  }

  function render() {
    renderMonth();
    renderUpcoming();
    if (linkedEvent) eventList(linked.lastElementChild, [linkedEvent]);
  }

  async function loadEvents() {
    const id = ++requestId;
    monthEvents = [];
    upcomingEvents = [];
    monthMessage = upcomingMessage = 'Loading events…';
    retry.hidden = true;
    render();
    const category = filter.value;
    const update = async (request, apply, renderSection, failure) => {
      try {
        const events = await request;
        if (id === requestId) apply(events);
      } catch {
        if (id === requestId) {
          apply([], failure);
          retry.hidden = false;
        }
      }
      if (id === requestId) renderSection();
    };
    await Promise.all([
      update(fetchEventsForMonth(month.getUTCMonth() + 1, month.getUTCFullYear(), category), (events, error) => {
        monthEvents = events;
        monthMessage = error || (events.length ? '' : 'No events this month.');
      }, renderMonth, 'Unable to load the calendar.'),
      update(fetchEvents(category), (events, error) => {
        upcomingEvents = events;
        upcomingMessage = error || (events.length ? '' : 'No upcoming events.');
      }, renderUpcoming, 'Unable to load upcoming events.'),
    ]);
  }

  function moveMonth(offset) {
    month.setUTCMonth(month.getUTCMonth() + offset);
    selectedDay = null;
    loadEvents();
  }

  byId('cal-prev-btn').addEventListener('click', () => moveMonth(-1));
  byId('cal-next-btn').addEventListener('click', () => moveMonth(1));
  filter.addEventListener('change', loadEvents);
  retry.addEventListener('click', () => {
    byId('events-month').focus();
    loadEvents();
  });
  add.addEventListener('click', () => showEditor(null, add));
  byId('events-close-editor').addEventListener('click', () => {
    closeEditor(editorTrigger?.isConnected ? editorTrigger : add);
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    data.end_datetime ||= null;
    data.featured = form.elements.featured.checked;
    if (data.end_datetime && asDate(data.end_datetime) <= asDate(data.start_datetime)) {
      locale.text(formError, 'End date and time must be after the start.');
      form.elements.end_datetime.focus();
      return;
    }
    save(editingId === null ? 'POST' : 'PATCH', editingId, data, editingId === null ? 'Event created.' : 'Event updated.');
  });

  window.addEventListener('pnec:language-changed', render);
  if (!byId('events-access')) {
    import('../cpt/picks.js').then(({mountPicks})=>{
      picks=mountPicks(hub);
      import('../cpt/export.js').then(({mountExport})=>
        mountExport(picks,fetchEvent,new URL(linked.dataset.eventPage,location.origin).href)
      ).catch(()=>console.warn('Event export unavailable'));
      render();
    }).catch(()=>console.warn('Event picks unavailable'));
  }
  if (/^[1-9]\d*$/.test(linkedId || '')) {
    linked.hidden = false;
    hub.before(linked);
    fetchEvent(linkedId).then(event => {
      linkedEvent = event;
      render();
    }).catch(() => locale.text(linked.firstElementChild, 'Unable to load this event.'));
  }
  loadEvents();
  fetchCurrentUser({strict: true}).then(user => {
    isAdmin = user?.role === 'admin';
    add.hidden = !isAdmin;
    const access = byId('events-access');
    if (access) {
      access.hidden = isAdmin;
      if (isAdmin) showEditor(null, add);
      else locale.text(access, 'Administrator access is required to manage events.');
    }
    render();
  }).catch(() => {
    const access = byId('events-access');
    if (access) locale.text(access, 'Unable to verify administrator access.');
  });
});
