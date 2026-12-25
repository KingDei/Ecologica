"""Prueba de extremo a extremo de Ecológica."""
from pathlib import Path
from playwright.sync_api import sync_playwright


def test_app():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 360, "height": 780})
        page.goto(Path(__file__).with_name("index.html").resolve().as_uri())
        page.click("#demo")
        assert page.locator("li").count() == 14
        assert page.is_disabled("#aggregate")
        assert "7 predicciones" in page.inner_text("#prediction")
        page.select_option("#windowSize", label="7")
        assert "frente a" in page.inner_text("#comparison")
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        page.click("#demo")
        assert page.locator("li").count() == 0

        def add(day, meals, kg):
            page.fill("#day", day)
            page.fill("#meals", meals)
            page.fill("#waste", kg)
            page.click(".primary")

        add("2025-01-02", "30", "0")
        add("2025-01-01", "10", "1")
        add("2025-01-01", "20", "2")
        assert "Ya registraste" in page.inner_text("#notice")
        page.reload()
        assert page.inner_text("#avg") == "25"
        assert "-100" in page.inner_text("#change")
        with page.expect_download() as result:
            page.click("#csv")
        assert result.value.path().read_text().splitlines()[1:] == [
            "2025-01-01,10,1000", "2025-01-02,30,0"]
        page.on("dialog", lambda dialog: dialog.accept())
        page.locator("li button").first.click()
        assert page.inner_text("#avg") == "100"
        page.set_viewport_size({"width": 1280, "height": 800})
        page.click("#demo")
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        page.click("#demo")
        assert page.inner_text("#avg") == "100"
        browser.close()


if __name__ == "__main__":
    test_app()
    print("OK")
