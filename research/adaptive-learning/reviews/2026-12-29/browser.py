"""Exercise the two local reports, including the full disclosure cycle."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright, expect

area=Path(__file__).resolve().parents[2]
with sync_playwright() as api:
    browser=api.chromium.launch(channel='chrome',headless=True)
    for width,height in [(1440,1000),(1024,768),(390,844),(320,700)]:
        for section in ['experiments/br-004','proposals/qa']:
            page=browser.new_page(viewport=dict(width=width,height=height),offline=True)
            page.set_default_timeout(3000)
            errors=[]
            page.on('pageerror',lambda error:errors.append(str(error)))
            page.on('request',lambda r:None if r.url.startswith('file:') else errors.append(r.url))
            file=area/section/'report.html'
            page.goto(file.as_uri())
            for link in page.locator('a').all():
                assert (file.parent/link.get_attribute('href')).is_file()
            page.keyboard.press('Tab')
            expect(page.locator('nav a')).to_be_focused()
            page.keyboard.press('Tab')
            if '004' in section:
                expect(page.locator('#depth')).to_be_focused()
                expect(page.locator('#rows')).to_contain_text('+79.1')
                page.keyboard.press('Home')
                expect(page.locator('#rows')).to_contain_text('-1.5')
                page.keyboard.press('End')
                expect(page.locator('#rows')).to_contain_text('99.3')
                page.select_option('#depth','10')
            else:
                expect(page.locator('#world')).to_be_focused()
                for w,answer in zip('ABCD',['regression','release change','exception','unknown']):
                    page.select_option('#world',w)
                    expect(page.locator('#binding')).to_have_text('No binding yet')
                    page.locator('#switch').focus()
                    page.keyboard.press('Space')
                    expect(page.locator('#decision')).to_contain_text(answer)
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    page.keyboard.press('Enter')
                    expect(page.locator('#phase')).to_contain_text('Before')
                assert page.locator('section').last.locator('details').count()==24
            summary=page.locator('summary').last
            summary.press('Enter')
            expect(page.locator('details').last).to_have_attribute('open','')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if len(sys.argv)>1:
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=str(Path(sys.argv[1])/(file.parent.name+str(width)+'.png')))
            assert not errors,errors
            page.close()
            print(width,section,'offline OK')
    browser.close()
