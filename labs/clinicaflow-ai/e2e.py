import os, subprocess, sys, tempfile, time
from urllib.request import urlopen
from pathlib import Path
from playwright.sync_api import sync_playwright
with tempfile.TemporaryDirectory() as tmp:
    env={**os.environ,"CLINICAFLOW_DB":str(Path(tmp)/"browser.sqlite")}
    p=subprocess.Popen([sys.executable,"-m","uvicorn","app:app","--host","127.0.0.1","--port","8765"],env=env)
    try:
        for _ in range(50):
            try:
                with urlopen("http://127.0.0.1:8765/health",timeout=1): break
            except OSError: time.sleep(.2)
        else: raise RuntimeError("Server not ready")
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            page=browser.new_page(viewport={"width":390,"height":840})
            page.goto("http://127.0.0.1:8765/")
            page.get_by_role("button",name="Horario").click()
            page.get_by_text("Horario de ejemplo:",exact=False).wait_for()
            page.get_by_role("button",name="Consulta médica").click()
            page.get_by_text("No puedo orientar",exact=False).wait_for()
            page.get_by_role("button",name="Resolver").click()
            page.get_by_text("orientación médica fuera de alcance · resolved").wait_for()
            page.locator("#slot option").first.wait_for(state="attached")
            page.get_by_role("button",name="Confirmar cita ficticia").click()
            page.get_by_text("Cita de ejemplo confirmada",exact=False).wait_for()
            page.get_by_text("Reserva #1").wait_for()
            browser.close()
    finally:
        p.terminate()
        p.wait(timeout=10)
