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

Always lint and format **both** Python and the frontend before creating a commit, even if the change looks clean or only touches one language. CI fails if Ruff or Biome would still reformat a file, or if ty finds a type error.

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

### Frontend (Biome, `frontend/`)

```bash
cd frontend
bun run format   # biome check --write .
bun run lint     # biome check .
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

- App in `frontend/` (Svelte + Vite). Processed data is served from `data/processed/` at build/dev time.
- Use **Bun** in `frontend/` for `install` / `build` when changing the UI.
- Lint and format with **Biome** before every commit (see [Before every commit](#before-every-commit)).

## Data licence

Gaia DR3 — [CC BY-NC 3.0 IGO](https://www.cosmos.esa.int/web/gaia-users/license). Credit: ESA, Gaia DPAC.

## TODO

- **Large Magellanic Cloud section (DR4).** `gaiadr4.lmc_smc_members` lists 24 million stars with LMC and SMC membership probabilities, positions in the disk plane (`x_prime`, `y_prime`) and in-plane velocities (`v_r`, `v_tan`). Two charts would hold up: the galaxy seen face-on (density, showing the bar and the single spiral arm) and its rotation measured star by star. Skip the 3D map by parallax that ESA published: the LMC parallax is about 0.02 mas and its warp shifts it by only a thousandth or two, the size of Gaia's systematics, so an average per cell would not match their work. To check first: the membership probabilities (16.7 M rows with `probability_lmc > 0.5` and 22 M with `probability_smc > 0.5`, out of 24 M), the unit of `x_prime` and `y_prime`, and why `MAX(x_prime)` returns NULL.
