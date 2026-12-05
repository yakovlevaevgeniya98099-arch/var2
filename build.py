# -*- coding: utf-8 -*-
"""Сборка SABLE Mobile: один HTML-файл + PWA-обвязка + иконки."""
import os, sys, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT
JS_ORDER = ["extract.js", "store.js", "report.js", "tools.js", "ai.js", "voice.js", "ui.js", "ui-ext.js", "tg.js", "search.js", "map.js", "ocr.js", "pdf.js", "ui-ext2.js", "ui-ext3.js", "ui-ext4.js"]

BANNER = """/*! SABLE Mobile 1.2.0 · Aurora · офлайн-консоль
 *  Собрано: {date}
 *  Один файл: без сервера, без зависимостей, без сети.
 */
"""


def build_html():
    css = (SRC / "styles.css").read_text(encoding="utf-8")
    parts = []
    for name in JS_ORDER:
        p = SRC / "js" / name
        parts.append("/* ===== %s ===== */\n" % name + p.read_text(encoding="utf-8"))
    js = BANNER.format(date=__import__("datetime").datetime.now().strftime("%d.%m.%Y %H:%M")) + "\n".join(parts)
    html = (SRC / "index.html").read_text(encoding="utf-8")
    html = html.replace("{{CSS}}", css).replace("{{JS}}", js)
    assert "{{CSS}}" not in html and "{{JS}}" not in html
    (OUT / "index.html").write_text(html, encoding="utf-8")
    return len(html)


def gradient_orb(size=1024, orb=0.62, rounded=True):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    n = size
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    cx = cy = n / 2.0
    dx, dy = (x - cx) / n, (y - cy) / n
    r = np.sqrt(dx * dx + dy * dy)
    rn = r / orb

    # фон: тёмный космос с синим свечением
    bg = np.zeros((n, n, 3), dtype=np.float32)
    bg[..., 0] = 2.0
    bg[..., 1] = 5.0
    bg[..., 2] = 15.0
    halo = np.clip(1.0 - r / 0.62, 0, 1) ** 2.0
    bg[..., 0] += halo * 12
    bg[..., 1] += halo * 34
    bg[..., 2] += halo * 82

    # ядро: белый → циан → синий → фиолетовый → маджента
    stops = [
        (0.00, (238, 253, 255)),
        (0.16, (140, 233, 255)),
        (0.36, (63, 139, 255)),
        (0.58, (106, 77, 255)),
        (0.78, (178, 60, 214)),
        (0.94, (86, 30, 118)),
        (1.00, (25, 8, 44)),
    ]
    orb_img = np.zeros((n, n, 3), dtype=np.float32)
    for i in range(len(stops) - 1):
        a, ca = stops[i]
        b, cb = stops[i + 1]
        m = (rn >= a) & (rn < b)
        t = np.clip((rn - a) / (b - a + 1e-6), 0, 1)[..., None]
        col = (np.array(ca, dtype=np.float32) * (1 - t) + np.array(cb, dtype=np.float32) * t)
        orb_img[m] = col[m]

    # блик сверху-слева
    hl = np.clip(1.0 - np.sqrt((dx + 0.10) ** 2 + (dy + 0.12) ** 2) / 0.42, 0, 1) ** 3
    orb_img += hl[..., None] * np.array([120, 150, 190], dtype=np.float32) * (rn < 1.0)[..., None]

    mask = np.clip((1.0 - rn) * n * 0.06, 0, 1)[..., None]
    img = bg * (1 - mask) + orb_img * mask

    # тонкое кольцо
    ring = np.exp(-((r - orb * 1.06) ** 2) / (2 * (0.0055) ** 2))
    img += ring[..., None] * np.array([120, 205, 255], dtype=np.float32) * 0.85
    ring2 = np.exp(-((r - orb * 1.22) ** 2) / (2 * (0.004) ** 2))
    img += ring2[..., None] * np.array([180, 120, 255], dtype=np.float32) * 0.45

    img = np.clip(img, 0, 255).astype(np.uint8)
    im = Image.fromarray(img, "RGB").filter(ImageFilter.GaussianBlur(0.6))

    if rounded:
        rad = int(n * 0.22)
        m = Image.new("L", (n, n), 0)
        d = ImageDraw.Draw(m)
        d.rounded_rectangle([0, 0, n - 1, n - 1], radius=rad, fill=255)
        im.putalpha(m)
    return im


def build_icons():
    from PIL import Image
    icons = OUT / "icons"
    icons.mkdir(exist_ok=True)
    base = gradient_orb(1024, orb=0.285, rounded=True)
    base.resize((512, 512), Image.LANCZOS).save(icons / "icon-512.png", optimize=True)
    base.resize((192, 192), Image.LANCZOS).save(icons / "icon-192.png", optimize=True)
    base.resize((180, 180), Image.LANCZOS).save(icons / "apple-touch-icon.png", optimize=True)
    base.resize((32, 32), Image.LANCZOS).save(icons / "favicon-32.png", optimize=True)
    mask = gradient_orb(1024, orb=0.225, rounded=False)
    mask.resize((512, 512), Image.LANCZOS).convert("RGB").save(icons / "icon-maskable-512.png", optimize=True)


def build_manifest():
    m = {
        "name": "SABLE Mobile · OSINT-консоль",
        "short_name": "SABLE",
        "description": "Офлайн OSINT-консоль: разбор текста, досье, проверки, доказательства с хеш-цепочкой, отчёты DOCX/XLSX/PDF.",
        "lang": "ru",
        "dir": "ltr",
        "start_url": "./index.html",
        "scope": "./",
        "display": "standalone",
        "display_override": ["standalone", "fullscreen"],
        "orientation": "portrait",
        "background_color": "#02050f",
        "theme_color": "#02050f",
        "categories": ["productivity", "security", "utilities"],
        "icons": [
            {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    (OUT / "manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "manifest.webmanifest").write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")


SW = r"""/* SABLE Mobile · service worker (офлайн-кэш) */
const VER = "sable-v1.0.0";
const SHELL = [
  "./", "./index.html", "./manifest.json", "./manifest.webmanifest",
  "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon.png"
];

self.addEventListener("install", (e) => {
  self.skipWaiting();
  e.waitUntil(caches.open(VER).then((c) => c.addAll(SHELL).catch(() => null)));
});

self.addEventListener("activate", (e) => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((k) => k !== VER).map((k) => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;

  if (req.mode === "navigate") {
    e.respondWith((async () => {
      const cached = await caches.match("./index.html");
      try {
        const net = await fetch(req);
        return net;
      } catch (err) {
        return cached || new Response("Офлайн", { status: 503 });
      }
    })());
    return;
  }

  e.respondWith((async () => {
    const cached = await caches.match(req);
    if (cached) return cached;
    try {
      const net = await fetch(req);
      const cache = await caches.open(VER);
      cache.put(req, net.clone());
      return net;
    } catch (err) {
      return caches.match("./index.html");
    }
  })());
});
"""


def build_sw():
    (OUT / "sw.js").write_text(SW, encoding="utf-8")


def main():
    size = build_html()
    build_manifest()
    build_sw()
    build_icons()
    total = sum(p.stat().st_size for p in OUT.rglob("*")
                if p.is_file() and "src" not in p.parts and not any(part.startswith(".") for part in p.parts))
    print("index.html: %.1f KB" % (size / 1024))
    print("package:    %.1f KB" % (total / 1024))


if __name__ == "__main__":
    main()
