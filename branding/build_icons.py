"""Render Mitthu's icon set from the master SVG with macOS tools only (qlmanage, sips, iconutil)."""
import re, shutil, struct, subprocess, sys
from pathlib import Path

here = Path(__file__).parent
out = here / "out"  # rendered set; copy out/icons/* to electron/build/icons, favicon.svg to electron/public; shutil.rmtree(out, ignore_errors=True); out.mkdir()
master = (here / "mitthu.svg").read_text()

def render(svg_text: str, name: str, size: int) -> Path:
    src = out / f"{name}.svg"; src.write_text(svg_text)
    subprocess.run(["qlmanage", "-t", "-s", str(max(size, 512)), "-o", str(out), str(src)],
                   check=True, capture_output=True)
    big = out / f"{name}.svg.png"; dst = out / f"{name}-{size}.png"
    subprocess.run(["sips", "-z", str(size), str(size), str(big), "--out", str(dst)], check=True, capture_output=True)
    return dst

def inner(svg: str) -> tuple[str, str]:
    defs = re.search(r"<defs>(.*?)</defs>", svg, re.S).group(1)
    body = re.sub(r"<defs>.*?</defs>", "", re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1), flags=re.S)
    return defs, body

defs, body = inner(master)
# macOS app icon: tile at Apple's 824/1024 grid, centred, soft drop shadow.
s = 51.5 / 60; off = (64 - 51.5) / 2 - 2 * s
padded = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>{defs}
<filter id="drop" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="1.1"/><feOffset dy="0.9"/><feComponentTransfer><feFuncA type="linear" slope="0.35"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<g filter="url(#drop)" transform="translate({off:.3f} {off:.3f}) scale({s:.4f})">{body}</g></svg>'''

# Tray (menu bar) template: black + alpha only; eye punched out.
tray_core = '''<g fill="#000" fill-rule="evenodd">
<path d="M10 28a15 15 0 1 0 30 0a15 15 0 1 0-30 0ZM27.6 25a3.4 3.4 0 1 0 6.8 0a3.4 3.4 0 1 0-6.8 0Z"/>
<path d="M36 18.6C41 18 48 22 48.5 31c.1 2.5-.5 4.5-1.7 6-.8-3-3.3-4.8-7.3-5-1.3 0-2.5.2-3.5.6Z"/>
<path d="M33 33.5c5-1.1 9.5.1 10.5 2.1-1.5 3-5 4-7.5 2.6-1.5-.8-2.5-2.2-3-4.7Z"/>
</g>
<path d="M51.5 25.5c2.5 3 2.5 8 0 11M55.5 21.5c4 5 4 14 0 19" fill="none" stroke="#000" stroke-width="3.6" stroke-linecap="round"/>'''
tray = f'<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 64 64">\n{tray_core}\n</svg>\n'
tray_rec = f'<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 64 64">\n{tray_core}\n<circle cx="53" cy="53" r="7" fill="#000"/>\n</svg>\n'
tray_rec_colour = tray_rec.replace('fill="#000"', 'fill="#1C7A3C"').replace('stroke="#000"', 'stroke="#1C7A3C"').replace(
    '<circle cx="53" cy="53" r="7" fill="#1C7A3C"/>', '<circle cx="53" cy="53" r="7" fill="#E5322D"/>')

NOSIZE = ' width="36" height="36"'
icons = out / "icons"; icons.mkdir()
shutil.copy(render(master, "full", 512), icons / "icon.png")
shutil.copy(render(master, "full", 32), icons / "32x32.png")
shutil.copy(render(padded, "padded", 512), icons / "icon-macos.png")
shutil.copy(render(tray.replace(NOSIZE, ""), "tray", 36), icons / "trayTemplate.png")
shutil.copy(render(tray_rec.replace(NOSIZE, ""), "trayrec", 36), icons / "trayRecordingTemplate.png")
shutil.copy(render(tray_rec_colour.replace(NOSIZE, ""), "trayreccol", 32), icons / "tray-recording.png")
(icons / "trayTemplate.svg").write_text(tray)
(icons / "trayRecordingTemplate.svg").write_text(tray_rec)
(icons / "favicon.svg").write_text(master)

iconset = out / "mitthu.iconset"; iconset.mkdir()
for px in (16, 32, 128, 256, 512):
    shutil.copy(render(padded, "padded", px), iconset / f"icon_{px}x{px}.png")
    shutil.copy(render(padded, "padded", px * 2), iconset / f"icon_{px}x{px}@2x.png")
subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(icons / "icon.icns")], check=True)

pngs = [(px, render(master, "full", px).read_bytes()) for px in (16, 24, 32, 48, 64, 128, 256)]
head = struct.pack("<HHH", 0, 1, len(pngs)); entries = b""; data = b""; offset = 6 + 16 * len(pngs)
for px, png in pngs:
    entries += struct.pack("<BBBBHHII", px % 256, px % 256, 0, 0, 1, 32, len(png), offset + len(data)); data += png
(icons / "icon.ico").write_bytes(head + entries + data)
for f in sorted(icons.iterdir()): print(f.name, f.stat().st_size)
