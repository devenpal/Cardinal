"""Exercise history, map state, context links and source targets on the static build."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),args=['--disable-gpu'])
 p=b.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_default_timeout(3000)
 def section(name):
    p.locator('#nav').get_by_role('button',name=name,exact=True).click()
 def active(name):
    p.wait_for_function("s=>document.querySelector('#nav .active')?.textContent===s",arg=name)
 def back(name):
    p.go_back();active(name)
 for w in [320,390,768,860,1250]:
    p.set_viewport_size({'width':w,'height':850})
    p.goto(Path('Cardinal.html').resolve().as_uri())
    active('Map')
    assert p.locator('#snapshot').is_hidden()
    assert p.locator('#nav button').all_inner_texts()==['Map','USC alerts','Homicides','Verification','Policy','Ask','Tests']
    p.click('#years button:nth-child(2)');p.select_option('#feed','Legacy');p.select_option('#type','2')
    p.click('#plus');p.click('[data-x="0"][data-y="0"]')
    p.click('#streets')
    section('USC alerts');section('Homicides')
    p.get_by_text('Next',exact=True).click()
    p.locator('#hRecords summary').first.click()
    p.locator('#hRecords details[open] button').click()
    assert p.evaluate('year===2023 && kind===5')
    p.click('#returnReview');active('Homicides')
    assert p.locator('#hRecords details').count()==6 and p.locator('#hRecords details[open]').count()==1
    p.go_forward();active('Map');back('Homicides')
    p.select_option('#hFilter','Review');p.locator('#hRecords summary').nth(1).click()
    p.locator('#hRecords details[open] button').click();back('Homicides')
    assert p.input_value('#hFilter')=='Review' and p.locator('#hRecords details').nth(1).get_attribute('open') is not None
    back('USC alerts');back('Map')
    assert p.evaluate("kind===2 && year===2024 && feed==='Legacy' && scale===1.5 && cell.join(',')==='0,0' && !$('streets').checked")
    section('Ask')
    p.fill('#question','Which categories lead?');p.click('#other form button')
    p.click('#answer a');active('Verification');back('Ask')
    assert p.input_value('#question')=='Which categories lead?' and '2024 Legacy' in p.inner_text('#answer')
    p.fill('#question','judge');p.click('#other form button');p.click('#answer a');active('Policy');back('Ask')
    section('Tests')
    assert p.evaluate('document.body.scrollWidth<=innerWidth')
    if w==390:
        p.route('https://**/*',lambda r:r.abort())
        with p.expect_popup() as opened:p.click('#demo')
        opened.value.close();active('Tests')
    for key in ['map','usc-alerts','homicides','verification','policy','ask','tests']:
        p.goto(Path('Cardinal.html').resolve().as_uri()+'#'+key)
        p.wait_for_function("k=>activeSection===k",arg=key)
    assert not errors,errors
    print(w,'OK')
 b.close()
