# Build the Lab Bench with Blood

Blood and [blood-web](https://github.com/anomalyco/blood-web) generate the static
site. Blood reads the existing YAML and Markdown, highlights Kotlin, writes the
Atom feed and searchable notes, and checks the output.

## Local build

With Blood 0.0.26 on your PATH, run this from the repository root.

```sh
blood-site/build.sh
```

The script fetches the locked dependencies, runs checks, lint and tests, then
compiles and runs the site builder. Serve `blood-site/target/dist/` as the root
of a static HTTP server. The first build needs network access to fetch packages.

The builder verifies internal links, category anchors, adjacent notes, project
counts, search entries, feed IDs and the sitemap. It also checks that the output
contains no WASM or blocking stylesheets. Blood inlines the CSS and controls
each route needs. This repeats some CSS across pages and saves a round trip
on the first visit. The browser uses local fonts and caches the shared Tier 1
theme runtime.

For optional browser tests, run `node blood-site/smoke.cjs` with Playwright
available to Node and Chromium at `/usr/bin/chromium` or `$CHROMIUM`. The test
serves files through Playwright and blocks external requests.

## Preview themes

Open `/?theme=orbit` for the orbital chart or `/?theme=press` for the illustrated
print layout. Use **Bench** to compare the original design. The header toggle
switches light and dark modes. Internal links carry the selection and **×**
restores your saved preference.

The switcher only loads when the URL contains `theme`. The CSS, illustrations
and switcher live in `public/themes/`. Ordinary visits skip these files.

## Content

- Edit the shelf in `_data/projects.yml`. Keep posts in `_posts/YYYY-MM-DD-slug.md`.
  Use YAML front matter with a title and a list of categories. The builder skips
  future dates in UTC and posts with `published: false`.
- Blood's `md` renderer allows trusted HTML for embedded GitHub Gists. Use
  fenced Kotlin blocks for highlighting.
- Edit About in `_pages/about.md` and the missing-page message in `404.md`.
  Blood reads page metadata from the existing files and renders the archive,
  categories and search directly.
- The builder reads site settings from `_config.yml`. Edit the layout in
  `main.blood`, `notes.blood` and `shelf.blood`. Keep shared CSS in `styles.css`
  and page-specific rules in `styles/`. The builder selects files in `assets.blood`.
- When updating the pinned blood-web dependency, refresh
  `runtime/blood-tap.min.js` from the same commit. The Git package omits that file.

## Publication

PR builds save a `blood-site` artifact. The preview job checks GoStatic before
posting a link. If the host is down, extract the artifact and serve the folder
containing `index.html`.

**Before merging**, select **Settings → Pages → Source → GitHub Actions**.
The repository root no longer contains a deployable site. Each push to
`master` builds, verifies and deploys the Blood output. To publish again,
run **Actions → Blood site → Run workflow** on `master`.

To roll back the migration, revert the migration on `master` first. Once
the old site files are back, select **Deploy from a branch** with `master`
and `/ (root)`.
