"""Regenerate OpenHaven brand assets from source imagery.

Sources live in assets/brand/sources/ (Gemini-generated originals).
Requires Pillow + numpy. Run from anywhere; paths are resolved relative
to this file. Outputs:

  - app/assets/branding/*.png          (in-app branding, transparent bg)
  - assets/brand/openhaven/*.png/.svg  (repo brand kit; SVGs embed the PNGs)
  - Android launcher icons             (mipmap-*/ic_launcher*.png)
  - iOS AppIcon + LaunchImage sets

Brand palette (sampled from sources):
  navy bg    #0F1623  (15, 22, 35)
  orange     #F99C63  (249, 156, 99)
  emblem warm #F28564, cool #5271B9
  light ink  #162032  (22, 32, 50)
  muted      #B7C2CF  (183, 194, 207)
"""
import base64
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent          # assets/brand
REPO = ROOT.parent.parent                        # repo root
SRC = ROOT / "sources"
BRAND = ROOT / "openhaven"
APP_BRAND = REPO / "app" / "assets" / "branding"
ANDROID_RES = REPO / "app" / "android" / "app" / "src" / "main" / "res"
IOS_ASSETS = REPO / "app" / "ios" / "Runner" / "Assets.xcassets"

NAVY = (15, 22, 35)
INK = (22, 32, 50)
MUTED = (183, 194, 207)
LIGHT_BG = (244, 245, 247)


def lum(a):
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def sat(a):
    return a.max(-1) - a.min(-1)


def keep_large_components(mask_img, min_frac=0.02):
    """Drop small isolated specks (dots, stray streaks) from a binary mask.
    Keeps components with area >= min_frac * largest component area."""
    from collections import deque
    arr = np.asarray(mask_img) > 127
    visited = np.zeros(arr.shape, bool)
    comps = []
    while True:
        ys, xs = np.where(arr & ~visited)
        if len(ys) == 0:
            break
        seed = (int(ys[0]), int(xs[0]))
        q = deque([seed])
        visited[seed] = True
        comp = []
        while q:
            y, x = q.popleft()
            comp.append((y, x))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < arr.shape[0] and 0 <= nx < arr.shape[1] and arr[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))
        comps.append(comp)
    if not comps:
        return mask_img
    largest = max(len(c) for c in comps)
    out = np.zeros(arr.shape, np.uint8)
    for c in comps:
        if len(c) >= min_frac * largest:
            for y, x in c:
                out[y, x] = 255
    return Image.fromarray(out)


def denoise_alpha(alpha, min_frac=0.01, thresh=8):
    """Zero out alpha in connected components smaller than min_frac * largest.

    Unlike keep_large_components (which returns a hard 0/255 mask), this keeps
    the soft anti-aliased edges of the surviving components and only clears
    isolated noise specks.
    """
    from collections import deque
    arr = alpha > thresh
    visited = np.zeros(arr.shape, bool)
    comps = []
    while True:
        ys, xs = np.where(arr & ~visited)
        if len(ys) == 0:
            break
        seed = (int(ys[0]), int(xs[0]))
        q = deque([seed])
        visited[seed] = True
        comp = []
        while q:
            y, x = q.popleft()
            comp.append((y, x))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < arr.shape[0] and 0 <= nx < arr.shape[1] and arr[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))
        comps.append(comp)
    if not comps:
        return alpha
    largest = max(len(c) for c in comps)
    out = alpha.copy()
    for c in comps:
        if len(c) < min_frac * largest:
            for y, x in c:
                out[y, x] = 0
    return out


def extract_emblem():
    """House/H emblem using the source's NATIVE alpha channel.

    The Gemini source (emblem-source.png) is already RGBA with clean
    transparency — a single connected component with soft anti-aliased edges.
    We use that alpha directly instead of re-deriving a mask from saturation,
    which clipped soft edges and dropped low-saturation details.
    """
    img = Image.open(SRC / "emblem-source.png").convert("RGBA")
    a = np.asarray(img).astype(np.float32)
    alpha = denoise_alpha(a[..., 3].astype(np.uint8), 0.01)
    ys, xs = np.where(alpha > 100)
    pad = 10
    y0, y1 = max(0, ys.min() - pad), min(alpha.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(alpha.shape[1], xs.max() + pad + 1)
    out = np.dstack([a[..., :3].astype(np.uint8), alpha.astype(np.uint8)])
    return Image.fromarray(out, "RGBA").crop((x0, y0, x1, y1))


def extract_lockup():
    """Returns (emblem_rgba, wordmark_rgba, full_lockup_rgba) from the
    landscape lockup source (dark navy bg, letterboxed)."""
    img = Image.open(SRC / "lockup-source.jpeg").convert("RGB")
    a = np.asarray(img).astype(np.float32)
    l = lum(a)
    # trim pure-black letterbox bars
    dark = l < 10
    good_rows = np.where(dark.mean(axis=1) < 0.92)[0]
    good_cols = np.where(dark.mean(axis=0) < 0.92)[0]
    a = a[good_rows[0]:good_rows[-1] + 1, good_cols[0]:good_cols[-1] + 1]
    # background = navy (median of dark pixels)
    bg = np.median(a[lum(a) < 45], axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(-1))
    alpha = np.clip((dist - 15) * 255.0 / 45.0, 0, 255).astype(np.uint8)
    # drop specks
    am = Image.fromarray(alpha).filter(ImageFilter.MedianFilter(3))
    alpha = np.asarray(am)
    alpha = denoise_alpha(alpha, 0.01)   # drop stray specks (e.g. below the mark)
    rgba = np.dstack([a.astype(np.uint8), alpha])

    # find internal gap (columns with no content) to split mark / wordmark,
    # searching only within the content range (ignore navy margins).
    # A column counts as content only with >= 5 opaque pixels (noise specks
    # in the margins must not shift the range or win the "largest gap").
    col_has = ((alpha > 8).sum(axis=0) >= 5)
    idx = np.where(col_has)[0]
    lo, hi = int(idx[0]), int(idx[-1])
    internal = np.where(~col_has[lo:hi + 1])[0] + lo
    split = (lo + hi) // 2  # fallback
    if len(internal):
        runs, start = [], internal[0]
        for i in range(1, len(internal)):
            if internal[i] != internal[i - 1] + 1:
                runs.append((start, internal[i - 1]))
                start = internal[i]
        runs.append((start, internal[-1]))
        best = max(runs, key=lambda r: r[1] - r[0])
        if best[1] - best[0] >= 8:  # a real gap, not letter spacing
            split = (best[0] + best[1]) // 2

    def crop_region(arr_rgba, x_lo, x_hi):
        sub = arr_rgba[:, x_lo:x_hi]
        ys, xs = np.where(sub[..., 3] > 8)
        return Image.fromarray(sub, "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

    mark = crop_region(rgba, 0, split)
    word = crop_region(rgba, split, alpha.shape[1])
    full = crop_region(rgba, 0, alpha.shape[1])
    return mark, word, full


def recolor_white_to_ink(img):
    """White wordmark parts -> dark ink (for light backgrounds). Keeps colors."""
    arr = np.asarray(img).astype(np.float32)
    rgb = arr[..., :3]
    l = lum(rgb)
    s = sat(rgb)
    w = np.clip((l - 150) / 70.0, 0, 1) * np.clip((60 - s) / 30.0, 0, 1)
    out = rgb * (1 - w[..., None]) + np.array(INK, dtype=np.float32) * w[..., None]
    out = np.dstack([np.clip(out, 0, 255).astype(np.uint8), arr[..., 3].astype(np.uint8)])
    return Image.fromarray(out, "RGBA")


def scale_to_width(img, width):
    h = max(1, int(img.height * width / img.width))
    return img.resize((width, h), Image.LANCZOS)


def center_on(img, cw, ch, bg=None):
    canvas = Image.new("RGBA", (cw, ch), (bg + (255,)) if bg else (0, 0, 0, 0))
    canvas.alpha_composite(img, ((cw - img.width) // 2, (ch - img.height) // 2))
    return canvas


def fit_frac(img, cw, ch, frac):
    tw, th = cw * frac, ch * frac
    r = min(tw / img.width, th / img.height)
    return center_on(img.resize((max(1, int(img.width * r)), max(1, int(img.height * r))), Image.LANCZOS), cw, ch)


def monochrome_white(img):
    arr = np.asarray(img)
    rgb = np.full_like(arr[..., :3], 244)
    rgb[..., 1] = 245
    rgb[..., 2] = 247
    return Image.fromarray(np.dstack([rgb, arr[..., 3]]), "RGBA")


def save_png(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", optimize=True)
    print(f"  wrote {path.relative_to(REPO)} ({img.width}x{img.height})")


def svg_embed(png_path, w, h, title, desc):
    b64 = base64.b64encode(png_path.read_bytes()).decode()
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">\n'
        f'  <title id="title">{title}</title>\n'
        f'  <desc id="desc">{desc}</desc>\n'
        f'  <image width="{w}" height="{h}" '
        f'href="data:image/png;base64,{b64}"/>\n'
        f'</svg>\n'
    )


def main():
    print("extracting emblem ...")
    emblem = extract_emblem()
    print("emblem size:", emblem.size)
    print("extracting lockup ...")
    mark, word, lockup = extract_lockup()
    print("mark:", mark.size, "word:", word.size, "lockup:", lockup.size)

    # --- light/dark wordmark variants ---
    word_light = recolor_white_to_ink(word)

    # --- app branding icons (transparent bg) ---
    icon_light = center_on(scale_to_width(emblem, 195), 256, 256)
    icon_dark = icon_light  # gradient mark reads on both themes
    for p in (APP_BRAND / "openhaven-icon.png", APP_BRAND / "openhaven-icon-dark.png",
              BRAND / "openhaven-icon.png", BRAND / "openhaven-icon-dark.png"):
        save_png(icon_light, p)
    save_png(center_on(monochrome_white(scale_to_width(emblem, 195)), 256, 256), BRAND / "openhaven-icon-on-accent.png")
    save_png(center_on(scale_to_width(emblem, 717), 1024, 1024), BRAND / "openhaven-app-icon.png")

    # --- horizontal logos (mark + wordmark, from the lockup) ---
    horiz_light = fit_frac(lockup, 1200, 360, 0.88)
    # recolor: rebuild light variant from lockup (white -> ink)
    horiz_light = recolor_white_to_ink(horiz_light)
    horiz_dark = fit_frac(lockup, 1200, 360, 0.88)
    for p in (APP_BRAND / "openhaven-logo-horizontal.png", BRAND / "openhaven-logo-horizontal.png"):
        save_png(horiz_light, p)
    for p in (APP_BRAND / "openhaven-logo-horizontal-dark.png", BRAND / "openhaven-logo-horizontal-dark.png"):
        save_png(horiz_dark, p)

    # --- vertical logos (emblem above wordmark) ---
    def compose_vertical(wordmark_img):
        e = scale_to_width(emblem, 290)
        w_ = scale_to_width(wordmark_img, 380)
        gap = 30
        total = e.height + gap + w_.height
        canvas = Image.new("RGBA", (520, 640), (0, 0, 0, 0))
        y0 = (640 - total) // 2
        canvas.alpha_composite(e, ((520 - e.width) // 2, y0))
        canvas.alpha_composite(w_, ((520 - w_.width) // 2, y0 + e.height + gap))
        return canvas

    for p in (APP_BRAND / "openhaven-logo-vertical.png", BRAND / "openhaven-logo-vertical.png"):
        save_png(compose_vertical(word_light), p)
    for p in (APP_BRAND / "openhaven-logo-vertical-dark.png", BRAND / "openhaven-logo-vertical-dark.png"):
        save_png(compose_vertical(word), p)

    # --- social card ---
    card = Image.new("RGB", (1200, 630), NAVY)
    d = ImageDraw.Draw(card)
    for x in range(14, 1200, 28):
        for y in range(14, 630, 28):
            d.ellipse((x, y, x + 2, y + 2), fill=(32, 38, 50))
    # Larger lockup, vertically centered as one block with the tagline, so the
    # card no longer carries a heavy empty band at the bottom.
    lockup_small = scale_to_width(lockup, 800)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 30)
    except OSError:
        font = ImageFont.load_default()
    tagline = "Keep your family close without giving up your privacy"
    tw = d.textlength(tagline, font=font)
    tb = d.textbbox((0, 0), tagline, font=font)
    th = tb[3] - tb[1]
    gap = 30
    block_h = lockup_small.height + gap + th
    y0 = (630 - block_h) // 2
    card.paste(lockup_small, ((1200 - lockup_small.width) // 2, y0), lockup_small)
    d.text(((1200 - tw) / 2, y0 + lockup_small.height + gap), tagline, font=font, fill=MUTED)
    save_png(card, BRAND / "openhaven-social-card.png")

    # --- SVGs (embed PNGs, refreshed titles/descs) ---
    svg_meta = {
        "openhaven-app-icon.png": ("OpenHaven app icon", "Gradient house-and-H emblem, OpenHaven app icon."),
        "openhaven-icon.png": ("OpenHaven icon", "Gradient house-and-H emblem for light backgrounds."),
        "openhaven-icon-dark.png": ("OpenHaven icon (dark)", "Gradient house-and-H emblem for dark backgrounds."),
        "openhaven-icon-on-accent.png": ("OpenHaven icon on accent", "White monochrome emblem for accent surfaces."),
        "openhaven-logo-horizontal.png": ("OpenHaven horizontal logo", "House-and-H emblem followed by the OpenHaven wordmark, dark ink text for light backgrounds."),
        "openhaven-logo-horizontal-dark.png": ("OpenHaven horizontal logo (dark)", "House-and-H emblem followed by the OpenHaven wordmark, light text for dark backgrounds."),
        "openhaven-logo-vertical.png": ("OpenHaven vertical logo", "House-and-H emblem above the OpenHaven wordmark, dark ink text for light backgrounds."),
        "openhaven-logo-vertical-dark.png": ("OpenHaven vertical logo (dark)", "House-and-H emblem above the OpenHaven wordmark, light text for dark backgrounds."),
        "openhaven-social-card.png": ("OpenHaven social card", "OpenHaven logo lockup with tagline on a navy background."),
    }
    for name, (title, desc) in svg_meta.items():
        png = BRAND / name
        im = Image.open(png)
        (BRAND / name.replace(".png", ".svg")).write_text(svg_embed(png, im.width, im.height, title, desc))
        print(f"  wrote {name.replace('.png', '.svg')}")

    # --- Android launcher icons ---
    for dens, px in [("mdpi", 108), ("hdpi", 162), ("xhdpi", 216), ("xxhdpi", 324), ("xxxhdpi", 432)]:
        fg = center_on(scale_to_width(emblem, int(px * 0.66)), px, px)
        save_png(fg, ANDROID_RES / f"mipmap-{dens}" / "ic_launcher_foreground.png")
    for dens, px in [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)]:
        legacy = center_on(scale_to_width(emblem, int(px * 0.60)), px, px, bg=NAVY)
        save_png(legacy, ANDROID_RES / f"mipmap-{dens}" / "ic_launcher.png")

    # Android splash logo (replaces the old vector; @drawable/launch_logo
    # resolves to this PNG; the layer-list forces 72dp on screen).
    save_png(center_on(scale_to_width(emblem, 288), 288, 288),
             ANDROID_RES / "drawable-nodpi" / "launch_logo.png")

    # --- iOS AppIcon ---
    master = center_on(scale_to_width(emblem, int(1024 * 0.60)), 1024, 1024, bg=NAVY).convert("RGB")
    import json
    contents = json.loads((IOS_ASSETS / "AppIcon.appiconset" / "contents.json").read_text())
    for entry in contents["images"]:
        fn = entry["filename"]
        base = float(entry["size"].split("x")[0])
        mult = float(entry["scale"].rstrip("x"))
        px = int(round(base * mult))
        master.resize((px, px), Image.LANCZOS).save(IOS_ASSETS / "AppIcon.appiconset" / fn, "PNG", optimize=True)
        print(f"  wrote AppIcon {fn} ({px}x{px})")

    # --- iOS LaunchImage ---
    for (w, h), dark in [((168, 185), False), ((336, 370), False), ((504, 555), False),
                         ((168, 185), True), ((336, 370), True), ((504, 555), True)]:
        bg = NAVY if dark else LIGHT_BG
        canvas = center_on(scale_to_width(emblem, int(min(w, h) * 0.62)), w, h, bg=bg)
        name = "LaunchImage" + ("-dark" if dark else "") + ("@2x" if w == 336 else "@3x" if w == 504 else "")
        save_png(canvas, IOS_ASSETS / "LaunchImage.imageset" / f"{name}.png")

    print("done.")


if __name__ == "__main__":
    main()