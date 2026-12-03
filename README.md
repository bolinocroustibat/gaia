# 🛰️ Gaia exploration

What has the Gaia space telescope seen? A dataviz site comparing the Gaia DR1 to DR4 catalogues, with the export tooling and notebooks behind it.

Contributor and agent notes: [AGENTS.md](AGENTS.md).

## 🚀 Setup

```bash
uv sync --all-groups          # Python (uv only)
cd frontend && bun install    # site
cp .env.example .env          # then fill GAIA_USER and GAIA_PASSWORD
```

`.env` holds an [ESA Cosmos](https://gea.esac.esa.int/archive/) account (git ignores it). Exports then log in and get their own job queue: the anonymous one (50 jobs shared by everyone) stays full after a release. Environment variables take precedence over `.env`.

## 🧹 Lint and format

```bash
uv run ruff check . && uv run ruff format --check .   # Python, repo root (notebooks/ excluded)
cd frontend && bun run lint                           # Biome; bun run format to fix
```

## 📦 Processed data

Start from [`data/processed/manifest.json`](data/processed/manifest.json): dataset index, French labels, licence.

```
data/processed/
  manifest.json
  dr1/ … dr4/         one folder per Gaia catalogue: summary/, binned/, points/ (dr4/ also exoplanets/, companions/)
  external/            data from outside Gaia: nasa/giant_orbits.json, euclid/crossmatch.json
```

Each Gaia dataset carries a `release` (`dr1` to `dr4`); external ones have none. The site shows a `DR4 | DR3 | DR2 | DR1` switch on each Gaia chart, opens on DR4, and enables a release when the manifest has an entry with that `id` and `release`. Button tooltips give the release date, or why there is no data.

## 🔄 Regenerate

Code in [`gaia_export/exports/`](gaia_export/exports/), one module per catalogue.

```bash
uv run scripts/export_processed.py                                   # DR3: rebuild manifest entries from files on disk
uv run scripts/export_processed.py --fetch-gaia                      # DR3: download the charts again
uv run scripts/export_processed.py --release dr4 --fetch-gaia        # DR4 charts and black holes
uv run scripts/export_processed.py --release dr4 --fetch-companions  # DR4 exoplanet view
uv run scripts/export_processed.py --release dr2 --fetch-gaia        # DR2: totals, HR diagram, Milky Way
uv run scripts/export_processed.py --release dr1 --fetch-gaia        # DR1: totals, Milky Way (TGAS)
uv run scripts/export_processed.py --fetch-exoplanets --fetch-euclid # external sources
```

Without `--fetch` nothing is downloaded and the manifest date (the footer's last data update) is kept. Each chart is a step that merges its own entries as soon as it is written; a failed step is reported and the others still run. Releases can be exported in any order. HR diagrams run about twenty archive jobs and resume from `*/binned/hr_diagram_bins.partial.json`.

## 🌌 Releases

- **DR4**: catalogue totals, galaxy funnel and distances, binary periods, black holes (`bh_two_body_orbit`), Milky Way, HR diagram. Columns checked in TAP_SCHEMA (2 Dec 2026): `nss_solution_type` is now `solution_type` (pulsating stars and variability-induced movers left out of the binary chart), `non_single_star` moved to `all_source_flags`, FLAME masses and radii are in `ap_xp`. DR4 source ids differ from DR3: match them with `gaiadr4.dr3_neighbourhood`.
- **DR3**: same charts except black holes, where the DR3 view shows Gaia BH1 and BH2 with their discovery values (El-Badry et al. 2023). The disk star sample is DR3 only (no chart uses it).
- **DR2**: catalogue total with the 556,869 Gaia-CRF2 reference quasars (`aux_allwise_agn_gdr2_cross_id` ∪ `aux_iers_gdr2_cross_id`), HR diagram, Milky Way. No non-single stars, galaxy or quasar candidates, exoplanets or black holes: those charts keep DR2 greyed out.
- **DR1**: catalogue total with the 2,191 ICRF2 reference quasars (`aux_qso_icrf2_match`), and a Milky Way sample from the two million TGAS stars (`tgas_source`, the only DR1 parallaxes). No colours, so no HR diagram: every other chart keeps DR1 greyed out.

## 🪐 Exoplanets

One `DR4 | NASA` switch for the section. Both views open on distance to the star, on the same axis: NASA confirmed giant planets, or Gaia DR4 candidates from the orbit, transit and radial-velocity tables (`--fetch-companions`, which also writes the along-scan series of the June 2026 pre-release). DR4 adds orbital period by detection method and transit radius. Distances come from Kepler's third law with the host mass (`m1` in `nss_masses`, or FLAME in `ap_xp` for transits), radii from the transit depth and the host radius.

## 🔭 Euclid

`--fetch-euclid` compares Euclid DR1 with Gaia DR3 where both looked, from the NASA IRSA mirror (`euclid_dr1_mer_catalogue_wide_survey`, `euclid_dr1_phz_classification_wide`, `gaia_dr3_source`). Up to 32 fields of 0.2° fully inside the Wide Survey, over four bands of galactic latitude. A match is sure when exactly one Euclid object sits within 1″ of the Gaia source (moved to the Euclid epoch), the Euclid pipeline linked it (`gaia_id`, 0.3″) and G and I_E differ by less than one magnitude. Field results are cached in `data/cache/euclid/`. The section stays hidden until `external/euclid/crossmatch.json` exists.

Credit: ESA Euclid/Euclid Consortium/NASA/DR1-2026, [doi:10.57780/esa-d079c51](https://doi.org/10.57780/esa-d079c51) (CC BY-NC 3.0 IGO).

## 📜 Licence

[CC BY-NC 3.0 IGO](https://www.cosmos.esa.int/web/gaia-users/license) — Credit: ESA, Gaia DPAC.
