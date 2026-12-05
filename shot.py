# -*- coding: utf-8 -*-
"""Скриншоты SABLE Mobile через headless Chrome + iframe (эмуляция 430px)."""
import subprocess, sys, time, os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SHOTS = ROOT / "shots"
SHOTS.mkdir(exist_ok=True)


def shot(name, route="#/home", w=430, h=932, query="?demo=1&name=%D0%94%D0%BC%D0%B8%D1%82%D1%80%D0%B8%D0%B9", scale=2, page="index.html"):
    url = page + query + route
    page = ROOT / "_shot.html"
    page.write_text(
        '<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#000}iframe{border:0;display:block}</style>'
        '<iframe id="f" src="%s" style="width:%dpx;height:%dpx"></iframe>' % (url, w, h),
        encoding="utf-8")
    out = SHOTS / (name + ".png")
    ud = ROOT / (".chromeshots_" + str(int(time.time() * 1000)))
    win_w = max(w + 20, 520)
    win_h = h + 10
    cmd = [CHROME, "--headless=new", "--no-sandbox", "--disable-gpu",
           "--allow-file-access-from-files", "--hide-scrollbars",
           "--user-data-dir=" + str(ud), "--window-size=%d,%d" % (win_w, win_h),
           "--force-device-scale-factor=%d" % scale,
           "--virtual-time-budget=4500", "--no-first-run", "--no-default-browser-check",
           "--disable-extensions", "--disable-background-networking",
           "--screenshot=" + str(out),
           "file:///" + str(page).replace("\\", "/")]
    try:
        subprocess.run(cmd, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        print("TIMEOUT", name)
    time.sleep(0.4)
    if not out.exists():
        print("FAIL", name)
        return None
    im = Image.open(out)
    im = im.crop((0, 0, w * scale, h * scale))
    im.save(out)
    print("ok", name, im.size)
    return out


if __name__ == "__main__":
    jobs = [
        ("01_home", "#/home", 430, 932),
        ("02_case", "#/case/subject", 430, 932),
        ("03_ai", "#/ai", 430, 932),
        ("04_report", "#/report", 430, 932),
        ("05_more", "#/more", 430, 932),
        ("06_parse", "#/parse", 430, 932),
    ]
    for j in jobs:
        shot(*j)
