"""Keep the Content-Security-Policy hashes in dist/*.html in step with their inline <script> and <style>.

The pages allow inline code only by its sha256 hash, so any edit to a <script> or <style> block
needs the hash in that page's CSP meta tag updated, or the browser blocks it.

    python3 tools/csp_hashes.py           # rewrite the hashes
    python3 tools/csp_hashes.py --check   # only report, exit 1 if any are stale
"""
import base64, hashlib, pathlib, re, sys

DIST = pathlib.Path(__file__).resolve().parent.parent / 'dist'


def digest(code):
    return "'sha256-" + base64.b64encode(hashlib.sha256(code.encode()).digest()).decode() + "'"


def update(html):
    for tag, directive in (('script', 'script-src'), ('style', 'style-src')):
        blocks = re.findall(rf'<{tag}>(.*?)</{tag}>', html, re.S)
        if not blocks:
            continue
        hashes = ' '.join(digest(block) for block in blocks)
        html, count = re.subn(rf"{directive} 'sha256-[^']+'(?: 'sha256-[^']+')*", f'{directive} {hashes}', html, count=1)
        if count != 1:
            raise SystemExit(f'no {directive} hash list found to update')
    return html


def main():
    check = '--check' in sys.argv
    stale = []
    for page in sorted(DIST.glob('*.html')):
        before = page.read_text(encoding='utf-8')
        after = update(before)
        if after != before:
            stale.append(page.name)
            if not check:
                page.write_text(after, encoding='utf-8')
    if not stale:
        print('all CSP hashes up to date')
    elif check:
        print('stale CSP hashes in:', ', '.join(stale))
        sys.exit(1)
    else:
        print('updated:', ', '.join(stale))


if __name__ == '__main__':
    main()
