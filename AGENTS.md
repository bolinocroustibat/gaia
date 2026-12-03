# Agent notes

Instructions for humans and automated agents working in this repository. Prefer this file over tool-specific config directories (e.g. no committed `.cursor/` bootstrap).

## Environment bootstrap

- Install **[uv](https://docs.astral.sh/uv/)** if it is not on `PATH`, then install project dependencies from the repo root:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv sync
```

- Use **uv only** for Python (`uv sync`, `uv run …`). Do not use `pip install`.
- Gaia Archive exports need an ESA Cosmos account: `cp .env.example .env` and fill `GAIA_USER` and `GAIA_PASSWORD` (`.env` is ignored by git; never commit credentials).

## Before every commit

Always lint and format **both** Python and the frontend before creating a commit, even if the change looks clean or only touches one language. CI fails if Ruff or Biome would still reformat a file, or if ty or svelte-check finds a type error.

Fix first, then confirm the same checks as CI pass. Do not commit with remaining lint errors, type errors, failing tests or unformatted files.

### Python (repo root)

```bash
uv run ruff check --fix .
uv run ruff format .
uv run ruff check .
uv run ruff format --check .
uv run ty check
uv run pytest
```

### Frontend (`frontend/`)

```bash
cd frontend
bun run format   # biome check --write .
bun run lint     # biome check .
bun run check    # svelte-kit sync && svelte-check
```

## Python commands

Until CLI entry points are registered in `pyproject.toml`, run scripts explicitly:

```bash
uv run scripts/export_data.py
uv run scripts/export_data.py --fetch-gaia
uv run scripts/export_data.py --release dr4 --fetch-gaia
uv run scripts/export_data.py --release dr4 --fetch-companions
uv run scripts/export_data.py --release dr2 --fetch-gaia
uv run scripts/export_data.py --release dr1 --fetch-gaia
uv run scripts/export_data.py --fetch-euclid
```

Processed data is organised by source: `data/processed/{dr2,dr3,dr4}/` for each Gaia catalogue, `data/processed/external/` for NASA and Euclid; the export code lives in `gaia_export/exports/`, one module per catalogue.

When an entry point exists, prefer `uv run export-data` (see README).

## Frontend

- App in `frontend/` (SvelteKit, prerendered with `adapter-static`): English at `/`, French at `/fr/`, each page with its text and meta in its HTML. Chart data is served from `data/processed/` at `/processed` in dev and preview, and copied to `build/processed/` by `bun run build`; `build/` is what gets deployed.
- Use **Bun** in `frontend/` for `install` / `build` when changing the UI.
- Lint and format with **Biome** before every commit (see [Before every commit](#before-every-commit)).

## Data licence

Gaia DR3 — [CC BY-NC 3.0 IGO](https://www.cosmos.esa.int/web/gaia-users/license). Credit: ESA, Gaia DPAC.

## TODO

- **Entrance animations for the charts.** One short animation (0.6 to 0.7 s), played once when a chart first scrolls into view: histograms rise from their axis, the galaxy funnel unrolls downwards, the catalogue strip fills from the left, other charts fade in. Leave the asteroid animation and the 3D Milky Way alone. Guards: a chart already on screen at load stays still (its prerendered content would blink), switching release does not replay it, nothing moves under `prefers-reduced-motion`, and tooltips must still overflow the chart during the reveal. A first version (a Svelte `reveal` action adding a class, the rest in `app.css`) was dropped before review: commit `7282f66`, only in the local reflog.
- **Large Magellanic Cloud section (DR4).** `gaiadr4.lmc_smc_members` lists 24 million stars with LMC and SMC membership probabilities, positions in the disk plane (`x_prime`, `y_prime`) and in-plane velocities (`v_r`, `v_tan`). Two charts would hold up: the galaxy seen face-on (density, showing the bar and the single spiral arm) and its rotation measured star by star. Skip the 3D map by parallax that ESA published: the LMC parallax is about 0.02 mas and its warp shifts it by only a thousandth or two, the size of Gaia's systematics, so an average per cell would not match their work. To check first: the membership probabilities (16.7 M rows with `probability_lmc > 0.5` and 22 M with `probability_smc > 0.5`, out of 24 M), the unit of `x_prime` and `y_prime`, and why `MAX(x_prime)` returns NULL.
- **Euclid DR1 × Gaia DR3 section: run the export.** The code is written and tested (`gaia_export/euclid.py`, `tests/test_euclid.py`) and the site has its two charts, but the section stays hidden until `data/processed/external/euclid/crossmatch.json` exists: IRSA, the NASA mirror that hosts both catalogues, was too slow or down when it was written. Up to 50 fields of 0.05° per band of galactic latitude (four bands, from 15° to 90°), each centred on a Euclid Wide Survey tile; 10 fields are already cached in `data/cache/euclid/`.
  - Run `uv run scripts/export_data.py --fetch-euclid`. Each field is cached as it lands, so a new run resumes; a field that hangs past 15 minutes is skipped and retried next time, and the run stops after 12 failures in a row (the archive is down). Delete `data/cache/euclid/` to download everything again.
  - Check the first results: how many fields each latitude band got; stars should almost all be matched and galaxies almost all "Euclid only"; the brightest star of a field should not land in "doubt" because of the magnitude gap (saturated in Euclid), or the 1-magnitude threshold needs revisiting; "Gaia only" should stay small, a high share points to a field at the edge of the survey; the text's example for "Gaia only" (a star so bright it dazzles Euclid) should match the G magnitudes found.
  - Known risks: `object_id` is only unique within a tile, and the export stops if joining the PHZ classification gives more objects than the catalogue (then also join on `tileid`); the unit of `flux_vis_psf` (µJy) and the G (Vega) against I_E (AB) threshold for very red stars are unconfirmed.
  - Then look at the section in French and English, on desktop and mobile. Possible follow-ups: count objects whose Gaia and Euclid types disagree, compare Gaia's purer quasar selection (`gaia_export/quasars.py`, field by field) with Euclid redshifts, add the Deep Fields (`euclid_dr1_mer_catalogue_deep_survey`).
