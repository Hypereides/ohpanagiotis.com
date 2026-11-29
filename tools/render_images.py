"""Render the share cards and favicons in dist/ from the HTML sources in design/.

Uses headless Google Chrome (so Gentium Plus loads from Google Fonts like on the site) and Pillow.

    python3 tools/render_images.py
"""
import pathlib, shutil, subprocess, tempfile
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
DESIGN, DIST = ROOT / 'design', ROOT / 'dist'
CHROME = shutil.which('google-chrome-stable') or shutil.which('google-chrome') or shutil.which('chromium')


def screenshot(page, out, width, height):
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([
            CHROME, '--headless=new', '--disable-gpu', '--no-first-run', f'--user-data-dir={profile}',
            '--hide-scrollbars', '--force-device-scale-factor=1', f'--window-size={width},{height}',
            '--virtual-time-budget=8000', f'--screenshot={out}', page.as_uri(),
        ], check=True, capture_output=True)


def rounded(image, size):
    scale = size * 8
    mask = Image.new('L', (scale, scale), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, scale - 1, scale - 1), radius=round(scale * .22), fill=255)
    image = image.convert('RGBA')
    image.putalpha(mask.resize((size, size), Image.LANCZOS))
    return image


def main():
    if not CHROME:
        raise SystemExit('Google Chrome or Chromium is needed')
    with tempfile.TemporaryDirectory() as work:
        work = pathlib.Path(work)
        for source, target in (('share-home.html', 'og.jpg'), ('share-typing.html', 'og-typing.jpg')):
            shot = work / f'{target}.png'
            screenshot(DESIGN / source, shot, 1200, 630)
            Image.open(shot).convert('RGB').save(DIST / target, quality=88, optimize=True, progressive=True)

        # design/icon.html lays the icons out left to right at these sizes, 20px apart, 20px from the edge
        shot = work / 'icons.png'
        screenshot(DESIGN / 'icon.html', shot, 1240, 560)
        sheet, x, icons = Image.open(shot).convert('RGB'), 20, {}
        for size in (16, 32, 48, 180, 512):
            icons[size] = sheet.crop((x, 20, x + size, 20 + size))
            x += size + 20

    tab = [rounded(icons[size], size) for size in (16, 32, 48)]
    tab[2].save(DIST / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)], append_images=tab[:2])
    rounded(icons[512], 512).resize((192, 192), Image.LANCZOS).save(DIST / 'icon-192.png', optimize=True)
    icons[180].save(DIST / 'apple-touch-icon.png', optimize=True)  # iOS rounds the corners itself
    print('rendered og.jpg, og-typing.jpg, favicon.ico, icon-192.png, apple-touch-icon.png')


if __name__ == '__main__':
    main()
