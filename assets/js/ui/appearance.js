// PNEC browser-local preferences. OCS preset/swatch and live-preview concepts;
// no OCS account endpoints, Google Translate cookies, or unrelated business logic.
(() => {
  const key = 'pnec_appearance_v1';
  // A missing scheme is light. Only a saved, explicit system setting follows the OS.
  const defaults = {savedThemes:[],primaryColor:'',secondaryColor:'',theme:'light',preset:'site-default',background:'plain',font:'sans',size:'standard',button:'rounded',spacing:false,motion:false,bgColor:'',textColor:'',accentColor:'',language:'en',audio:{enabled:false,voice:'',voices:{},rate:1,pitch:1,volume:1}};
  const presets = ['site-default','midnight','light','green','sepia','cyberpunk','ocean','sunset'];
  const choices = {theme:['system','light','dark'],preset:presets,background:['plain','soft','grid'],font:['sans','serif','mono'],size:['standard','large','extra'],button:['rounded','square','pill'],language:window.PNECLocale.languages};
  const root = document.documentElement;
  const system = matchMedia('(prefers-color-scheme: dark)');
  const colors = {primaryColor:'--pnec-brand',secondaryColor:'--pnec-secondary',bgColor:'--pnec-bg',textColor:'--pnec-text',accentColor:'--pnec-accent'};
  const colorKeys = Object.keys(colors);
  const isHex = value => typeof value === 'string' && /^#[0-9a-f]{6}$/i.test(value);
  const readColors = value => Object.fromEntries(colorKeys.filter(name => isHex(value[name])).map(name => [name,value[name]]));
  const numeric = (value, min, max, fallback) => typeof value === 'number' && Number.isFinite(value) ? Math.min(max, Math.max(min, value)) : fallback;
  function sanitize(value) {
    const clean = {...defaults, audio:{...defaults.audio}};
    if (!value || typeof value !== 'object') return clean;
    Object.keys(choices).forEach(name => { if (choices[name].includes(value[name])) clean[name] = value[name]; });
    ['spacing','motion'].forEach(name => {clean[name] = value[name] === true;});
    Object.assign(clean, readColors(value));
    if (Array.isArray(value.savedThemes)) {
      clean.savedThemes = value.savedThemes.filter(item => item && typeof item.id === 'string' &&
        typeof item.name === 'string' && item.name.trim() && item.colors &&
        colorKeys.every(name => isHex(item.colors[name])) && isReadable(item.colors))
        .map(item => ({id:item.id, name:item.name.trim().slice(0,60), colors:readColors(item.colors)}));
    }
    const a = value.audio;
    if (a && typeof a === 'object') clean.audio = {enabled:a.enabled === true,voice:typeof a.voice === 'string' ? a.voice.slice(0,200) : '',rate:numeric(a.rate,.5,2,1),pitch:numeric(a.pitch,.5,2,1),volume:numeric(a.volume,0,1,1)};
    if (a?.voices && typeof a.voices === 'object') {
      clean.audio.voices = Object.fromEntries(choices.language
        .filter(lang => typeof a.voices[lang] === 'string')
        .map(lang => [lang,a.voices[lang].slice(0,200)]));
    } else {
      clean.audio.voices = clean.audio.voice ? {[clean.language]:clean.audio.voice} : {};
    }
    return clean;
  }
  let current;
  try { current = sanitize(JSON.parse(localStorage.getItem(key))); } catch { current = sanitize(null); }
  // OCS live-preview readability math (WCAG relative luminance).
  function luminance(hex) {
    const rgb = hex.match(/[a-f\d]{2}/gi).map(part => {const c = parseInt(part,16)/255; return c <= .04045 ? c/12.92 : ((c+.055)/1.055)**2.4;});
    return .2126*rgb[0] + .7152*rgb[1] + .0722*rgb[2];
  }
  function contrast(a,b) {const x=luminance(a), y=luminance(b); return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);}
  function checkContrast(p) {
    return {
      text: Math.min(contrast(p.bgColor,p.textColor), contrast(p.secondaryColor,p.textColor)),
      accent: Math.min(contrast(p.bgColor,p.accentColor), contrast(p.secondaryColor,p.accentColor))
    };
  }
  function isReadable(p) {
    const {text,accent} = checkContrast(p);
    return text >= 4.5 && accent >= 4.5;
  }
  const ink = fill => contrast(fill,'#ffffff') >= 4.5 ? '#ffffff' : '#000000';
  const colorHex = value => {
    if (/^#[0-9a-f]{6}$/i.test(value)) return value;
    if (/^#[0-9a-f]{3}$/i.test(value)) return '#' + value.slice(1).split('').map(c => c+c).join('');
    const rgb = value.match(/\d+/g); return rgb?.length >= 3 ? '#' + rgb.slice(0,3).map(n => (+n).toString(16).padStart(2,'0')).join('') : '#10213a';
  };
  function palette() {const css = getComputedStyle(root); return Object.fromEntries(Object.entries(colors).map(([key,prop]) => [key,colorHex(css.getPropertyValue(prop).trim())]));}
  function mergePalette(overrides, base) {
    return {...base, secondaryColor:overrides.bgColor || base.secondaryColor, ...overrides};
  }
  function apply() {
    ['theme','preset','background','font','size','button','spacing','motion'].forEach(name => {root.dataset['appearance' + name[0].toUpperCase() + name.slice(1)] = String(current[name]);});
    root.dataset.appearanceResolved = current.theme === 'system' ? (system.matches ? 'dark' : 'light') : current.theme;
    // Hex-only palette tokens are shared by the page, floating controls and preview.
    colorKeys.forEach(name => root.style.removeProperty(colors[name]));
    ['--pnec-surface','--pnec-muted','--pnec-brand-ink','--pnec-action-fill','--pnec-action-ink']
      .forEach(prop => root.style.removeProperty(prop));
    const custom = readColors(current);
    const p = mergePalette(custom, palette());
    if (Object.keys(custom).length && isReadable(p)) {
      Object.entries(custom).forEach(([name,value]) => root.style.setProperty(colors[name],value));
      if (custom.bgColor) {
        root.style.setProperty('--pnec-surface',p.bgColor);
        root.style.setProperty('--pnec-secondary',p.secondaryColor);
      }
      if (custom.textColor) root.style.setProperty('--pnec-muted',p.textColor);
    } else {
      colorKeys.forEach(name => { current[name] = ''; });
    }
    const applied = palette();
    root.style.setProperty('--pnec-brand-ink',ink(applied.primaryColor));
    if (current.accentColor || current.preset !== 'site-default') {
      root.style.setProperty('--pnec-action-fill',applied.accentColor);
      root.style.setProperty('--pnec-action-ink',ink(applied.accentColor));
    }
    window.PNECLocale.setLanguage(current.language);
    window.dispatchEvent(new CustomEvent('pnec:appearance-changed', {detail:structuredClone(current)}));
  }
  function save(statusId='appearance-status', message='Preferences saved in this browser.') {
    apply();
    try {localStorage.setItem(key,JSON.stringify(current));}
    catch {message = 'Preferences applied for this page. Browser storage is unavailable.';}
    const status=document.getElementById(statusId); if (status) window.PNECLocale.text(status,message);
  }
  let form, colorDraft = {}, selectedTheme = '';
  let accountThemes = [], accountReady = false, accountBusy = false, pendingAccountId;
  let accountGeneration = 0;
  const accountPrefix = 'account:';
  const accountSelection = () => selectedTheme.startsWith(accountPrefix);
  const availableThemes = () => [...current.savedThemes, ...accountThemes];
  function themeRequest(id = '', method = 'GET', data) {
    return window.pnecCommunityRequest('/preferences/themes' + (id ? '/' + id : ''), method, data);
  }
  async function loadAccountThemes() {
    const generation = ++accountGeneration;
    try {
      const response = await themeRequest();
      if (generation !== accountGeneration || !Array.isArray(response?.themes)) return;
      accountThemes = sanitize({savedThemes:response.themes.map(item => ({
        ...item, id:accountPrefix + item.id
      }))}).savedThemes;
      accountReady = true;
      syncThemeList();
    } catch (error) {
      if (generation === accountGeneration && error.status !== 401 && typeof readCachedAuthUser === 'function' && readCachedAuthUser()) {
        window.PNECLocale.text(document.getElementById('account-theme-status'),
          'Account themes could not be loaded. Reload to retry.');
      }
    }
  }
  function refreshThemeAccount() {
    if (!form) return;
    if (accountSelection()) {
      selectedTheme = '';
      colorDraft = {};
      document.getElementById('appearance-theme-name').value = '';
    }
    accountReady = false;
    accountThemes = [];
    accountBusy = false;
    pendingAccountId = null;
    sync();
    loadAccountThemes();
  }
  const translate = key => window.PNECLocale.t(key);
  const contrastError = 'Colors need at least 4.5:1 text and accent contrast against the background and secondary colors.';
  function report(message) {
    window.PNECLocale.text(document.getElementById('appearance-status'), message);
  }
  function syncThemeList() {
    const select = document.getElementById('appearance-saved-theme');
    select.querySelectorAll('optgroup').forEach(group => group.remove());
    for (const [label,themes] of [['This browser',current.savedThemes], ['Your account',accountThemes]]) {
      if (!themes.length) continue;
      const group = document.createElement('optgroup');
      group.label = translate(label);
      for (const theme of themes) {
        const option = new Option(theme.name,theme.id);
        option.translate = false;
        group.append(option);
      }
      select.append(group);
    }
    if (!availableThemes().some(theme => theme.id === selectedTheme)) selectedTheme = '';
    select.value = selectedTheme;
    select.disabled = accountBusy;
    const accountButton = document.getElementById('appearance-save-account-theme');
    accountButton.hidden = !accountReady;
    accountButton.disabled = accountBusy;
    document.getElementById('appearance-save-theme').disabled = accountBusy || accountSelection();
    document.getElementById('appearance-delete-theme').disabled = accountBusy || !selectedTheme;
  }
  function syncPreview() {
    const preview = document.querySelector('.pnec-live-preview');
    const overrides = {...readColors(current), ...colorDraft};
    const p = mergePalette(overrides,palette());
    preview.removeAttribute('style');
    if (Object.keys(colorDraft).length) {
      colorKeys.forEach(name => preview.style.setProperty(colors[name],p[name]));
      preview.style.setProperty('--pnec-brand-ink',ink(p.primaryColor));
      if (overrides.accentColor || current.preset !== 'site-default') {
        preview.style.setProperty('--pnec-action-fill',p.accentColor);
        preview.style.setProperty('--pnec-action-ink',ink(p.accentColor));
      }
    }
    colorKeys.forEach(name => {form.elements.namedItem(name).value=p[name];});
    const {text,accent} = checkContrast(p);
    const ratios = window.PNECLocale.t('theme-contrast-ratios', 'Text {text}:1 · Accent {accent}:1', {
      text:text.toFixed(2), accent:accent.toFixed(2)
    });
    document.getElementById('appearance-contrast').textContent = ratios + ' · ' +
      translate(isReadable(p) ? 'Good contrast.' : 'Choose more distinct colors.');
  }
  function sync() {
    if (!form) return;
    Object.keys(choices).concat(['spacing','motion']).forEach(name => {const control=form.elements.namedItem(name); if (control) {if (control.type==='checkbox') control.checked=current[name]; else control.value=current[name];}});
    syncPreview();
    syncThemeList();
    const defaultActive = current.theme === defaults.theme && current.background === defaults.background
      && !Object.keys(colors).some(name => current[name]);
    document.querySelectorAll('[data-theme]').forEach(button => {
      const active = button.dataset.theme === current.preset &&
        (current.preset !== 'site-default' || defaultActive);
      button.setAttribute('aria-pressed', String(active));
    });
    document.getElementById('site-language').value=current.language;
  }
  // Used by the separate language/audio controllers without exposing account data.
  window.PNECPreferences = {get:()=>structuredClone(current), savedThemeCount:()=>current.savedThemes.length, update(patch,status){current=sanitize({...current,...patch});save(status);sync();},contrast};
  apply();
  system.addEventListener('change',()=>{apply();sync();});
  window.addEventListener('pageshow',event=>{if (event.persisted) refreshThemeAccount();});
  window.addEventListener('storage',event=>{
    if (event.key === 'pnec_token') refreshThemeAccount();
    if(event.key!==key && event.key!==null)return;colorDraft={};selectedTheme='';const name=document.getElementById('appearance-theme-name');if(name)name.value='';try {current=sanitize(JSON.parse(event.newValue));}catch {current=sanitize(null);}apply();sync();});
  document.addEventListener('DOMContentLoaded',()=>{
    apply(); form=document.getElementById('pnec-appearance-form'); if (!form)return;
    sync();
    loadAccountThemes();
    document.querySelectorAll('[data-theme]').forEach(button=>button.addEventListener('click',()=>{
      colorDraft={};
      selectedTheme='';
      themeName.value='';
      current.preset=button.dataset.theme;
      current.theme=['site-default','light','sepia','sunset'].includes(current.preset)?'light':'dark';
      if (current.preset === 'site-default') current.background = defaults.background;
      current.font=current.preset==='sepia'?'serif':current.preset==='cyberpunk'?'mono':'sans';
      Object.keys(colors).forEach(name=>{current[name]='';});save();sync();
    }));
    form.addEventListener('input',event=>{
      const name=event.target.name;
      if (!Object.hasOwn(colors,name)) return;
      colorDraft[name] = event.target.value;
      syncPreview();
    });
    const themeName = document.getElementById('appearance-theme-name');
    themeName.addEventListener('keydown',event=>{
      if (event.key === 'Enter' && !event.isComposing) {
        event.preventDefault();
        document.getElementById(accountSelection() ? 'appearance-save-account-theme' : 'appearance-save-theme').click();
      }
    });
    document.getElementById('appearance-saved-theme').addEventListener('change',event=>{
      selectedTheme = event.target.value;
      const theme = availableThemes().find(item => item.id === selectedTheme);
      colorDraft = theme ? {...theme.colors} : {};
      themeName.value = theme?.name || '';
      sync();
    });
    async function saveNamedTheme(toAccount) {
      const name = themeName.value.trim();
      if (!name) {
        report('Enter a name for this theme.');
        themeName.focus();
        return;
      }
      const draft = mergePalette(colorDraft,palette());
      if (!isReadable(draft)) {
        report(contrastError);
        return;
      }
      if (toAccount) {
        const generation = accountGeneration;
        const existing = accountSelection() ? selectedTheme.slice(accountPrefix.length) : null;
        const id = existing || (pendingAccountId ||= crypto.randomUUID());
        accountBusy = true;
        syncThemeList();
        try {
          const saved = await themeRequest(id, 'PUT', {name,colors:draft});
          if (generation !== accountGeneration) return;
          const theme = {...saved,id:accountPrefix + saved.id};
          if (!existing) pendingAccountId = null;
          accountThemes = accountThemes.filter(item => item.id !== theme.id).concat(theme);
          selectedTheme = theme.id;
        } catch (error) {
          if (generation === accountGeneration) report(requestErrorKey(error, 'Account theme could not be saved. Try again.'));
          return;
        } finally {
          if (generation === accountGeneration) {
            accountBusy = false;
            syncThemeList();
          }
        }
      } else if (selectedTheme) {
        current.savedThemes = current.savedThemes.map(theme =>
          theme.id === selectedTheme ? {...theme,name,colors:draft} : theme);
      } else {
        selectedTheme = String(Date.now()) + '-' + Math.random().toString(36).slice(2);
        current.savedThemes.push({id:selectedTheme,name,colors:draft});
      }
      Object.assign(current,draft);
      colorDraft = {};
      save('appearance-status','Named theme saved and applied.');
      sync();
    }
    document.getElementById('appearance-save-theme').addEventListener('click',()=>saveNamedTheme(false));
    document.getElementById('appearance-save-account-theme').addEventListener('click',()=>saveNamedTheme(true));
    document.getElementById('appearance-delete-theme').addEventListener('click',async ()=>{
      if (accountSelection()) {
        const generation = accountGeneration;
        const id = selectedTheme;
        accountBusy = true;
        syncThemeList();
        try {
          await themeRequest(id.slice(accountPrefix.length), 'DELETE');
          if (generation !== accountGeneration) return;
          accountThemes = accountThemes.filter(theme => theme.id !== id);
        } catch {
          if (generation === accountGeneration) report('Account theme could not be deleted. Try again.');
          return;
        } finally {
          if (generation === accountGeneration) {
            accountBusy = false;
            syncThemeList();
          }
        }
      } else {
        current.savedThemes = current.savedThemes.filter(theme => theme.id !== selectedTheme);
      }
      selectedTheme = '';
      colorDraft = {};
      themeName.value = '';
      document.getElementById('appearance-saved-theme').focus();
      save('appearance-status','Named theme deleted.');
      sync();
    });
    form.addEventListener('change',event=>{
      const name=event.target.name;
      if (Object.hasOwn(colors,name)) return;
      if (Object.hasOwn(choices,name)) current[name]=event.target.value;
      if (['motion','spacing'].includes(name)) current[name]=event.target.checked;
      if (name==='theme') {current.preset='site-default';colorDraft={};colorKeys.forEach(key=>{current[key]='';});}
      save();sync();
    });
    form.addEventListener('submit',event=>{
      event.preventDefault();
      if (Object.keys(colorDraft).length) {
        const overrides = {...readColors(current), ...colorDraft};
        const p = mergePalette(overrides,palette());
        if (!isReadable(p)) {
          report(contrastError);
          return;
        }
        Object.assign(current,overrides);
        colorDraft = {};
      }
      save();sync();
    });
    form.addEventListener('reset',event=>{event.preventDefault();const {language,audio,savedThemes}=current;colorDraft={};selectedTheme='';themeName.value='';current={...sanitize(null),language,audio,savedThemes};save();sync();});
    document.getElementById('pnec-language-form').addEventListener('submit',event=>{event.preventDefault();current.language=document.getElementById('site-language').value;save('language-status');sync();});
    document.getElementById('pnec-language-form').addEventListener('reset',event=>{event.preventDefault();current.language='en';save('language-status','Language reset to English.');sync();});
  });
})();
