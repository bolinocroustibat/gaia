# Gaia DR3 exploration

Notebooks and export tooling for Gaia DR3 data used in frontend dataviz prototypes.

Contributor and agent setup (uv, scripts, frontend): see [AGENTS.md](AGENTS.md).

## Lint and format

Python ([Ruff](https://docs.astral.sh/ruff/), `uv sync --all-groups`) — repo root; `notebooks/` excluded:

```bash
uv run ruff check . && uv run ruff format --check .
```

Frontend ([Biome](https://biomejs.dev/), `cd frontend && bun install`):

```bash
bun run lint    # check
bun run format  # fix
```

## Frontend-ready JSON

Processed assets live under [`data/processed/`](data/processed/). Start from [`data/processed/manifest.json`](data/processed/manifest.json) (dataset index, French labels, licence).

Regenerate locally:

```bash
uv run scripts/export_processed.py              # galaxies; keeps the colour–luminosity diagram already on disk
uv run scripts/export_processed.py --fetch-gaia # + archive counts, disk star sample, absolute-magnitude diagram, galaxy distances, binary periods
uv run scripts/export_processed.py --release dr4 --fetch-gaia        # DR4 catalogue charts
uv run scripts/export_processed.py --release dr4 --fetch-companions  # DR4 exoplanet view
```

`--fetch-euclid` compares Euclid DR1 with Gaia DR3 where both telescopes looked. Both catalogues are read from the NASA IRSA mirror (`euclid_dr1_mer_catalogue_wide_survey`, `euclid_dr1_phz_classification_wide`, `gaia_dr3_source`). One upload query probes a grid of points and keeps up to 32 fields of 0.2° radius that lie fully inside the Euclid Wide Survey, spread over four bands of galactic latitude. Per field, Euclid objects are only counted on the server; the Euclid objects within 1″ of a Gaia source (moved to the Euclid epoch) are downloaded. A match is sure when exactly one Euclid object sits within 1″, the Euclid pipeline linked it (`gaia_id`, 0.3″), and G and I_E differ by less than one magnitude. Raw field results are cached under `data/cache/euclid/`; delete that folder to refetch. The output, `data/processed/summary/euclid_crossmatch.json`, feeds the two charts of the Euclid section, which stays hidden until the file exists.

Euclid DR1 credit: ESA Euclid/Euclid Consortium/NASA/DR1-2026, [doi:10.57780/esa-d079c51](https://doi.org/10.57780/esa-d079c51) (CC BY-NC 3.0 IGO).

`--release dr4 --fetch-gaia` writes the DR4 versions of the catalogue charts under `data/processed/dr4/`: catalogue totals and galaxy funnel, galaxy distances, binary periods, the Milky Way sample, and the colour–luminosity diagram (about twenty archive jobs, resumable through `dr4/binned/hr_diagram_bins.partial.json`). Each chart is merged into the manifest as soon as it is written, with the label and help text of its DR3 entry; a failed chart is reported and the others still run. Run the DR3 export first, since the DR4 entries copy the DR3 ones. The disk star sample stays on DR3 (no chart uses it).

DR4 column changes handled by the export (checked in TAP_SCHEMA on 2 December 2026): `nss_two_body_orbit.nss_solution_type` is now `solution_type`, with new solution types (pulsating stars and variability-induced movers are left out of the binary chart); `non_single_star` moved from `gaia_source` to `all_source_flags`; FLAME host masses and radii are in `ap_xp`. DR4 source ids differ from DR3 ones: use `gaiadr4.dr3_neighbourhood` to match them.

`--fetch-companions` writes planet candidates from the DR4 orbit, transit, and radial-velocity tables, plus the along-scan series of the June 2026 pre-release (12 sources, three of them with orbits).

Anonymous archive jobs share one queue of 50 jobs, which stays full after a release. Set `GAIA_USER` and `GAIA_PASSWORD` (an ESA Cosmos account) in the environment and every export logs in and uses its own queue. Never write them in the repository.

Each Gaia dataset in the manifest carries a `release` (`"dr3"` or `"dr4"`); datasets from other sources, such as the NASA exoplanet orbits, have none. The site shows a `DR4 | DR3` switch on every Gaia visualization, enables a release once the manifest lists an entry with the same `id` and that `release`, and opens on DR4 when it exists. DR4 files go under `data/processed/dr4/`. Each export only replaces its own entries: `--release dr4 --fetch-companions` merges the DR4 exoplanet entries into `manifest.json`, and the DR3 export keeps them.

The exoplanet section has one switch for the whole section, `DR4 | NASA`, on DR4 by default. NASA shows the confirmed giant planets. Both views share the section title and chapo and open on the same chart, distance to the star: NASA draws the confirmed giant planets, DR4 the Gaia candidates, on the same axis (the DR4 chart loads the NASA file only to set it). DR4 then adds orbital period by detection method and transit radius against distance. Distances come from Kepler's third law with the host mass (`m1` in `nss_masses`, or FLAME in `ap_xp` for transits), and radii from the transit depth and the host radius.

**Licence:** [CC BY-NC 3.0 IGO](https://www.cosmos.esa.int/web/gaia-users/license) — Credit: ESA, Gaia DPAC.
