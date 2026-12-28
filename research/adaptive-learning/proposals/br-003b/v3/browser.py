from playwright.sync_api import sync_playwright
from common import BASE
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    for width in [1440,1024,390,320]:
        for root in [BASE,BASE.parent/'h5-review']:
            page=browser.new_page(offline=True,viewport={'width':width,'height':880})
            page.set_default_timeout(3500)
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
            page.goto((root/'report.html').as_uri())
            assert not errors,errors
            if root==BASE:
                assert '47.12%' in page.inner_text('#hero')
                for key,v,where,value in [('mode','guaranteed','bud','369'),('pos','25','rules','0.15576'),('loss','B','lossbars','47.29%')]:
                    page.select_option('#'+key,v)
                    assert value in page.inner_text('#'+where),page.inner_text('#'+where)
            else:
                assert page.locator('#matrix button').count()==23
                page.select_option('#feature','joint')
                assert page.locator('#matrix button').count()==0
                page.select_option('#feature','revision')
                page.fill('#search','N02')
                page.locator('#matrix button').click()
                assert 'Belief Memory' in page.inner_text('#detail')
                page.select_option('#feature','')
                page.fill('#search','')
                page.check('#screens')
                assert page.locator('#matrix button').count()==92
                assert page.locator('#cases tr').count()>10
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(root,width)
            assert not errors,errors
            print(root.name,width,'offline OK')
            page.close()
    browser.close()
