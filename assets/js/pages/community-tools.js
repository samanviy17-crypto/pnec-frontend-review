/* Extend existing pages with account-backed community features. */
(() => {
  const locale = window.PNECLocale;
  const dateTime = value => new Date(value).toLocaleString(document.documentElement.lang);
  const api = (...args) => window.pnecCommunityRequest(...args);
  const el = (tag, text, parent, translate = true) => {
    const node = document.createElement(tag);
    if (text !== undefined && translate) locale.text(node, text);
    else if (text !== undefined) {node.textContent = text; node.setAttribute('translate','no');}
    if (parent) parent.append(node);
    return node;
  };
  const status = parent => {const node = el('p', '', parent); node.setAttribute('role', 'status'); return node;};
  const section = (parent, title) => {const node = el('section', undefined, parent); el('h2', title, node); return node;};
  const button = (parent, title, action) => {
    const node = el('button', title, parent); node.type = 'button';
    node.addEventListener('click', async () => {
      node.disabled = true;
      try {await action();} catch(error) {const message = status(parent); locale.text(message, requestErrorKey(error)); message.className = 'community-error';}
      finally {node.disabled = false;}
    }); return node;
  };
  let fieldId = 0;
  const field = (form, name, title, type = 'text', options = {}) => {
    const group = form.classList.contains('pnec-preparedness-form')
      ? el('div', undefined, form) : form;
    if (group !== form && type === 'textarea') group.className = 'pnec-field-wide';
    const label = el('label', title, group);
    const input = el(type === 'textarea' ? 'textarea' : type === 'select' ? 'select' : 'input', undefined, group);
    input.id = 'community-field-' + (++fieldId);
    label.htmlFor = input.id;
    input.name = name;
    if (input.tagName === 'INPUT') input.type = type;
    input.required = options.required !== false;
    if (options.max) input.maxLength = options.max;
    if (type === 'number') { input.min = options.min || 1; input.max = options.limit || 1000000; input.step = 1; }
    if (type === 'select') {
      el('option', 'Choose…', input).value = '';
      (options.choices || []).forEach(([value, text]) => {el('option', text, input, name !== 'neighborhood_id').value = value;});
    }
    if (options.value !== undefined) input.value = options.value;
    return input;
  };
  const form = (parent, title, submit) => {
    const node = el('form', undefined, parent); const message = status(parent);
    const send = el('button', title); send.type = 'submit';
    node.addEventListener('submit', async event => {
      event.preventDefault(); send.disabled = true; locale.text(message,'Saving…');
      try {await submit(Object.fromEntries(new FormData(node))); locale.text(message,'Saved.');}
      catch(error) {locale.text(message, requestErrorKey(error)); message.className = 'community-error';}
      finally {send.disabled = false;}
    });
    // Add fields before the submit button, then call finish().
    node.finish = () => {
      const parent = node.classList.contains('pnec-preparedness-form') ? el('div', undefined, node) : node;
      if (parent !== node) parent.className = 'pnec-form-actions';
      parent.append(send);
    }; return node;
  };
  const numberData = (data, keys) => {keys.forEach(k => {data[k] = data[k] === '' ? null : Number(data[k]);}); return data;};
  let user = null, neighborhoods = [], identityFailure = null;
  const managing = () => user && ['coordinator', 'staff', 'admin'].includes(user.role);
  const staff = () => user && ['staff', 'admin'].includes(user.role);
  const neighborhoodField = (node, optional = false) => field(node, 'neighborhood_id', 'Neighborhood', 'select', {
    required: !optional, value: user?.neighborhood_id || '', choices: neighborhoods.map(n => [n.id, n.name])
  });
  const neighborhoodName = id => neighborhoods.find(n => n.id === id)?.name || 'Citywide';
  const loginNote = parent => {
    el('p', identityFailure ? `Your account could not be checked. ${identityFailure.message}` : 'Sign in to save and manage your information.', parent);
    const link = el('a', 'Log in to PNEC', parent);
    link.href = (window.PNEC_SITE_BASE || '') + '/pages/register.html?next=' + encodeURIComponent(location.pathname + location.hash) + '#login';
  };

  function preparednessSection(parent, feature, fallbackTitle, presentations) {
    const presentation = presentations[feature];
    const node = section(parent, presentation?.title || fallbackTitle);
    if (presentation?.description) el('p', presentation.description, node);
    return node;
  }

  async function household(parent, presentations) {
    const node = preparednessSection(parent, 'household', 'Your household plan', presentations);
    if (!user) return loginNote(node);
    const record = await api('/preparedness');
    const f = form(node, 'Save household plan', async data => {
      const saved = await api('/preparedness', 'PATCH', numberData(data, ['household_size']));
      window.dispatchEvent(new CustomEvent('pnec-household-saved', {detail:saved}));
    });
    f.className = 'pnec-preparedness-form';
    field(f, 'household_size', 'People in your household', 'number', {limit:50, value:record.household_size});
    field(f, 'meeting_point', 'Meeting point', 'text', {max:300, required:false, value:record.meeting_point});
    field(f, 'evacuation_plan', 'Household evacuation plan and access needs', 'textarea', {max:2000, required:false, value:record.evacuation_plan});
    f.finish(); el('p', 'Your plan is private to your account. Review your neighborhood resources before making a plan.', node);
  }

  async function quiz(parent, presentations) {
    const node = preparednessSection(parent, 'quiz', 'Preparedness assessment', presentations);
    node.id = 'preparedness-quiz';
    if (location.hash === '#preparedness-quiz') node.scrollIntoView({block: 'center'});
    if (!user) {loginNote(node); return;}
    const {questions} = await api('/preparedness/quiz');
    if (!Array.isArray(questions) || !questions.length) {el('p','No assessment questions are available yet.',node);return;}
    const result = status(node);
    const record = await api('/preparedness');
    const show = data => {
      result.replaceChildren();
      const score = el('span', undefined, result);
      locale.text(score, 'assessment.score', 'Preparedness score: {score}%', {score: data.score});
      for (const recommendation of data.recommendations.length ? data.recommendations : ['Review and practice your plan regularly.']) {
        result.append(document.createTextNode('\n'));
        el('span', recommendation, result);
      }
    };
    if (record.assessment) show(record.assessment);
    const f = form(node, 'Save assessment', async data => {
      const answers = Object.fromEntries(Object.entries(data).map(([k,v]) => [k, v === 'yes']));
      show(await api('/preparedness/quiz', 'POST', {answers}));
    });
    f.className = 'pnec-preparedness-form';
    questions.forEach(q => field(f, q.id, q.question, 'select', {choices:[['yes','Yes'],['no','No']], value:record.quiz_answers?.[q.id] === undefined ? '' : record.quiz_answers?.[q.id] ? 'yes' : 'no'}));
    f.finish();
  }

  async function tasks(parent) {
    const node = section(parent, 'Volunteer shifts and tasks');
    const shifts = await import('../cpt/shifts.js').catch(()=>null);
    const list = el('div', undefined, node);
    async function refresh() {
      const data = await api('/volunteer/tasks'); list.replaceChildren();
      if (!data.tasks.length) el('p', 'No shifts have been posted yet.', list);
      const options=shifts?.optionsFor(data.tasks);
      data.tasks.forEach((t,index) => {
        const card = el('article', undefined, list); el('h3', t.title, card, false); el('p', t.description, card, false);
        const details = el('p', undefined, card);
        locale.text(details, 'community.shiftDetails', '{date} · {neighborhood} · {slots}{closed}', () => ({
          date: dateTime(t.starts_at), neighborhood: neighborhoodName(t.neighborhood_id),
          slots: locale.t('community.slotsClaimed', '{claimed}/{capacity} slots claimed', {claimed: t.claimed_count, capacity: t.capacity}),
          closed: t.closed ? ' · ' + locale.t('Closed') : '',
        }));
        if(options) {
          const line=el('p',undefined,card);
          line.className='shift-eligibility';
          const {spots,reason}=options[index];
          locale.text(line,'cpt.Spots remaining: {n} · {state}','Spots remaining: {n} · {state}',()=>({n:spots,state:locale.t("cpt."+reason,reason)}));
        }
        if (user && t.signed_up) button(card, 'Cancel my signup', async () => {await api(`/volunteer/tasks/${t.id}/signup`, 'DELETE'); await refresh();});
        else if (user && !t.closed && t.claimed_count < t.capacity && new Date(t.starts_at) > new Date()) button(card, 'Claim a slot', async () => {await api(`/volunteer/tasks/${t.id}/signup`, 'POST', {}); await refresh();});
        if (managing() && (user.role !== 'coordinator' || user.neighborhood_id === t.neighborhood_id)) {
          const roster = el('p', undefined, card);
          el('span', 'Volunteers', roster);
          roster.append(': ');
          (t.volunteers || []).forEach((volunteer, index) => {
            if (index) roster.append(', ');
            el('bdi', `${volunteer.name} (${volunteer.email})`, roster, false);
          });
          button(card, t.closed ? 'Reopen shift' : 'Close shift', async () => {await api(`/volunteer/tasks/${t.id}`, 'PATCH', {closed:!t.closed}); await refresh();});
        }
      });
    }
    await refresh();
    if (!user) loginNote(node);
    if (managing()) {
      const f = form(node, 'Post a shift', async data => {
        data.starts_at = new Date(data.starts_at).toISOString();
        await api('/volunteer/tasks', 'POST', numberData(data, ['neighborhood_id','capacity'])); f.reset(); await refresh();
      });
      field(f, 'title', 'Task or shift title', 'text', {max:200});
      field(f, 'description', 'Details and meeting location', 'textarea', {max:2000, required:false});
      neighborhoodField(f, user.role !== 'coordinator');
      field(f, 'starts_at', 'Start date and time (your local time)', 'datetime-local');
      field(f, 'capacity', 'Available slots', 'number', {limit:1000}); f.finish();
    }
  }

  async function checkins(parent) {
    const node = section(parent, 'Resident well-being check-in');
    el('p', 'For immediate danger, call 911. These check-ins go to PNEC coordinators and are not monitored emergency dispatch. Each status includes its last update time.', node);
    if (!user) return loginNote(node);
    const list = el('div', undefined, node);
    async function refresh() {
      const data = await api('/check-ins'); list.replaceChildren();
      if (!data.check_ins.length) el('p', 'No check-ins to display.', list);
      data.check_ins.forEach(c => {
        const card = el('article', undefined, list);
        locale.text(el('h3', undefined, card), 'community.checkin', '{name}: {status}', () => ({
          name: c.name, status: locale.t(c.status === 'safe' ? 'Safe' : 'Need help'),
        }));
        locale.text(el('p', undefined, card), 'community.checkinDetails', '{neighborhood} · {updated}', () => ({
          neighborhood: neighborhoodName(c.neighborhood_id),
          updated: locale.t('community.updated', 'Updated {date}', {date: dateTime(c.updated_at)}),
        }));
        el('p', c.note, card, false);
      });
    }
    await refresh();
    if (!user.neighborhood_id) {el('p','Set your neighborhood in Account Settings before submitting a check-in.',node);const link=el('a','Open Account Settings',node);link.href=(window.PNEC_SITE_BASE || '')+'/pages/profile.html#account-settings';return;}
    const f = form(node, 'Update my status', async data => {await api('/check-ins', 'PUT', data); await refresh();});
    field(f, 'status', 'My status', 'select', {choices:[['safe','Safe'],['need_help','Need help']]});
    field(f, 'note', 'Details for your coordinator', 'textarea', {max:1000, required:false}); f.finish();
    button(node, 'Remove my check-in', async () => {await api('/check-ins', 'DELETE'); await refresh();});
  }

  async function hazards(parent) {
    const node = section(parent, 'Report a neighborhood hazard');
    node.id = 'hazard-reporting';
    if (location.hash === '#hazard-reporting') node.scrollIntoView({block: 'center'});
    el('p', 'Report non-emergency hazards for coordinator review. For immediate danger, call 911.', node);
    if (!user) return loginNote(node);
    const list = el('div', undefined, node);
    const categories = {tree:'Downed tree', route:'Blocked route', hydrant:'Damaged hydrant', other:'Other'};
    const actions = {open:'Mark open', reviewing:'Mark reviewing', resolved:'Mark resolved'};
    const filters = await import('../cpt/hazards.js').catch(()=>null);
    const applyFilters=filters?.controls(node,categories,actions,locale);
    node.append(list);
    async function refresh() {
      const data = await api('/hazards'); list.replaceChildren();
      if (!data.hazards.length) el('p', 'No hazard reports to display.', list);
      data.hazards.forEach(h => {
        const card = el('article', undefined, list);
        locale.text(el('h3', undefined, card), 'community.hazard', '{location} · {status}', () => ({
          location: h.location, status: locale.t(`community.hazardStatus.${h.status}`, h.status),
        }));
        locale.text(el('p', undefined, card), 'community.hazardDetails',
          '{neighborhood} · {category} · {name} · {date}', () => ({
            neighborhood: neighborhoodName(h.neighborhood_id),
            category: locale.t(categories[h.category] || 'Other'), name: h.name, date: dateTime(h.created_at),
          }));
        el('p', h.description, card, false);
        if (managing()) Object.keys(actions).filter(s => s !== h.status).forEach(s => button(card, actions[s], async () => {await api(`/hazards/${h.id}`, 'PATCH', {status:s}); await refresh();}));
      });
      applyFilters?.(data.hazards,list);
    }
    await refresh();
    const f = form(node, 'Submit hazard report', async data => {await api('/hazards', 'POST', numberData(data, ['neighborhood_id'])); f.reset(); await refresh();});
    neighborhoodField(f);
    field(f, 'category', 'Hazard type', 'select', {choices:Object.entries(categories)});
    field(f, 'location', 'Location', 'text', {max:300}); field(f, 'description', 'Description', 'textarea', {max:2000}); f.finish();
  }

  async function drives(parent) {
    const node = section(parent, 'Community supply drives');
    el('p', 'Pledges are promises of supplies. The goal tracker counts only deliveries confirmed by staff. Use the existing donation options below for monetary gifts.', node);
    const list = el('div', undefined, node);
    async function refresh() {
      const data = await api('/supply-drives'); list.replaceChildren();
      if (!data.drives.length) el('p', 'No supply drives have been posted yet.', list);
      for (const d of data.drives) {
        const card = el('article', undefined, list); el('h3', d.title, card, false); el('p', d.description, card, false);
        el('p', `${d.received} / ${d.goal} ${d.unit} received (${d.progress}%). ${d.pledged} ${d.unit} pledged, awaiting delivery.${d.closed ? ' Drive closed.' : ''}`, card);
        const progress = el('progress', undefined, card); progress.max = d.goal; progress.value = d.received; progress.setAttribute('aria-label', d.title + ' received supplies');
        if (user && !d.closed) {
          const f = form(card, 'Pledge supplies', async data => {await api(`/supply-drives/${d.id}/pledges`, 'POST', numberData(data, ['quantity'])); await refresh();});
          field(f, 'quantity', `Quantity (${d.unit})`, 'number'); f.finish();
        }
        if (user) {
          const {pledges} = await api(`/supply-drives/${d.id}/pledges`);
          pledges.forEach(p => {
            const row = el('p', `${p.name}: ${p.quantity} ${d.unit} · ${p.fulfilled ? 'Received' : 'Awaiting delivery'}`, card);
            if (staff() && !p.fulfilled) button(row, 'Confirm delivery received', async () => {await api(`/supply-pledges/${p.id}/receive`, 'PATCH', {}); await refresh();});
          });
        }
        if (staff()) button(card, d.closed ? 'Reopen drive' : 'Close drive', async () => {await api(`/supply-drives/${d.id}`, 'PATCH', {closed:!d.closed}); await refresh();});
      }
    }
    await refresh(); if (!user) loginNote(node);
    if (staff()) {
      const f = form(node, 'Create supply drive', async data => {await api('/supply-drives', 'POST', numberData(data, ['goal'])); f.reset(); await refresh();});
      field(f, 'title', 'Drive title', 'text', {max:200}); field(f, 'description', 'Requested supplies and delivery instructions', 'textarea', {max:2000});
      field(f, 'unit', 'Unit (e.g. kits, bottles)', 'text', {max:30}); field(f, 'goal', 'Goal quantity', 'number'); f.finish();
    }
  }

  async function weekly(parent) {
    const node = section(parent, 'This week: preparedness and community learning');
    node.id = 'weekly-preparedness';
    if (location.hash === '#weekly-preparedness') node.scrollIntoView();
    const data = await api('/preparedness/weekly?lang=' + encodeURIComponent(locale.language));
    const week = el('p', undefined, node);
    locale.text(el('span', undefined, week), 'community.weekOf', 'Week of {date}', {date: data.week_start});
    if (data.risk_available || data.tips.length) week.append(' · ');
    if (data.risk_available) {
      const threats = {general: 'General', fire: 'Wildfire', flood: 'Flood', heat: 'Heat'};
      locale.text(el('span', undefined, week), 'community.threatFocus', '{threat} focus', () => ({
        threat: locale.language === 'en' ? data.threat : locale.t(threats[data.threat] || 'General'),
      }));
      if (data.risk_is_stale) {
        week.append(' (');
        locale.text(el('span', undefined, week), 'Cached risk data', 'cached risk data');
        week.append(')');
      }
    } else if (data.tips.length) {
      el('span', 'Live risk data unavailable; showing general preparedness tips.', week);
    }
    for (const tip of data.tips) {
      const card = el('article', undefined, node);
      el('h3', tip.title, card, false).lang = tip.language || 'en';
      el('p', tip.body, card, false).lang = tip.language || 'en';
      if (typeof tip.source_url === 'string' && /^https:\/\//i.test(tip.source_url)) {
        el('a', 'Tip source', card).href = tip.source_url;
      }
    }
    if (!data.events.length) el('p', 'No community learning events scheduled for the next seven days.', node);
    data.events.forEach(e => {const card = el('article', undefined, node); el('h3', e.title, card, false); el('p', `${new Date(e.date).toLocaleString()} · ${e.location || ''}`, card); el('p', e.description || '', card, false);});
  }

  async function tipsAdmin(parent) {
    if (!staff()) return;
    const endpoint = '/preparedness/weekly/manage';
    const node = section(parent, 'Manage weekly preparedness tips');
    const list = el('div', undefined, node);
    const editor = el('div', undefined, node);
    const languages = [['es','Español'],['hi','हिन्दी'],['ko','한국어'],['ar','العربية'],['zh','普通话']];
    const threats = [['general','General'],['fire','Wildfire'],['flood','Flood'],['heat','Heat']];

    function showEditor(tip = {}) {
      editor.replaceChildren();
      const f = form(editor, 'Save weekly tip', async data => {
        const translations = {};
        for (const [lang] of languages) {
          const title = data[lang + '-title'].trim();
          const body = data[lang + '-body'].trim();
          if (title || body) translations[lang] = {title,body};
          delete data[lang + '-title'];
          delete data[lang + '-body'];
        }
        data.translations = translations;
        data.published = data.published === 'published';
        const saved = await api(tip.id ? endpoint + '/' + tip.id : '/preparedness/weekly',
          tip.id ? 'PATCH' : 'POST', data);
        tip = saved;
        try { await refresh(); }
        catch { locale.text(status(list), 'Saved. Reload to refresh the weekly tip list.'); }
      });
      f.className = 'pnec-preparedness-form';
      field(f, 'title', 'Title', 'text', {max:200, value:tip.title || ''});
      field(f, 'body', 'Tip', 'textarea', {max:3000, value:tip.body || ''});
      field(f, 'week_start', 'Week starting Monday', 'date', {value:tip.week_start || ''});
      field(f, 'threat', 'Show when this threat is active', 'select', {choices:threats, value:tip.threat || 'general'});
      field(f, 'published', 'Publishing status', 'select', {
        choices:[['draft','Draft'],['published','Publish in selected week']], value:tip.published ? 'published' : 'draft'
      });
      field(f, 'source_url', 'HTTPS guidance source', 'url', {max:500, required:false, value:tip.source_url || ''});
      for (const [lang,name] of languages) {
        const title = field(f, lang + '-title', '', 'text',
          {max:200, required:false, value:tip.translations?.[lang]?.title || ''});
        const body = field(f, lang + '-body', '', 'textarea',
          {max:3000, required:false, value:tip.translations?.[lang]?.body || ''});
        for (const [input, kind] of [[title, 'Title'], [body, 'Tip']]) {
          locale.text(input.labels[0], 'weekly.translationField', '{language} · {kind}', () => ({
            language: name, kind: locale.t(kind),
          }));
        }
        title.lang = body.lang = lang;
        title.dir = body.dir = 'auto';
      }
      f.finish();
      const preview = el('section', undefined, editor);
      preview.hidden = true;
      el('h3', 'Weekly tip preview', preview);
      const content = el('div', undefined, preview);
      const show = () => {
        content.replaceChildren();
        const data = new FormData(f);
        for (const [lang, name] of [['en','English'], ...languages]) {
          const title = data.get(lang === 'en' ? 'title' : lang + '-title').trim();
          const body = data.get(lang === 'en' ? 'body' : lang + '-body').trim();
          if (!title && !body) continue;
          const article = el('article', undefined, content);
          article.lang = lang;
          article.dir = 'auto';
          el('h4', name, article, false);
          el('p', title, article, false);
          el('p', body, article, false);
        }
        if (!content.childElementCount) el('p', 'Enter tip text to preview.', content);
      };
      button(editor, 'Preview weekly tip', () => {
        preview.hidden = false;
        show();
      });
      f.addEventListener('input', () => { if (!preview.hidden) show(); });
    }

    async function refresh() {
      const {tips} = await api(endpoint);
      list.replaceChildren();
      button(list, 'Create weekly tip', () => showEditor());
      for (const tip of tips) {
        const row = el('article', undefined, list);
        el('h3', tip.title, row, false);
        locale.text(el('p', undefined, row), 'weekly.listStatus', '{date} · {status}', () => ({
          date: tip.week_start, status: locale.t(tip.published ? 'Publish in selected week' : 'Draft'),
        }));
        button(row, 'Edit weekly tip', () => {
          showEditor(tip);
          editor.querySelector('input').focus();
        });
      }
    }
    await refresh();
  }

  async function feedback(parent) {
    const node = section(parent, 'Community FAQ feedback');
    el('p', 'Search PNEC FAQs, rate an answer, or send a question to the existing staff queue.', node);
    const list = el('div', undefined, node);
    const f = form(node, 'Search FAQs', async data => {
      const results = await searchFaqItems(data.q); list.replaceChildren();
      if (!results.length) el('p', 'No matching answers. Submit your question below.', list);
      results.forEach(item => {
        const card = el('article', undefined, list); el('h3', item.question, card, false); el('p', item.answer, card, false);
        const voted = status(card);
        const vote = async helpful => {await submitFaqHelpfulVote(item.id, helpful); voted.textContent = 'Thank you for your feedback.';};
        button(card, 'Helpful', () => vote(true)); button(card, 'Not helpful', () => vote(false));
      });
    }); field(f, 'q', 'Search question', 'text', {max:255}); f.finish();
    const question = form(node, 'Send question to staff', async data => {await submitUserQuestion(data); question.reset();});
    field(question, 'display_name', 'Name', 'text', {max:100, value:user?.display_name || ''});
    field(question, 'email', 'Email for a reply', 'email', {max:254, value:user?.email || ''});
    field(question, 'question_text', 'Your unanswered question (at least 10 characters)', 'textarea', {max:4000}); question.finish();
  }

  async function language(parent) {
    const node = section(parent, 'Preparedness information');
    const copy = {
      en: {title:'Emergency preparedness', body:'Review your household kit and evacuation plan. Find your neighborhood for local resources. Risk Watch displays wildfire, flood and heat levels. Follow official local emergency alerts and evacuation instructions.', risk:'Risk Watch', fire:'Wildfire', flood:'Flood', heat:'Heat', unavailable:'Live risk data unavailable.', links:['Household checklist','Neighborhood and evacuation resources','Preparedness resources'], bot:'Helper Bot will respond in English.'},
      es: {title:'Preparación para emergencias', body:'Revise el kit y el plan de evacuación de su hogar. Busque su vecindario para consultar los recursos locales. Risk Watch muestra los niveles de riesgo de incendio, inundación y calor. Siga las alertas oficiales locales y las instrucciones de evacuación.', risk:'Riesgos actuales', fire:'Incendio', flood:'Inundación', heat:'Calor', unavailable:'Los datos de riesgo actuales no están disponibles.', links:['Lista de preparación del hogar','Recursos del vecindario y de evacuación','Recursos de preparación'], bot:'Helper Bot responderá en español.'},
      tl: {title:'Paghahanda sa emerhensiya', body:'Suriin ang emergency kit at plano sa paglikas ng inyong sambahayan. Hanapin ang inyong kapitbahayan para sa lokal na impormasyon. Ipinapakita ng Risk Watch ang panganib ng sunog, baha at init. Sundin ang opisyal na lokal na mga alerto at tagubilin sa paglikas.', risk:'Kasalukuyang panganib', fire:'Sunog', flood:'Baha', heat:'Init', unavailable:'Hindi available ang kasalukuyang datos ng panganib.', links:['Checklist ng sambahayan','Impormasyon ng kapitbahayan at paglikas','Mga sanggunian sa paghahanda'], bot:'Sasagot ang Helper Bot sa Tagalog.'}
    };
    const i18n = await import('../chatbot/i18n.js');
    const languageNames = [['en','English'],['es','Español'],['hi','हिन्दी'],['ko','한국어'],['ar','العربية'],['zh','普通话'],['tl','Tagalog']];
    const selector = field(node, 'language', 'Language', 'select', {
      choices:languageNames, value:i18n.getLang() === 'tl' ? 'tl' : locale.language
    });
    for (const option of selector.options) if (option.value) option.lang = option.value === 'tl' ? 'fil' : option.value;
    const blockSelect = field(node, 'selected_neighborhood', 'Neighborhood', 'select', {
      required:false, value:user?.neighborhood_id || '', choices:neighborhoods.map(n => [n.id,n.name])
    });
    const content = el('div', undefined, node);
    let risk = null;
    const levels = {en:{LOW:'Low',MODERATE:'Moderate',HIGH:'High',CRITICAL:'Critical'},es:{LOW:'Bajo',MODERATE:'Moderado',HIGH:'Alto',CRITICAL:'Crítico'},tl:{LOW:'Mababa',MODERATE:'Katamtaman',HIGH:'Mataas',CRITICAL:'Kritikal'}};
    const render = () => {
      const lang = selector.value || 'en';
      const authored = copy[lang];
      const translate = value => authored ? value : locale.t(value);
      const text = authored || copy.en;
      content.replaceChildren();
      content.lang = lang;
      for (const [tag, value] of [['h3', text.title], ['p', text.body]]) {
        const child = el(tag, undefined, content);
        if (authored) { child.lang = lang; child.textContent = value; }
        else locale.text(child, value);
      }
      const block = neighborhoods.find(n => String(n.id) === blockSelect.value);
      if (block) {
        const labels = ({en:['Neighborhood','Evacuation zone','Coordinator','Not listed'],es:['Vecindario','Zona de evacuación','Coordinador','No indicado'],tl:['Kapitbahayan','Sona ng paglikas','Koordinator','Walang nakalista']}[lang] || ['Neighborhood','Evacuation zone','Coordinator','Not listed']).map(translate);
        const line = el('p', undefined, content);
        for (const [label, value] of [
          [labels[0], block.name], [labels[1], block.zone || labels[3]],
          [labels[2], [block.coordinator_name || labels[3], block.coordinator_email].filter(Boolean).join(' ')],
        ]) {
          line.append(label, ': ');
          el('bdi', value, line, false);
          line.append(' · ');
        }
        line.lastChild.remove();
      }
      const riskLevels = levels[lang] || levels.en;
      const riskLabel = hazard => translate(riskLevels[risk[hazard + '_level']] || '—');
      const riskLine = risk
        ? `${translate(text.risk)}: ${translate(text.fire)}: ${riskLabel('fire')}; ${translate(text.flood)}: ${riskLabel('flood')}; ${translate(text.heat)}: ${riskLabel('heat')}. ${risk.updated_at || ''}${risk.is_stale ? ' (' + translate('Cached') + ')' : ''}`
        : translate(text.unavailable);
      el('p', riskLine, content, false);
      const paths = ['/pages/checklist.html','/pages/find-your-neighborhood.html','/pages/preparedness-resources.html'];
      text.links.forEach((label,index) => {
        const p = el('p', undefined, content);
        const link = el('a', undefined, p);
        if (authored) { link.lang = lang; link.textContent = label; }
        else locale.text(link, label);
        link.href = (window.PNEC_SITE_BASE || '') + paths[index];
      });
      const bot = el('p', undefined, content);
      if (authored) { bot.lang = lang; bot.textContent = text.bot; }
      else locale.text(bot, 'helper.followsLanguage', 'Helper Bot follows the selected language.');
    };
    selector.addEventListener('change', () => {
      const language = selector.value || 'en';
      i18n.setLang(language);
      if (language !== 'tl') window.PNECPreferences.update({language});
      render();
    });
    window.addEventListener('pnec:language-changed', event => {selector.value = event.detail; render();});
    blockSelect.addEventListener('change', render);
    render();
    try {risk = await api('/risk'); render();} catch (_) { /* show unavailable */ }
  }

  async function coordination(parent) {
    if (!managing()) {const node = section(parent, 'Neighborhood coordination'); loginNote(node); return;}
    const node = section(parent, 'Neighborhood coordination');
    if (user.role === 'coordinator') {
      locale.text(el('p', undefined, node), 'community.reportsFor', 'Reports for {name}.', {
        name: neighborhoodName(user.neighborhood_id),
      });
    } else {
      el('p', 'Reports across all neighborhoods.', node);
    }
    await checkins(node); await hazards(node);
    if (staff()) {
      const feedback = section(node, 'FAQ answers needing review');
      const data = await api('/faq/feedback');
      if (!data.feedback.length) el('p', 'No FAQ votes yet.', feedback);
      data.feedback.forEach(row => el('p', `${row.question}: ${row.not_helpful} not helpful out of ${row.votes} votes.`, feedback));
    }
  }

  async function init() {
    const roots = [...document.querySelectorAll('[data-community-tools]')];
    if (!roots.length) return;
    try { user = await fetchCurrentUser({strict:true}); } catch (error) {identityFailure=error;}
    try { neighborhoods = await fetchNeighborhoodsForSelect(); } catch (_) { /* individual tools show their scoped errors */ }
    const builders = {household, quiz, tasks, checkins, hazards, drives, weekly, feedback, language, coordination, 'tips-admin':tipsAdmin};
    for (const root of roots) {
      const presentations = Object.fromEntries(
        Array.from(root.querySelectorAll('template[data-preparedness-presentation]'), node =>
          [node.dataset.preparednessPresentation, {title: node.dataset.title, description: node.dataset.description}])
      );
      root.replaceChildren();
      for (const name of root.dataset.communityTools.split(' ')) {
        try {await builders[name]?.(root, presentations);} catch(error) {const message = status(root); locale.text(message, 'Could not load this tool. Reload to try again.'); message.className = 'community-error'; message.setAttribute('role','alert'); button(root,'Reload these tools',()=>location.reload());}
      }
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
