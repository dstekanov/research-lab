"""Network-isolated interaction and screenshot check against the built standalone file."""

import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

PAGE = Path(__file__).resolve().parents[2] / "docs/index.html"


def exercise(browser, width, height, name, shots):
    page = browser.new_page(viewport={"width": width, "height": height}, offline=True)
    page.set_default_timeout(3000)
    errors = []
    page.on("pageerror", lambda event: errors.append(str(event)))
    page.on(
        "request",
        lambda request: errors.append(request.url)
        if not request.url.startswith("file:")
        else None,
    )
    page.goto(PAGE.as_uri())
    mobile = width <= 990
    root = page.locator('[data-thread="BR-001"]')
    child = page.locator('[data-thread="BR-002"]')
    proposal = page.locator('[data-thread="BR-003B"]')
    detail = page.locator("#detail")
    expect(root).to_be_visible()
    expect(proposal).to_contain_text("Proposed")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator("#canvas").evaluate("el=>el.scrollWidth<=el.clientWidth")
    if shots and name in {"desktop", "mobile"}:
        page.screenshot(
            path=shots / f"tree-{name}.png", full_page=True, animations="disabled"
        )

    # Native buttons offer keyboard selection and branch expansion.
    root.focus()
    page.keyboard.press("ArrowDown")
    expect(child).to_be_focused()
    page.keyboard.press("Enter")
    expect(detail).to_be_visible()
    expect(detail).to_contain_text("BR-002")
    expect(detail).to_contain_text("Awaiting owner")
    if mobile:
        page.keyboard.press("Escape")
        expect(detail).to_be_hidden()
        expect(child).to_be_focused()
    toggle = page.locator('[data-toggle="BR-001"]')
    toggle.press("Space")
    expect(proposal).to_be_hidden()
    toggle.press("Space")
    expect(proposal).to_be_visible()
    proposal.click()
    expect(detail).to_contain_text("Untested")
    expect(detail).to_contain_text("Deferred")
    if mobile:
        page.keyboard.press("Escape")
    page.locator('[data-thread="BR-004"]').click()
    expect(detail).to_contain_text("Inconclusive")
    expect(detail).to_contain_text("Concern")
    expect(detail).to_contain_text("Awaiting owner")
    if mobile:
        page.locator("#dismiss").click()
    root.click()
    expect(detail).to_contain_text("Partial reproduction")
    expect(detail).to_contain_text("Concern")
    detail.get_by_text("Evidence & commits", exact=False).first.click()
    expect(detail.get_by_text("Frozen plan", exact=True)).to_be_visible()
    assert "940fa5c" in detail.get_by_text("Frozen plan", exact=True).get_attribute(
        "href"
    )
    detail.get_by_text("Sources (", exact=False).first.click()
    assert detail.locator('a[href*="doi.org/10.5061/dryad"]').count() == 1
    if mobile:
        page.keyboard.press("Escape")
    page.locator("#search").fill("BR-003B")
    expect(child).to_have_count(0)
    expect(proposal).to_be_visible()
    expect(root).to_be_visible()
    page.locator("#search").fill("no such thread xyz")
    expect(page.locator(".empty").first).to_be_visible()
    page.locator("#reset").click()
    page.locator("#filter").click()
    page.locator("#workflow").select_option("PROPOSED")
    page.keyboard.press("Escape")
    expect(page.locator("#filters")).to_be_hidden()
    expect(proposal).to_be_visible()
    expect(child).to_have_count(0)
    page.locator("#reset").click()
    page.locator('[data-view="time"]').click()
    expect(page.locator("#panel")).to_contain_text("Blocked")
    page.locator('[data-view="ask"]').click()
    page.locator("#panel .line").first.click()
    expect(detail).to_be_visible()
    if mobile:
        page.keyboard.press("Escape")
    page.locator('[data-view="engine"]').click()
    for code in ["RP-15", "RP-16", "RP-17"]:
        expect(page.locator("#panel")).to_contain_text(code)
    assert not errors, errors
    print(f"{name} {width} × {height} passed offline")
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", default="chrome")
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as api:
        browser = api.chromium.launch(channel=args.channel)
        print(args.channel, browser.version)
        for width, height, name in [
            (1440, 1000, "desktop"),
            (390, 844, "mobile"),
            (1024, 768, "compact"),
            (320, 700, "small"),
        ]:
            exercise(browser, width, height, name, args.screenshots)
        browser.close()


if __name__ == "__main__":
    main()
