(() => {
  const hero = document.querySelector('.pnec-hero');
  if (!hero) return;
  const photos = [...hero.querySelectorAll('.pnec-hero-backgrounds img')];
  const pause = hero.querySelector('.pnec-hero-pause');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let index = 0, paused = false, timer;
  function start() {
    clearInterval(timer);
    const motionOff = reduced.matches || document.documentElement.dataset.appearanceMotion === 'true';
    pause.hidden = motionOff;
    window.PNECLocale.text(pause.querySelector('[data-photo-action]'), paused ? 'Resume background photos' : 'Pause background photos');
    pause.querySelector('.pnec-photo-pause-icon').hidden = paused;
    pause.querySelector('.pnec-photo-play-icon').hidden = !paused;
    if (!paused && !motionOff && !document.hidden) {
      // Static and reduced-motion views only need the visible photograph.
      for (const photo of photos) {
        if (photo.dataset.src && !photo.hasAttribute('src')) photo.src = photo.dataset.src;
      }
      timer = setInterval(() => {
        if (reduced.matches || document.documentElement.dataset.appearanceMotion === 'true' || document.hidden) {
          start();
          return;
        }
        // Sequential cycling guarantees three distinct photos with no adjacent repeat.
        let next = (index + 1) % photos.length;
        while (next !== index && !(photos[next].complete && photos[next].naturalWidth)) {
          next = (next + 1) % photos.length;
        }
        if (next === index) return;
        photos[index].classList.remove('is-current');
        index = next;
        photos[index].classList.add('is-current');
      }, 8000);
    }
  }
  pause.addEventListener('click', () => { paused = !paused; start(); });
  document.addEventListener('visibilitychange', start);
  reduced.addEventListener('change', start);
  window.addEventListener('pnec:appearance-changed', start);
  start();
  // Keep the static, sourced tip until the API supplies usable published content.
  const content = document.getElementById('weekly-tip-content');
  const source = document.getElementById('weekly-tip-source');
  const heading = document.getElementById('weekly-tip-heading');
  const base = (location.hostname === 'localhost' || location.hostname === '127.0.0.1') ? (window.PNEC_API_BASE || `http://${location.hostname}:8425`) : window.PNEC_API_BASE;
  const originalContent = [...content.childNodes];
  const originalSource = [...source.childNodes];
  const readMore = document.getElementById('weekly-tip-more');
  let tipRequest = 0;
  async function loadTip() {
    const ownRequest = ++tipRequest;
    const language = window.PNECLocale.language;
    const url = new URL(base + '/api/preparedness/weekly');
    if (language !== 'en') url.searchParams.set('lang', language);
    try {
      const response = await fetch(url, {credentials:'omit', signal:AbortSignal.timeout(10000)});
      if (!response.ok) throw new Error();
      const data = await response.json();
      const tip = Array.isArray(data.tips) && data.tips.find(item =>
        typeof item?.title === 'string' && item.title.trim() && typeof item.body === 'string' && item.body.trim());
      if (!tip) throw new Error();
      if (ownRequest !== tipRequest) return;
      window.PNECLocale.text(heading, "This week's preparedness tip");
      const title = document.createElement('h3');
      const body = document.createElement('p');
      title.lang = body.lang = tip.language || 'en';
      title.textContent = tip.title;
      body.textContent = tip.body;
      content.replaceChildren(title, body);
      const published = document.createElement('span');
      if (/^\d{4}-\d{2}-\d{2}$/.test(data.week_start)) {
        window.PNECLocale.text(published, 'tip.published.week',
          'PNEC guidance for the week of {date}. No live conditions or alerts.', {date: data.week_start});
      } else {
        window.PNECLocale.text(published, 'tip.published', 'PNEC preparedness guidance. No live conditions or alerts.');
      }
      source.replaceChildren(published);
      if (typeof tip.source_url === 'string' && /^https:\/\//i.test(tip.source_url)) {
        const link = document.createElement('a');
        link.href = tip.source_url;
        window.PNECLocale.text(link, 'Tip source');
        source.append(' ', link);
      }
      readMore.hidden = data.tips.length < 2;
    } catch {
      if (ownRequest !== tipRequest) return;
      window.PNECLocale.text(heading, 'Preparedness tip');
      content.replaceChildren(...originalContent);
      source.replaceChildren(...originalSource);
      window.PNECLocale.scanStatic(content);
      window.PNECLocale.scanStatic(source);
      readMore.hidden = true;
    }
  }
  window.addEventListener('pnec:language-changed', loadTip);
  loadTip();
})();
