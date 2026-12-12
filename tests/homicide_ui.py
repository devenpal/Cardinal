"""Run from repository root after python build.py with Playwright and CHROMIUM_PATH."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as a:
 b=a.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),args=['--disable-gpu'])
 p=b.new_page()
 p.set_default_timeout(2000)
 errors=[]
 p.on('pageerror',lambda err:errors.append(str(err)))
 for w in (320,390,768,860,1250):
    p.set_viewport_size({'width':w,'height':900})
    p.goto(Path('Cardinal.html').resolve().as_uri())
    tab=p.get_by_role('button',name='Homicides',exact=True)
    tab.click()
    assert p.locator('#hRecords details').count()==10
    assert p.evaluate('document.body.scrollWidth<=innerWidth')
    p.get_by_role('button',name='Next',exact=True).click()
    assert p.locator('#hRecords details').count()==6
    p.get_by_role('button',name='Previous').click()
    for k,n in [('Unpaired',7),('Review',3),('Strong',6)]:
        p.select_option('#hFilter',k)
        assert p.locator('#hRecords details').count()==n
        p.locator('#hRecords summary').first.click()
        assert p.locator('#hRecords details[open] a').count()==(1 if k=='Unpaired' else 2)
        assert p.evaluate('document.body.scrollWidth<=innerWidth')
    if w in (390,1250) and os.getenv('CAPTURE'):
        p.evaluate('window.scrollTo(0,0)')
        p.screenshot(path=f'/tmp/h{w}.png')
    p.locator('#hRecords details[open] button').click()
    assert p.evaluate("year===2023 && kind===5 && cell!==null && +$('total').textContent>0")
    for i in range(5):
        tab.click()
        target=p.locator('#hScope button').nth(i)
        value=target.locator('b').inner_text()
        target.click()
        assert p.inner_text('#total')==value and p.evaluate('cell===null && kind===5')
    assert not errors,errors
    print(w,'pass')
 b.close()
