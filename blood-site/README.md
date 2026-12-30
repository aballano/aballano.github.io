# blood-site prototype

A small static-site prototype for `aballano.github.io`, built with the official
[`anomalyco/blood-web`](https://github.com/anomalyco/blood-web) Git dependency.
The Jekyll site remains the production site; this directory is a separate experiment.

## Scope

- Reuses the current Lab Bench stylesheet and identity section.
- Renders a static homepage with `web.build.Site`.
- Uses Blood's Tier 1 `blood-tap` runtime for dark/light theme controls.
- Emits no WASM and no Tier 2 boot runtime.
- Does **not** yet migrate the project shelf, posts, search, archive, RSS, or deployment.

## Dependency

`package.blood` and `package.lock` pin blood-web to commit
`7455e0ebf55a8fe4691380ed100dc1eef2054687`.

The required Tier 1 runtime is copied from that same commit into
`runtime/blood-tap.min.js`, because Blood Git dependencies do not include the
repository's `js/` directory.

## Build

From this directory, with Blood `0.0.26` on `PATH`:

```sh
blood check --all-errors
blood lint
blood build aballano_site.main -o target/blood-site-build
./target/blood-site-build
```

The static site is written to `target/dist/`. The builder prints per-page runtime
and byte reports. No Node, npm, Vite, or WASM toolchain is needed for this slice.

## Next slices

1. Port `_data/projects.yml` into a maintainable Blood data source and render the shelf.
2. Port posts with a Markdown pipeline, then archive, categories, and adjacent-post links.
3. Port search and RSS, preserving existing URLs and metadata.
4. Add a CI deployment only after the prototype has feature parity and a visual review.
