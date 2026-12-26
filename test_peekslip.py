"""Offline UI regression checks. Dependency: Python Playwright and its Chromium build."""
from base64 import b64decode, b64encode
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import expect, sync_playwright


def synthetic_png(page):
    """Draw a temporary input with text, a colored target and a transparent edge."""
    return b64decode(page.evaluate("""() => {
        const c = document.createElement('canvas');
        c.width = 1600;
        c.height = 900;  // Larger than the detector's analysis size.
        const g = c.getContext('2d');
        g.fillStyle = '#f1f4ff';
        g.fillRect(0, 0, 1600, 860);
        g.fillStyle = '#0b1524';
        g.font = 'bold 32px Arial, sans-serif';
        g.fillText('SAMPLE RECEIPT 2026', 120, 180);
        g.fillStyle = '#e75923';
        g.fillRect(520, 510, 560, 180);
        g.fillStyle = '#0b1524';
        g.font = 'bold 72px Arial, sans-serif';
        g.fillText('ORDER 482913', 540, 600);
        return c.toDataURL('image/png').split(',')[1];
    }"""))


def check_export(page, download):
    """Decode the downloaded file independently, including every pixel in the target."""
    assert download.suggested_filename == 'peekslip-covered.png'
    png = download.path().read_bytes()
    assert png.startswith(b'\x89PNG\r\n\x1a\n')
    result = page.evaluate("""async data => {
        const bytes = Uint8Array.from(atob(data), char => char.charCodeAt(0));
        const img = await createImageBitmap(new Blob([bytes], {type: 'image/png'}));
        const canvas = document.createElement('canvas');
        canvas.width = img.width;
        canvas.height = img.height;
        const g = canvas.getContext('2d');
        g.drawImage(img, 0, 0);
        img.close();
        const pixels = g.getImageData(0, 0, canvas.width, canvas.height).data;
        const pixel = (x,y) => Array.from(g.getImageData(x,y,1,1).data);
        let wrong = 0, translucent = 0;
        for (let i = 3; i < pixels.length; i += 4) {
            if (pixels[i] !== 255) translucent++;
        }
        for (let y = 510; y < 690; y++) {
            for (let x = 520; x < 1080; x++) {
                const i = 4 * (y * canvas.width + x);
                if (pixels[i] !== 28 || pixels[i+1] !== 27 || pixels[i+2] !== 34) wrong++;
            }
        }
        return [canvas.width, canvas.height, wrong, translucent,
                pixel(75, 60), pixel(800, 880)];
    }""", b64encode(png).decode('ascii'))
    # The orange target must be fully overwritten, the background preserved and
    # the transparent margin flattened to white, even in a narrow viewport.
    assert result == [1600, 900, 0, 0, [241,244,255,255], [255,255,255,255]], result


def draw_cover(page, surface, save):
    """Draw backwards through the actual pointer handlers at the displayed scale."""
    surface.scroll_into_view_if_needed()
    rect = surface.bounding_box()
    assert rect and rect['width'] < 1600
    def point(x, y):
        return dict(x=rect['x'] + rect['width'] * x, y=rect['y'] + rect['height'] * y)
    start, end = point(.74, .84), point(.26, .50)
    if page.viewport_size['width'] < 500:
        # Playwright's touchscreen.tap() cannot drag. Inject a Chromium touch
        # sequence in this isolated offline test context only.
        session = page.context.new_cdp_session(page)
        try:
            def touch(kind, points):
                session.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': points})
            touch('touchStart', [start])
            expect(save).to_be_disabled()
            touch('touchMove', [end])
            touch('touchEnd', [])
        finally:
            session.detach()
    else:
        page.mouse.move(**start)
        page.mouse.down()
        assert save.is_disabled()
        page.mouse.move(**end)
        page.mouse.up()


def check_studio(page, entry):
    surface = page.locator('#surface')
    review = page.locator('#reviewed')
    save = page.locator('#savePng')
    scan = page.locator('#scan')
    def pixel(x, y):
        return surface.evaluate("""(c, xy) =>
            Array.from(c.getContext('2d').getImageData(...xy, 1, 1).data)""", [x, y])

    page.locator(entry).click()
    assert page.locator('#local').is_visible()
    assert page.locator('#local').evaluate('d => d.scrollWidth <= d.clientWidth')
    assert page.locator('#sampleMasks button').count() == 6
    assert page.locator('#undo').is_disabled()
    assert save.is_disabled() and not review.is_checked()
    review.check()
    assert save.is_disabled()  # Review alone must never export the untouched image.
    original = pixel(570, 75)
    page.locator('#preset0').click()
    assert pixel(570, 75) == [28,27,34,255] != original
    assert not review.is_checked() and save.is_disabled()
    review.check()
    assert save.is_enabled()
    page.locator('#undo').click()
    assert pixel(570, 75) == original
    assert not review.is_checked() and save.is_disabled()
    scan.click()
    assert scan.get_attribute('aria-pressed') == 'true'
    assert not page.locator('#undo').is_disabled()
    page.locator('#example').click()
    assert scan.get_attribute('aria-pressed') == 'false'
    assert page.locator('#undo').is_disabled()
    assert pixel(570, 75) == original

    # An invalid payload must not replace the working sample or unlock export.
    previous_status = page.locator('#localStatus').inner_text()
    page.locator('#file').set_input_files({
        'name': 'broken.png', 'mimeType': 'image/png', 'buffer': b'not a png'
    })
    expect(page.locator('#localStatus')).not_to_have_text(previous_status)
    assert page.locator('#file').input_value() == ''
    assert pixel(570, 75) == original and save.is_disabled()

    with TemporaryDirectory() as folder:
        path = Path(folder) / 'fictional-input.png'
        original_bytes = synthetic_png(page)
        path.write_bytes(original_bytes)
        with page.expect_file_chooser() as chooser:
            page.locator('#openImage').click()
        chooser.value.set_files(path)
        expect(surface).to_have_js_property("width", 1600)
        assert page.locator('#sampleMasks').is_hidden()
        assert page.locator('#file').input_value() == ''
        assert pixel(800, 645) == [231,89,35,255]
        text_pixel = pixel(180, 167)
        scan.click()
        assert scan.get_attribute('aria-pressed') == 'true'
        assert pixel(180, 167) == [28,27,34,255] != text_pixel
        assert save.is_disabled()
        review.check()
        assert save.is_enabled()

        draw_cover(page, surface, save)
        assert pixel(800, 600) == [28,27,34,255]
        assert not review.is_checked() and save.is_disabled()
        # Removing suggestions should keep the manually drawn rectangle.
        scan.click()
        assert scan.get_attribute('aria-pressed') == 'false'
        assert pixel(180, 167) == text_pixel
        assert pixel(800, 600) == [28,27,34,255]
        review.check()
        with page.expect_download() as event:
            save.click()
        check_export(page, event.value)
        assert path.read_bytes() == original_bytes
        page.locator('#exitStudio').click()
        expect(surface).to_have_js_property("width", 1)
        expect(surface).to_have_js_property("height", 1)
        assert page.locator('#local').is_hidden()
        assert not review.is_checked()
        assert page.locator('#file').input_value() == ''

    page.locator('#studio').click()
    assert page.locator('#sampleMasks').is_visible()
    assert pixel(570, 75) == original
    assert save.is_disabled() and page.locator('#undo').is_disabled()
    page.keyboard.press('Escape')
    expect(surface).to_have_js_property("width", 1)


def check(browser, width, height):
    page = browser.new_page(viewport={"width":width, "height":height}, offline=True,
                            has_touch=width < 500, accept_downloads=True, reduced_motion='reduce')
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
        check_studio(page, '#tryStudio' if lang == 'en' else '#studio')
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
        tap("sources" if page.locator("#sources").is_visible() else "refsSmall")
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
