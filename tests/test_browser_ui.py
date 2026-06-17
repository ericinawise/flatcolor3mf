"""Drive the actual UI in headless Chromium: load the page, view the
(pre-injected) model, click a face, relabel it, check the palette
renders, and capture screenshots + console errors at each step.
"""
import sys
import threading
import time
from pathlib import Path

import trimesh
import uvicorn
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import PREPARED_MESH_FILENAME
from app.project import build_face_adjacency_list
import app.app as appmod

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_app_endpoints import reconstruct_face_group_and_colors

RENDER_DIR = Path("output/renders/princess_real_run2")
SHOT_DIR = Path("output/ui_screenshots")
SHOT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    mesh = trimesh.load(RENDER_DIR / PREPARED_MESH_FILENAME, force='mesh')
    face_group, group_colors = reconstruct_face_group_and_colors(
        mesh, RENDER_DIR / "model.obj", RENDER_DIR / "model.mtl")

    job = appmod.Job("uitest")
    job.out_dir = RENDER_DIR
    job.mesh = mesh
    job.face_group = face_group
    job.group_colors = group_colors
    job.group_labels = {gid: [f"group{gid}"] for gid in group_colors}
    job.adj_list = build_face_adjacency_list(mesh)
    job.status = "done"
    job.message = "Ready."
    with appmod.JOBS_LOCK:
        appmod.JOBS["uitest"] = job

    config = uvicorn.Config(appmod.app, host="127.0.0.1", port=8124, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    time.sleep(2)

    console_messages = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.on("console", lambda msg: console_messages.append((msg.type, msg.text)))
        page.on("pageerror", lambda exc: console_messages.append(("pageerror", str(exc))))

        page.goto("http://127.0.0.1:8124/")
        page.wait_for_timeout(500)
        page.screenshot(path=str(SHOT_DIR / "01_upload_page.png"))
        print("upload page loaded")

        # jump straight to the viewer using the pre-injected job, exactly
        # as the real flow would once polling reports status "done"
        page.evaluate("window.__debugLoadJob('uitest')")
        page.wait_for_timeout(2000)
        page.screenshot(path=str(SHOT_DIR / "02_viewer_loaded.png"))
        print("viewer screenshot taken")

        # click near the center of the canvas to trigger a raycast select
        page.mouse.click(640, 400)
        page.wait_for_timeout(800)
        page.screenshot(path=str(SHOT_DIR / "03_after_click.png"))
        print("post-click screenshot taken")

        panel_visible = page.eval_on_selector(
            "#selectPanel", "el => getComputedStyle(el).display") if page.query_selector("#selectPanel") else None
        print("selectPanel display:", panel_visible)

        page.select_option("#targetGroup", "4")
        page.click("#confirmRelabel")
        page.wait_for_timeout(800)
        page.screenshot(path=str(SHOT_DIR / "04_after_apply.png"))
        panel_after = page.eval_on_selector("#selectPanel", "el => getComputedStyle(el).display")
        print("selectPanel display after apply:", panel_after)

        browser.close()

    print("\n--- console messages ---")
    for kind, text in console_messages:
        print(f"[{kind}] {text}")

    errors = [m for k, m in console_messages if k in ("error", "pageerror")]
    if errors:
        print(f"\n{len(errors)} CONSOLE ERRORS FOUND")
    else:
        print("\nNo console errors.")

    server.should_exit = True


if __name__ == "__main__":
    main()
