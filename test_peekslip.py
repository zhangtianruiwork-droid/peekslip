"""Offline UI regression checks. Dependency: Python Playwright and its Chromium build."""
from pathlib import Path
from playwright.sync_api import sync_playwright

def check(browser, width, height):
    page = browser.new_page(viewport={"width":width, "height":height}, offline=True)
    errors=[]
    page.on("pageerror",lambda err: errors.append(str(err)))
    page.on("request",lambda req: errors.append(req.url) if req.url.startswith(("http:", "https:")) else None)
    page.set_default_timeout(4000)
    page.goto(Path(__file__).with_name("index.html").resolve().as_uri())
    def tap(name):
        page.locator("#"+name).click()
    def check_count(n):
        assert page.locator("#count").inner_text().startswith(str(n))
        assert page.locator("#fields .hidden").count()==4-n
    for lang in ("en","zh-CN"):
        assert page.locator("html").get_attribute("lang")==lang
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert page.locator("#prover").is_disabled()
        check_count(4)
        tap("private")
        check_count(0)
        tap("prover")
        check_count(4)
        tap("public")
        assert page.locator("#chain").get_attribute("aria-pressed")=="true"
        tap("edges")
        assert page.locator(".route h3").count()==3
        tap("inside")
        check_count(0)
        tap("shot")
        check_count(4)
        for i in range(4):
            tap("cover"+str(i))
            check_count(3-i)
        tap("chain")
        tap("shot")
        check_count(0)
        tap("cover0")
        check_count(1)
        tap("quiz")
        for i in (2,0,1):
            tap("ans"+str(i))
            assert page.locator(".answer.right").count()==1
            assert page.locator(".answer.wrong").count()==0
            tap("next")
        assert page.locator("#modalTitle").inner_text().startswith('3')
        tap("retry")
        tap("ans0")
        assert page.locator(".answer.wrong").count()==1
        page.keyboard.press("Escape")
        assert not page.locator("#dialog").is_visible()
        tap("sources")
        assert page.locator(".review a").count()==3
        tap("close")
        tap("reset")
        check_count(4)
        tap("lang")
    assert errors==[],errors
    page.close()

if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for dims in [(1366,768),(920,840),(390,844),(320,700)]:
            check(browser,*dims)
            print(dims, "passed")
        browser.close()
