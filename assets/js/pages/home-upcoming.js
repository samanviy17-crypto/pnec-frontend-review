(() => {
  const banner = document.getElementById('pnec-upcoming-banner');
  const link = banner.querySelector('a');
  const calendarUrl = link.href;
  const time = banner.querySelector('time');
  const pacificClock = new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'America/Los_Angeles', dateStyle: 'short', timeStyle: 'medium',
  });
  let upcoming = [];
  function render() {
    const now = pacificClock.format(new Date()).replace(' ', 'T');
    const event = upcoming.find(item => item.status === 'scheduled' &&
      /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?$/.test(item.start_datetime) &&
      (item.start_utc ? Date.parse(item.start_utc) >= Date.now() : item.start_datetime >= now));
    banner.hidden = !event;
    if (!event) return;
    const url = new URL(calendarUrl);
    url.searchParams.set('event', event.id);
    link.href = url.href;
    link.textContent = event.title;
    link.translate = false;
    time.dateTime = event.start_datetime;
    time.textContent = new Intl.DateTimeFormat(document.documentElement.lang, {
      dateStyle: 'medium', timeStyle: 'short', timeZone: 'UTC',
    }).format(new Date(event.start_datetime + 'Z')) + ' · ' + window.PNECLocale.t('Pacific Time');
  }
  let loading = false;
  async function refresh() {
    if (document.hidden || loading) return;
    loading = true;
    try { upcoming = await fetchPromotedEvents(); }
    catch { upcoming = []; }
    finally { loading = false; render(); }
  }
  refresh();
  document.addEventListener('visibilitychange', refresh);
  window.addEventListener('pnec:language-changed', render);
  window.setInterval(() => { render(); refresh(); }, 30000);
})();
