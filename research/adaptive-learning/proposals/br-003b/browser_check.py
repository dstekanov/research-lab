"""Optional offline report tests with installed Playwright and Chrome."""
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True)
    print('Chrome',browser.version)
    for width,height in [(1440,1000),(1024,768),(390,844),(320,700)]:
        page = browser.new_page(viewport={'width':width,'height':height}, offline=True)
        page.set_default_timeout(3000)
        problems=[]
        page.on('pageerror',lambda err:problems.append(str(err)))
        page.on('request',lambda r:problems.append(r.url) if not r.url.startswith('file:') else None)
        page.goto((here/'report.html').as_uri())
        assert page.locator('h1').is_visible() and page.locator('#size').inner_text()=='1,920'
        assert '1,408' in page.locator('#detail').inner_text()
        assert page.locator('#prob circle').count()>=10
        assert page.locator('#cost polyline').is_visible()
        assert page.locator('#packages tr').count()==5
        assert page.locator('#limits tr').count()==4
        if len(sys.argv)>1 and width in (1440,390):
            page.screenshot(path=str(Path(sys.argv[1])/f'report-{width}.png'),full_page=True)
        page.locator('#spread').select_option('high')
        assert '7,168' in page.locator('#detail').inner_text()
        page.locator('#model').select_option('large')
        page.locator('#traffic').select_option('cap')
        assert '8,665.50' in page.locator('#packages').inner_text() or '8665.50' in page.locator('#packages').inner_text()
        page.locator('summary').nth(1).press('Enter')
        assert page.locator('details').nth(1).evaluate('d=>d.open')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not problems,problems
        print('Passed',width)
        page.close()
    browser.close()
