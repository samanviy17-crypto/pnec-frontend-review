"""Local Helper Bot dismissal regression. No provider traffic or physical-device claims."""
import argparse
import json
from urllib.parse import urlsplit
from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument('--base-url', required=True)
parser.add_argument('--browser', choices=['chromium', 'firefox', 'webkit', 'chrome'], required=True)
args = parser.parse_args()
base = args.base_url.rstrip('/') + '/'
assert urlsplit(base).hostname in ('localhost', '127.0.0.1')
native = args.browser == 'chrome'
samples = {'en':'Hello', 'es':'Hola', 'hi':'नमस्ते', 'ko':'안녕하세요', 'ar':'مرحبا', 'zh':'您好'}
# Simulate a queue that never drains and delivers obsolete end events late.
mock = """
window.SpeechSynthesisUtterance = class {constructor(text){this.text=text}};
Object.defineProperty(window,'speechSynthesis',{value:{
 getVoices:()=>['en-US','es-MX','hi-IN','ko-KR','ar-SA','zh-CN'].map(lang=>({lang,name:lang,voiceURI:lang})),
 addEventListener(){}, cancel(){}, speak(){}, pause(){this.paused=true}, resume(){this.paused=false}
}});
"""
trace = """
window.calls=[]; window.queue=[]; window.old=[];
const synth=speechSynthesis, cancel=synth.cancel.bind(synth), speak=synth.speak.bind(synth);
synth.cancel=()=>{calls.push('cancel'); old.push(...queue.splice(0));cancel()};
synth.speak=u=>{
 calls.push('speak'); queue.push(u);
 if(u.addEventListener){
   u.addEventListener('start',()=>calls.push('start:'+u.lang));
   u.addEventListener('error',e=>calls.push('error:'+e.error));
 }
 speak(u)
};
"""

def check(browser, lang):
    context = browser.new_context(viewport={'width':390 if lang in ('ar','es','ko') else 1280,'height':844},
                                  reduced_motion='reduce', service_workers='block')
    page = context.new_page()
    page.set_default_timeout(6000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    reply = (samples[lang]+' ') * 12
    def fulfill(r):
        r.fulfill(json={'text':reply}, headers={'Access-Control-Allow-Origin':'*'})
    def route(r):
        if r.request.url.startswith(base):
            r.continue_()
        elif r.request.url.endswith('/api/gemini') and r.request.method == 'POST':
            fulfill(r)
        else:
            r.abort()
    context.route('**/*',route)
    settings = json.dumps({'language':lang,'audio':{'enabled':True}})
    page.add_init_script(f"localStorage.setItem('pnec_appearance_v1','{settings}');"+('' if native else mock)+trace)
    page.goto(base)
    page.wait_for_function('window.PNEC_HELPER_BOT?.voice && speechSynthesis.getVoices().length')
    assert page.evaluate("getComputedStyle(document.body).direction") == ('rtl' if lang=='ar' else 'ltr')
    bot = lambda part: page.locator('#pnec-bot-'+part)
    ev = page.evaluate
    def open_bot():
        bot('fab').press('Enter')
        expect(bot('input')).to_be_focused()
        expect(bot('fab')).to_have_attribute('aria-expanded','true')
    def dismiss(escape):
        if escape:
            page.keyboard.press('Escape')
        else:
            bot('close').press('Space')
        expect(bot('fab')).to_be_focused()
        expect(bot('panel')).to_be_hidden()
        expect(bot('fab')).to_have_attribute('aria-expanded','false')
    def started():
        page.wait_for_function('queue.length===1')
        assert ev('queue[0].lang').startswith(lang)
        if native:
            page.wait_for_function("calls.slice(calls.lastIndexOf('speak')).some(x=>x.startsWith('start:')) && speechSynthesis.speaking")
    def silent():
        assert ev("calls.filter(x=>x==='speak'||x==='cancel').at(-1)==='cancel' && !queue.length")
        if native:
            page.wait_for_function('!speechSynthesis.speaking && !speechSynthesis.pending')
    open_bot()
    bot('settings').press('Enter')
    expect(bot('settings-close')).to_be_focused()
    bot('pref-voice').check()
    page.keyboard.press('Escape')
    expect(bot('settings')).to_be_focused()
    bot('input').fill(samples[lang])
    bot('input').press('Enter')
    started()
    dismiss(False)
    silent()
    open_bot()
    replay = page.locator('[data-msg-action=speak]').last
    ev('calls.push("replay")')
    replay.press('Enter')
    started()
    if not native:
        replay.press('Enter')
        ev('old.at(-1).onend()')
    dismiss(True)
    silent()
    open_bot()
    modal = bot('modal').is_visible()
    if modal:
        bot('modal').press('Enter')
        expect(bot('panel')).to_have_attribute('aria-modal','true')
        bot('new-chat').focus()
        page.keyboard.press('Shift+Tab')
        expect(bot('new-chat')).not_to_be_focused()
        assert bot('panel').evaluate('panel=>panel.contains(document.activeElement)')
        page.keyboard.press('Tab')
        expect(bot('new-chat')).to_be_focused()
    replay.press('Enter')
    if native:
        started()
    bot('settings').press('Enter')
    replay_speech = "()=>PNEC_HELPER_BOT._speakReply('Test',document.documentElement.lang)"
    page.keyboard.press('Escape')
    silent()
    expect(bot('settings')).to_be_focused()
    dismiss(True)
    # A real UI request completes only after dismissal and reopening.
    ev('''() => {
      const fetchNow = window.fetch;
      window.fetch = async (...args) => {
        if (String(args[0]).endsWith('/api/gemini')) {
          window.fetch = fetchNow;
          await new Promise(resolve => window.releaseReply = resolve);
        }
        return fetchNow(...args);
      };
    }''')
    open_bot()
    if modal:
        bot('modal').press('Enter')
    bot('input').fill(samples[lang])
    bot('input').press('Enter')
    page.wait_for_function('!!window.releaseReply')
    dismiss(False)
    open_bot()
    before = ev("calls.filter(x=>x==='speak').length")
    ev('releaseReply()')
    expect(page.locator('[data-msg-action=speak]')).to_have_count(2)
    assert ev("calls.filter(x=>x==='speak').length")==before
    expect(bot('input')).to_be_focused()
    ev('calls.push("replay")')
    replay.press('Enter')
    started()
    # Reader takes over while bot cancellation callbacks are still outstanding.
    page.locator('[data-speech=page]').evaluate('e=>e.click()')
    assert ev('PNECPageReader.active && queue.length===1')
    if native:
        page.wait_for_function("calls.slice(calls.lastIndexOf('speak')).some(x=>x.startsWith('start:')) && speechSynthesis.speaking")
    if not native:
        page.locator('[data-speech=pause]').evaluate('e=>e.click()')
        assert ev('speechSynthesis.paused')
    count = ev("calls.filter(x=>['cancel','speak'].includes(x)).length")
    ev(replay_speech)
    dismiss(True)
    assert ev("calls.filter(x=>['cancel','speak'].includes(x)).length")==count and ev('PNECPageReader.active')
    if not native:
        page.locator('[data-speech=pause]').evaluate('e=>e.click()')
        assert not ev('speechSynthesis.paused')
        ev('queue.shift().onend()')
        assert ev('queue.length===1')
    page.locator('[data-speech=stop]').evaluate('e=>e.click()')
    silent()
    # Dismiss synchronously, before the browser can deliver a start callback.
    open_bot()
    ev('''() => {
      const bot = PNEC_HELPER_BOT;
      bot._speakReply('Test',document.documentElement.lang);
      bot.dom.closeBtn.click();
    }''')
    silent()
    expect(bot('fab')).to_be_focused()
    open_bot()
    page.wait_for_timeout(300)
    assert ev('queue.length===0 && !speechSynthesis.speaking && !speechSynthesis.pending')
    dismiss(True)
    assert not errors, errors
    print('PASS',args.browser,browser.version,lang,ev('innerWidth'),ev('calls'),flush=True)
    page.unroute_all(behavior='wait')
    context.unroute_all(behavior='wait')
    context.close()

with sync_playwright() as pw:
    browser = (pw.chromium.launch(channel='chrome',args=['--mute-audio']) if native
               else getattr(pw,args.browser).launch())
    for lang in samples:
        check(browser,lang)
    browser.close()
