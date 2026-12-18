# What has the Gaia space telescope seen?

A dataviz site comparing the four Gaia catalogues (DR1 to DR4), and the Python tooling that turns the Gaia Archive into the small JSON files the site reads.

Contributor and agent notes, including the checks to run before a commit: [AGENTS.md](AGENTS.md).

## 🚀 Setup

```bash
uv sync                       # Python tooling (use uv only, never pip)
cd frontend && bun install    # site
cp .env.example .env          # then fill in GAIA_USER and GAIA_PASSWORD
```

**Gaia Archive account.** Exports query the [Gaia Archive](https://gea.esac.esa.int/archive/). Without an account, queries wait in a queue shared by every anonymous user, which stays full for days after a new release. With a free ESA Cosmos account in `.env`, they run in your own queue. Nothing else needs an account.

**Run the site.** `cd frontend && bun run dev`. The site reads the files in `data/processed/` directly, so you only need to export data again to change it.

## 📦 The data

### Where it comes from

| Source | What we take | Access |
|---|---|---|
| Gaia DR1, DR2, DR3, DR4 | catalogue counts, star samples, orbits of binaries, black holes, planet candidates, asteroids | Gaia Archive (ADQL), account recommended |
| NASA Exoplanet Archive | confirmed giant planets, to compare with Gaia's candidates | public TAP service |
| Euclid DR1 | a comparison with Gaia DR3 on a few sky fields | NASA IRSA mirror, public |

### What it looks like

Every chart is one JSON file, small enough to load in a browser (15 MB at most, checked on export). There are four kinds:

- **summary**: a handful of counts (catalogue totals, galaxy funnel);
- **binned**: histograms counted in the archive or from a download (HR diagram, orbital periods, asteroid distances), so millions of sources fit in a few kilobytes;
- **points**: a sample of sources, one row each, in a columnar layout (Milky Way, black holes, planet candidates);
- **orbits**: two-body orbital elements that the page moves itself (asteroids).

```
data/processed/
  manifest.json      index of every chart: file, release, French title and text, count, source
  dr1/ … dr4/        one folder per Gaia catalogue: summary/, binned/, points/
                     (dr4/ also has companions/ and exoplanets/ for the planet candidates)
  external/          data from outside Gaia: nasa/, euclid/
data/cache/          downloads kept between runs (Euclid fields, DR4 pre-release)
```

`manifest.json` is the entry point: the site finds every chart through it, and a chart missing from it is not shown. Texts are written in French in the export code; English versions live in the site.

### What each release has

| Chart | DR4 | DR3 | DR2 | DR1 |
|---|---|---|---|---|
| Catalogue totals | ✓ | ✓ | ✓ | ✓ |
| HR diagram | ✓ | ✓ | ✓ | no colours |
| Milky Way sample | ✓ | ✓ | ✓ | TGAS stars only |
| Galaxies (funnel, distances) | ✓ | ✓ | | |
| Binary orbital periods | ✓ | ✓ | | |
| Black holes | ✓ | BH1 and BH2 | | |
| Planet candidates | ✓ | | | |
| Asteroid orbits | ✓ | ✓ | | |
| Asteroid types | ✓ | | | |

Empty cells are not missing exports: that release has no such data.

## 🔄 Regenerate the data

All exports go through one script; the code is in [`gaia_export/exports/`](gaia_export/exports/), one module per catalogue.

```bash
uv run scripts/export_data.py --release dr4 --fetch-gaia         # DR4 charts from the Gaia Archive
uv run scripts/export_data.py --release dr4 --fetch-companions   # DR4 planet candidates
uv run scripts/export_data.py --release dr3 --fetch-gaia         # same for DR3 (the default release)
uv run scripts/export_data.py --release dr2 --fetch-gaia
uv run scripts/export_data.py --release dr1 --fetch-gaia
uv run scripts/export_data.py --fetch-exoplanets                 # NASA giant planets
uv run scripts/export_data.py --fetch-euclid                     # Euclid × Gaia DR3
```

- **Without a `--fetch` option nothing is downloaded**: the manifest entries are rebuilt from the files on disk. Use this after changing a text or a label in the export code.
- **Each chart is a separate step.** It writes its file and its manifest entries, then the next one runs. A failed step is reported and the others still run, so a broken query does not lose the rest.
- **Releases are independent** and can be exported in any order.
- **Long exports resume.** The HR diagrams count stars in about twenty archive jobs and save progress in `*/binned/hr_diagram_bins.partial.json`; Euclid fields are cached in `data/cache/euclid/`.

### Files published on data.gouv.fr

[`scripts/export_datagouv.py`](scripts/export_datagouv.py) builds the CSV files of the dataset [Galaxies Gaia avec redshift et coordonnées 3D héliocentriques](https://www.data.gouv.fr/datasets/galaxies-gaia-avec-redshift-et-coordonnees-3d-heliocentriques): every galaxy candidate with a redshift, its Planck 2018 distances and its position around the Sun in Mpc. They are written to `data/datagouv/<release>/`, which git ignores; archive results are cached in `data/cache/galaxies_3d/`, so a failed run resumes.

```bash
uv run scripts/export_datagouv.py galaxies-3d --release dr3
uv run scripts/export_datagouv.py galaxies-3d --release dr4
```

## 📓 Notebooks

`notebooks/` holds exploration notebooks, not steps of the pipeline: nothing on the site depends on running them. `explore_gaia_archive.ipynb` is a sandbox for trying queries on the Gaia Archive; it is where the fallback DR3 counts in `gaia_export/constants.py` were checked. Open them in any editor with a Jupyter kernel (`ipykernel` comes with `uv sync`).

## 🧮 Choices made in the data

Some charts are not straight copies of a Gaia table. What to know before changing them:

- **Binary stars** count the stars whose orbital motion Gaia detected (`non_single_star` bits 0 to 2). DR4's new bit for pairs seen apart is left out, so DR3 and DR4 count the same thing.
- **Planet distances** come from Kepler's third law, with the host star's mass from `nss_masses` or, for transits, from FLAME. Transit radii come from the transit depth and the host radius.
- **Asteroid orbits.** Gaia gives each asteroid's position and speed at its own date. The export turns them into two-body orbits on one common date, in the plane of the ecliptic, and keeps one asteroid in ten at random; the page moves them with Kepler's equation.
- **Asteroid types.** DR4 sorts asteroids into 33 unnamed classes by the shape of their spectrum. We grouped them into four types (rocky S, carbon-rich C, in-between X, basaltic V from Vesta) from each class's median spectrum. This grouping is ours, not Gaia's; the reasoning is in [`gaia_export/asteroids.py`](gaia_export/asteroids.py).
- **Euclid** matches are "sure" when one Euclid object sits within 1″ of the Gaia source, the Euclid pipeline linked the two, and their brightnesses agree within one magnitude. The section stays hidden until `external/euclid/crossmatch.json` exists.
- **DR4 tables differ from DR3**: some columns moved (`non_single_star` is in `all_source_flags`, FLAME is in `ap_xp`) and source ids changed (match them with `gaiadr4.dr3_neighbourhood`). Each query is listed for a release in [`gaia_export/release.py`](gaia_export/release.py) only once its columns were checked.

## 🧪 Tests

```bash
uv run pytest
```

The tests cover the Python export only: that each query reads the right tables for its release and is refused on a release it was not checked for, the derived numbers (orbit propagation, planet distances, Euclid matches…), and that an offline rebuild gives back the published manifest. None of them calls the Gaia Archive, NASA or Euclid, so they run without an account or a network, in about a second. The site has no tests; Biome, svelte-check and the build check it.

## 🤝 Contributing

Before a commit, fix and check both languages; CI fails on anything left over.

```bash
uv run ruff check --fix . && uv run ruff format .   # Python: lint and format
uv run ty check                                    # Python: types
uv run pytest                                      # Python: tests
cd frontend && bun run format                      # site: lint and format (Biome)
bun run check                                      # site: types (svelte-check)
```

More conventions for contributors and agents are in [AGENTS.md](AGENTS.md).

## 📜 Licence and credits

Gaia data: [CC BY-NC 3.0 IGO](https://www.cosmos.esa.int/web/gaia-users/license), credit ESA, Gaia DPAC.
Euclid data: ESA Euclid/Euclid Consortium/NASA/DR1-2026, [doi:10.57780/esa-d079c51](https://doi.org/10.57780/esa-d079c51), CC BY-NC 3.0 IGO.
Exoplanets: NASA Exoplanet Archive.
