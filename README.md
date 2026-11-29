# ohpanagiotis.com

My personal site: a short introduction and a typing test, at [ohpanagiotis.com](https://ohpanagiotis.com).

Plain HTML, CSS and JavaScript. No framework, no build step, no trackers.

## Layout

```
dist/      the site exactly as it is served
design/    HTML sources for the share images and the favicon
tools/     local preview server and helper scripts
```

## Run it locally

```sh
python3 tools/preview.py dist 8787
```

Then open http://127.0.0.1:8787. The preview server handles URLs the way Cloudflare Pages does
(`/typing` serves `typing.html`, unknown paths get `404.html`).

## Editing

Each page carries a strict Content-Security-Policy that allows inline `<script>` and `<style>` only by
their sha256 hash. After changing either, update the hashes or the browser will block the code:

```sh
python3 tools/csp_hashes.py          # rewrite stale hashes
python3 tools/csp_hashes.py --check  # verify only
```

The share images (`og.jpg`, `og-typing.jpg`) and the favicons are rendered from `design/` with headless
Chrome and Pillow:

```sh
python3 tools/render_images.py
```

## Deploying

The site is hosted on Cloudflare Pages, connected to this repository:

- every push to `main` is deployed to ohpanagiotis.com
- every other branch gets its own preview at `<branch>.ohpanagiotis-com.pages.dev`

Before publishing, the build runs `python3 tools/csp_hashes.py --check`, so a page with a stale CSP hash
fails the build instead of going live. Cloudflare serves `dist/` as is; `dist/_headers` sets the HTTP
security headers.

## License

The code (HTML structure, CSS, JavaScript and the scripts in `tools/`) is under the [MIT License](LICENSE).

The content is not: the writing, the photos of me and my name are © Panagiotis Polymeros, all rights reserved.
Please don't reuse them.
