"""Stride browser tests. Run: python3 tests/run_tests.py [path/to/index.html]
Needs: pip install playwright && playwright install chromium (or a local Chrome)."""
import sys, json, os, pathlib
from playwright.sync_api import sync_playwright
HTML = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent.parent / 'index.html').resolve()
OUT = pathlib.Path(os.environ.get('SHOTS', '/tmp/stride-shots')); OUT.mkdir(exist_ok=True)
fails, passes = [], 0
def check(name, cond):
    global passes
    if cond: passes += 1
    else: fails.append(name)

with sync_playwright() as p:
    kw = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
    b = p.chromium.launch(**kw)
    ctx = b.new_context(timezone_id='Asia/Kolkata', viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.clock.install(time=__import__("datetime").datetime(2025,12,15,10,0))  # Monday
    pg.goto(HTML.as_uri()); pg.wait_for_timeout(300)
    st = lambda js: pg.evaluate(js)

    # 1. Programme logic
    check('week1 two sets', st("(()=>{const s=__stride;return s.setsFor('chestpress',s.S.start)})()") == 2)
    check('week1 range 12-15', st("__stride.range('chestpress',__stride.S.start)") == [12, 15])
    check('phase mapping', st("[1,4,5,10,11,18,19,24].map(__stride.phaseOf)") == [1,1,2,2,3,3,4,4])
    check('rest leg curl 75 not 120', st("__stride.restFor('legcurl')") == 75)
    check('30-min picks 4 incl core', st("(()=>{const S=__stride.S,d=S.start;S.days[d]={...S.days[d],sets:{},swaps:{},mode:'30',plan:'UA'};return __stride.order(d).map(o=>o.id)})()") == ['chestpress','pulldown','csrow','deadbug'])
    check('hinge gated', 'pullthrough' not in st("(()=>{const S=__stride.S,d='2026-02-06';S.days[d]={sets:{},swaps:{},plan:'LB',mode:'120'};return __stride.order(d).map(o=>o.id)})()"))

    # 2. Progression
    r = st("""(()=>{const S=__stride.S;S.days['2025-12-08']={sets:{chestpress:[{kg:20,reps:15,done:true},{kg:20,reps:15,done:true}]},swaps:{},complete:true,kind:'gym',pain:1,painBefore:1,plan:'UA'};return __stride.rec('chestpress','2025-12-15')})()""")
    check('progress +2.5 when top reached', r['kg'] == 22.5)
    r = st("""(()=>{const S=__stride.S;S.days['2025-12-08'].pain=6;return __stride.rec('chestpress','2025-12-15')})()""")
    check('pain rise lowers load', r['kg'] == 17.5)

    # 3. Streaks
    s = st("""(()=>{const S=__stride.S;S.days={};S.start='2025-11-17';const g=(d)=>S.days[d]={sets:{},swaps:{},complete:true,kind:'gym',pain:1,plan:'UA'};
      ['2025-11-17','2025-11-18','2025-11-20','2025-11-21','2025-11-24','2025-11-25','2025-11-27','2025-11-29','2025-12-01','2025-12-02','2025-12-04','2025-12-07','2025-12-08','2025-12-09','2025-12-10','2025-12-11'].forEach(g);
      S.days['2025-11-26']={sets:{},swaps:{},complete:true,kind:'home'};return __stride.streaks()})()""")
    check('current streak 4', s['cur'] == 4)
    check('consistency 100', s['pct'] == 100)

    # 4. Migration from v1 + validation
    m = st("""(()=>{const x=__stride.migrate({version:1,theme:'light',start:'2025-11-19',goal:4,target:81,waistGoal:35,cal:2200,protein:140,stepGoal:5000,cleared:true,measure:[{date:'2025-11-19',weight:89,waist:38}],
       days:{'2025-11-20':{sets:{'Machine chest press':[{kg:'20',reps:'12',done:true}]},habits:{},meals:{},plan:0,mode:'60',complete:true,kind:'gym',minutes:50,pain:2}}});return {ok:__stride.valid(x),plan:x.days['2025-11-20'].plan,has:!!x.days['2025-11-20'].sets.chestpress,start:x.start}})()""")
    check('v1 migrates and validates', m['ok'] and m['plan'] == 'UA' and m['has'] and m['start'] == '2025-11-17')
    check('garbage rejected', st("(()=>{try{return __stride.valid(__stride.migrate({v:2,days:[]}))}catch(e){return false}})()") is False)
    check('csv injection guarded', '"\'=cmd' in st("(()=>{__stride.S.days['2025-12-01'].sets={'=cmd':[{kg:1,reps:1,done:true}]};return __stride.csv('w')})()"))

    # 5. UI: fresh state, guided workout with timers and reload recovery
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(300)
    for t in ['today','train','food','progress','more']:
        pg.click(f'nav [data-t={t}]'); pg.wait_for_timeout(150); pg.screenshot(path=str(OUT/f'{t}.png'), full_page=False)
    pg.click('nav [data-t=train]'); pg.check('[data-f=cleared]'); pg.wait_for_timeout(100)
    pg.click('[data-a=painb][data-n="2"]'); pg.click('button[data-a=start]'); pg.wait_for_timeout(200)
    check('warm-up shows', pg.locator('.gm h1').inner_text() == 'Warm-up')
    pg.screenshot(path=str(OUT/'guided-warm.png'))
    pg.clock.run_for(301000); pg.wait_for_timeout(100)
    check('warm-up timer completes', 'Start first exercise' in pg.locator('.gm').inner_text())
    pg.click('[data-a=gnext]'); pg.wait_for_timeout(100)
    src = pg.evaluate("document.querySelector('.gm .demo img')?.src||''")
    check('guided mode shows the chest press animation', src == 'https://raw.githubusercontent.com/hasaneyldrm/exercises-dataset/main/videos/0577-T0yTjgW.gif')
    check('animation is credited to Gym visual', '© Gym visual' in pg.locator('.gm .demo figcaption').inner_text())
    pg.click('.gm .dbox'); pg.wait_for_timeout(50)
    check('tap pauses to still thumbnail', pg.evaluate("document.querySelector('.gm .demo img').src").endswith('images/0577-T0yTjgW.jpg'))
    pg.click('.gm .dbox'); pg.wait_for_timeout(50)
    check('tap plays again', pg.evaluate("document.querySelector('.gm .demo img').src").endswith('.gif'))
    pg.fill('#gkg', '20'); pg.click('[data-a=adj][data-k=reps][data-n="-1"]'); pg.click('[data-a=gdone]'); pg.wait_for_timeout(100)
    check('rest starts automatically', 'Recover' in pg.locator('.gm').inner_text())
    saved = st("(()=>{const S=__stride.S;return S.days[S.sess.date].sets.chestpress[0]})()")
    check('set saved with typed values', saved['kg'] == 20 and saved['reps'] == 14)
    pg.screenshot(path=str(OUT/'guided-rest.png'))
    pg.reload(); pg.wait_for_timeout(300)
    check('session survives reload', 'Recover' in pg.locator('.gm').inner_text())
    pg.clock.run_for(125000); pg.wait_for_timeout(100)
    check('rest ends -> ready', 'Ready when you are' in pg.locator('.gm').inner_text())
    pg.click('[data-a=gwork]'); pg.wait_for_timeout(100)
    check('set 2 of 2', 'Set 2 of 2' in pg.locator('.gm').inner_text())
    pg.screenshot(path=str(OUT/'guided-work.png'))
    pg.click('[data-a=pause]'); pg.clock.run_for(60000); pg.click('[data-a=pause]')
    pg.click('[data-a=gswap]'); pg.wait_for_timeout(100)
    check('swap to alternative', 'Incline machine press' in pg.locator('.gm h1').inner_text())
    pg.click('[data-a=gend]'); pg.click('[data-a=modalyes]'); pg.wait_for_timeout(100)
    check('summary stage', 'Workout complete' in pg.locator('.gm').inner_text())
    pg.click('.gm [data-a=paina][data-n="2"]'); pg.click('[data-a=back][data-b=Same]'); pg.screenshot(path=str(OUT/'guided-summary.png'))
    pg.click('[data-a=gsave]'); pg.wait_for_timeout(200)
    check('day complete as gym', st("(()=>{const S=__stride.S,k=Object.keys(S.days).find(k=>S.days[k].complete);return S.days[k].kind})()") == 'gym')

    # 6. Desk reset and dark theme
    pg.click('nav [data-t=today]'); pg.click('[data-a=desk] >> nth=-1'); pg.wait_for_timeout(100)
    pg.clock.run_for(301000); pg.wait_for_timeout(300)
    check('desk break counted', st("(()=>{const S=__stride.S;return Object.values(S.days).reduce((a,d)=>a+(d.breaks||0),0)})()") == 1)
    pg.emulate_media(color_scheme='dark'); pg.click('nav [data-t=today]'); pg.wait_for_timeout(100); pg.screenshot(path=str(OUT/'today-dark.png'))
    pg.click('nav [data-t=progress]'); pg.wait_for_timeout(100); pg.screenshot(path=str(OUT/'progress-dark.png'))
    w = pg.evaluate('document.documentElement.scrollWidth')
    check('no horizontal overflow at 390px', w <= 390)
    pg.set_viewport_size({'width': 360, 'height': 780})
    for t in ['today','train','food','progress','more']:
        pg.click(f'nav [data-t={t}]'); pg.wait_for_timeout(80)
        check(f'no overflow 360 {t}', pg.evaluate('document.documentElement.scrollWidth') <= 360)

    # 7. Animations: mapping integrity
    import datetime as dt
    gym = st("__stride.GYM"); lib = st("Object.keys(__stride.L)")
    repo = pathlib.Path('/tmp/ds/repo')
    check('every mapped key is a real exercise', all(k in lib for k in gym))
    check('no animation claimed for bird dog / box sit-to-stand / hip thrust', not any(k in gym for k in ['birddog', 'sts', 'hipthrust']))
    if repo.exists():
        check('all mapped GIFs and thumbnails exist in the dataset', all((repo/'videos'/f'{v[0]}.gif').exists() and (repo/'images'/f'{v[0]}.jpg').exists() for v in gym.values()))
        check('every GIF is 180x180', all(__import__('PIL.Image', fromlist=['x']).open(repo/'videos'/f'{v[0]}.gif').size == (180, 180) for v in gym.values()))

    # 8. Reminders: pure scheduling rules
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(300)
    due = lambda i, y, mo, d, h, mi: pg.evaluate("([id,y,mo,d,h,mi])=>__stride.remDue(__stride.REM.find(x=>x.id===id),new Date(y,mo-1,d,h,mi))", [i, y, mo, d, h, mi])
    check('lunch due at 12:31', due('lunch', 2025, 12, 15, 12, 31))
    check('lunch not due before 12:30', not due('lunch', 2025, 12, 15, 12, 29))
    check('lunch not shown 90 min late', not due('lunch', 2025, 12, 15, 14, 0))
    check('weigh-in due on a day with no measurement', due('weigh', 2025, 12, 16, 8, 50))
    check('weigh-in skipped when already logged', not due('weigh', 2025, 12, 15, 8, 50))
    check('quiet hours silence the wind-down', not due('sleep', 2025, 12, 16, 3, 10) and due('sleep', 2025, 12, 16, 2, 30))
    check('gym reminder on a gym day', due('gym', 2025, 12, 15, 15, 20))
    check('gym reminder silent on rest Sunday', not due('gym', 2025, 12, 21, 15, 20))
    check('desk break after 50 min of work', due('desk', 2025, 12, 15, 18, 25) and not due('desk', 2025, 12, 15, 17, 45))
    check('desk break silent outside work hours', not due('desk', 2025, 12, 15, 12, 0))
    pg.evaluate("__stride.S.lastBreak=new Date(2025,11,15,18,10).getTime()")
    check('recent desk break resets the timer', not due('desk', 2025, 12, 15, 18, 25) and due('desk', 2025, 12, 15, 19, 5))
    pg.evaluate("__stride.S.lastBreak=0")
    check('water due when behind pace', due('water', 2025, 12, 16, 12, 30))
    pg.evaluate("__stride.S.days['2025-12-16']={sets:{},swaps:{},habits:{},meals:{0:true},water:1000}")
    check('water skipped when ahead of pace', not due('water', 2025, 12, 16, 11, 30))
    check('ticked meal is not reminded', not due('bfast', 2025, 12, 16, 9, 10))
    pg.evaluate("__stride.S.days['2025-12-16'].water=3000")
    check('water skipped once goal is met', not due('water', 2025, 12, 16, 20, 0))
    check('backup only on Sunday', due('backup', 2025, 12, 21, 11, 5) and not due('backup', 2025, 12, 15, 11, 5))
    pg.evaluate("__stride.S.rem.last.dinner=new Date(2025,11,16,20,31).getTime()")
    check('a reminder never repeats within a day', not due('dinner', 2025, 12, 16, 20, 45))

    # 9. Reminders: live pipeline with a fake clock
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const S=__stride.S;S.rem.on=true;S.measure=[];})()")
    pg.clock.set_system_time(dt.datetime(2025, 12, 16, 12, 31)); pg.clock.run_for(16000); pg.wait_for_timeout(100)
    tray = pg.locator('#tray').inner_text()
    check('lunch and water cards appear in the tray', 'Lunch' in tray and 'Drink water' in tray)
    pg.screenshot(path=str(OUT/'tray.png'))
    pg.click('.rcard:has-text("Lunch") [data-a=rgo]'); pg.click('.rcard:has-text("Drink water") [data-a=rgo]'); pg.wait_for_timeout(100)
    got = st("(()=>{const d=__stride.S.days['2025-12-16'];return [d.meals[1],d.water]})()")
    check('"Ate it" and "+250 ml" log the action and clear the cards', got == [True, 250] and pg.locator('#tray .rcard').count() == 0)
    pg.clock.set_system_time(dt.datetime(2025, 12, 16, 13, 1)); pg.clock.run_for(16000)
    check('nap card appears', 'Nap time' in pg.locator('#tray').inner_text())
    pg.click('.rcard:has-text("Nap") [data-a=rsnooze]'); pg.wait_for_timeout(50)
    check('snooze hides the card', pg.locator('#tray .rcard').count() == 0)
    pg.clock.set_system_time(dt.datetime(2025, 12, 16, 13, 12)); pg.clock.run_for(16000)
    check('snoozed card returns after 10 minutes', 'Nap time' in pg.locator('#tray').inner_text())
    pg.click('.rcard:has-text("Nap") [data-a=rdismiss]')
    # system notification path (stubbed Notification, page hidden)
    pg.evaluate("""(()=>{window.__n=[];window.Notification=class{constructor(t,o){window.__n.push([t,o.body])}static get permission(){return 'granted'}static requestPermission(){return Promise.resolve('granted')}};Object.defineProperty(document,'hidden',{get:()=>true,configurable:true})})()""")
    pg.clock.set_system_time(dt.datetime(2025, 12, 16, 15, 16)); pg.clock.run_for(16000); pg.wait_for_timeout(100)
    notes = st("window.__n")
    check('hidden page raises a system notification', any('Lower A' in n[0] for n in notes))
    pg.evaluate("Object.defineProperty(document,'hidden',{get:()=>false,configurable:true})")

    # 10. Calendar file
    cal = st("__stride.ics()")
    ev = cal.count('BEGIN:VEVENT')
    check('ics is a well-formed calendar', cal.startswith('BEGIN:VCALENDAR\r\n') and cal.endswith('END:VCALENDAR\r\n') and ev == cal.count('END:VEVENT') == cal.count('BEGIN:VALARM'))
    check('ics holds 26 events (10 fixed, 10 desk, 6 water)', ev == 26)
    check('ics gym runs Mon/Tue/Thu/Fri', 'RRULE:FREQ=WEEKLY;BYDAY=MO,TU,TH,FR' in cal)
    check('ics has no lines over 75 chars', all(len(l) <= 75 for l in cal.split('\r\n')))
    times = [l.split('T')[1] for l in cal.split('\r\n') if l.startswith('DTSTART:')]
    check('ics skips quiet hours', all(not ('030000' <= t <= '083000') for t in times))

    # 11. Backups from before reminders existed still restore
    ok = st("""(()=>{const x=__stride.migrate({v:2,start:'2025-12-15',goal:4,height:180,target:81,waistGoal:35,cal:2200,protein:140,stepGoal:5000,waterGoal:3000,days:{},measure:[]});return __stride.valid(x)&&x.rem&&x.rem.quiet.length===2})()""")
    check('old v2 backup gains reminder defaults', ok is True)
    pg.screenshot(path=str(OUT/'after-reminders.png'))
    pg.click('nav [data-t=more]'); pg.wait_for_timeout(100)
    pg.locator('#reminders').scroll_into_view_if_needed(); pg.locator('#reminders').screenshot(path=str(OUT/'reminders-settings.png'))
    check('no overflow on More with reminders', pg.evaluate('document.documentElement.scrollWidth') <= 360)

    check('no JS errors', not errs)
    b.close()

print(f'{passes} passed, {len(fails)} failed'); [print('FAIL:', f) for f in fails]
if errs: print('JS errors:', errs)
sys.exit(1 if fails else 0)
