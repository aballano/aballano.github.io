# Build the Lab Bench with Blood

Blood renders the site with [blood-web](https://github.com/anomalyco/blood-web).
Python reads the existing YAML and Markdown, highlights Kotlin, and writes the
Atom feed and search index. The browser uses the Tier 1 theme runtime and small
scripts for the shelf and search. No WASM toolchain is required.

## Local build

Use Blood 0.0.26 and Python 3.11 or newer. From the repository root, run

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r blood-site/requirements.txt
blood-site/build.sh
python3 -m http.server 8000 --directory blood-site/target/dist
```

Open http://localhost:8000/. Keep the virtual environment outside the Blood
package because Blood rejects symlinks in its source tree.

The build runs Blood checks, lint, compilation and static verification. To
exercise the controls and responsive layout, run `node blood-site/smoke.cjs`
with Playwright available to Node and Chromium at `/usr/bin/chromium` or
`$CHROMIUM`. The test serves files through Playwright and blocks external requests.

## Content

- Edit the shelf in `_data/projects.yml`. Keep posts in `_posts/YYYY-MM-DD-slug.md`.
  Use YAML front matter with a title and a list of categories. Markdown supports
  tables, strikethrough, Kotlin fences and trusted HTML such as GitHub Gists.
  Post bodies do not run Liquid templates.
- Edit About in `_pages/about.md` and the missing-page message in `404.md`.
  Blood renders the archive, categories and search directly. Their Liquid
  counterparts support the old Jekyll build.
- The builder reads site settings from `_config.yml`. Edit the Blood layout in
  `main.blood`, `notes.blood`, `shelf.blood` and `styles.css`.
- When updating the pinned blood-web dependency, refresh
  `runtime/blood-tap.min.js` from the same commit. The Git package omits that file.

## Publication

PR builds save a `blood-site` artifact. The preview job checks GoStatic before
posting a link. If the host is down, extract the artifact and run
`python3 -m http.server 8000` from the folder containing `index.html`.

After checking the preview and merging, select **Settings → Pages → Source →
GitHub Actions** and run **Actions → Blood site → Run workflow** on `master`.
Subsequent pushes to `master` deploy the verified output. While Pages uses
branch publishing, the workflow skips deployment and Jekyll stays in service.
To roll back, select **Deploy from a branch** with `master` and `/ (root)`.
