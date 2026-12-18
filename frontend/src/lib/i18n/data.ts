import type { Binned2d, CountRow, DatasetMeta } from "../types"
import type { Locale } from "./locale.svelte"

const datasetEn: Record<
	string,
	{ label: string; helpText: string; sourceNote?: string }
> = {
	catalog_totals: {
		label: "Mostly stars",
		helpText:
			"Almost everything Gaia has listed is a star. Everything else is only a tiny fraction of the catalogue.",
	},
	galaxy_distances: {
		label: "How far away are they?",
		helpText:
			"For the 1,367,120 galaxies whose distance is estimated. The farther right a bar sits, the more its light has been stretched toward red by its long journey to us.",
		sourceNote: "redshift_ugc, light-travel distance (Planck 2018)",
	},
	galaxy_funnel: {
		label: "What does Gaia know about these millions of galaxies?",
		helpText:
			"For some of the nearly 5 million likely galaxies Gaia has catalogued, Gaia can estimate how far away they are. For some of those, it can also measure their shape.",
	},
	"galaxy_distances@dr4": {
		label: "How far away are they?",
		helpText:
			"For the 6,388,012 galaxies whose distance is estimated. The farther right a bar sits, the more its light has been stretched toward red by its long journey to us.",
		sourceNote: "redshift_ugc, light-travel distance (Planck 2018)",
	},
	"galaxy_funnel@dr4": {
		label: "What does Gaia know about these millions of galaxies?",
		helpText:
			"For some of the more than 8 million likely galaxies Gaia has catalogued, Gaia can estimate how far away they are. For some of those, it can also measure their shape.",
	},
	"binary_periods@dr4": {
		label: "How does Gaia see them orbit?",
		helpText:
			"A binary star is two stars bound by gravity, orbiting each other. Gaia sees them orbit in three ways, depending on how long one orbit takes: short orbits when one star passes in front of the other and the light dips; middle ones when the star moves toward and then away from us; long ones when it shifts sideways across the sky.\n\nOf the 9,036,564 likely binary stars it spotted, Gaia could measure 5,102,871 orbits: those are the ones in the chart. It has not yet watched the others long enough to see a full orbit.",
		sourceNote: "gaiadr4.nss_two_body_orbit, orbital period",
	},
	"black_holes@dr3": {
		label: "Black holes",
		helpText:
			"When a very massive star dies, it can collapse into a black hole: a body so dense that not even light escapes. On its own, it is invisible. But if it has a companion star, Gaia sees that star orbit around… nothing.\n\nGaia DR3 published no black hole catalogue. But 2 of them, Gaia BH1 and BH2, were found in its data later on. They are placed here with the mass and distance published at their discovery, in 2023.",
		sourceNote: "Gaia BH1 and BH2, El-Badry et al. 2023 (MNRAS)",
	},
	black_holes: {
		label: "Black holes",
		helpText:
			"When a very massive star dies, it can collapse into a black hole: a body so dense that not even light escapes. On its own, it is invisible. But if it has a companion star, Gaia sees that star orbit around… nothing.\n\nWith DR4, Gaia’s family now counts 26 confirmed black holes, plus 29 candidates, 15 of which have an estimated mass and appear on the chart.",
		sourceNote: "gaiadr4.bh_two_body_orbit, dark companion mass and parallax",
	},
	asteroid_orbits: {
		label: "Where are they?",
		helpText:
			"When it scans the sky, Gaia does not only see distant stars: it also crosses hundreds of thousands of small bodies orbiting the Sun, as we do. Since they move from one observation to the next, Gaia can follow their path and work out their orbit.\n\nHere, seen from above and in motion, is one asteroid in ten, picked at random among the 276,714 whose position and speed Gaia DR4 gives. Most orbit in a wide belt between Mars and Jupiter, the faster the closer they are to the Sun. But some travel in groups: the Trojans go along with Jupiter, in two swarms, one ahead of it, the other behind, never catching up.",
		sourceNote:
			"gaiadr4 h_state_vector, two-body orbits computed on one date, ecliptic plane",
	},
	"asteroid_orbits@dr3": {
		label: "Where are they?",
		helpText:
			"When it scans the sky, Gaia does not only see distant stars: it also crosses hundreds of thousands of small bodies orbiting the Sun, as we do. Since they move from one observation to the next, Gaia can follow their path and work out their orbit.\n\nHere, seen from above and in motion, is one asteroid in ten, picked at random among the 154,659 whose position and speed Gaia DR3 gives. Most orbit in a wide belt between Mars and Jupiter, the faster the closer they are to the Sun. But some travel in groups: the Trojans go along with Jupiter, in two swarms, one ahead of it, the other behind, never catching up.",
		sourceNote:
			"gaiadr3 h_state_vector, two-body orbits computed on one date, ecliptic plane",
	},
	asteroid_types: {
		label: "Rock, carbon and basalt",
		helpText:
			"Here are the 96,425 asteroids whose light Gaia analysed, by their distance from the Sun.\n\nSome distances, marked with dotted lines, are almost empty. An asteroid orbiting there would go round in step with Jupiter, for example three times while Jupiter goes round once (the chart’s “3:1”). It would always meet Jupiter at the same spot, and the planet, pulling it the same way each time, would end up driving it away. Some bumps, on the other hand, are families: the pieces of one shattered asteroid, still travelling together.\n\nTheir colour changes with distance: light-coloured rock close to the Sun, dark, carbon-rich bodies further out, left almost untouched since the birth of the Solar System. On the Sun’s side, before the first dip, there are also chips of basalt torn from Vesta, one of the largest asteroids, by a giant impact.",
		sourceNote:
			"gaiadr4 taxonomic_class and h_state_vector, osculating semi-major axis; 33 Gaia classes grouped by us into S, C, X and V types from their median reflectance spectrum",
	},
	giant_orbits: {
		label: "Already confirmed by other telescopes (NASA)",
		helpText:
			"Giant planets already confirmed, from NASA’s catalogue. They appear in grey behind Gaia’s candidates.",
		sourceNote: "NASA Exoplanet Archive, confirmed planets (pscomppars)",
	},
	planet_distances: {
		label: "How far from their star?",
		helpText:
			"Gaia DR4 publishes about 9,600 candidates, which other telescopes still have to confirm. The chart shows 1,604 planets: those that pass in front of their star, and those whose mass Gaia measures at under 13 times Jupiter's. With 66 months of observations, Gaia DR4 at last sees distant planets go once around their star. Gaia mostly spots planets that orbit far from their star, where the star moves the most across the sky, or on the contrary very close, when the planet passes in front of its star.",
		sourceNote:
			"nss_two_body_orbit, rvs_two_body_orbit, vari_planetary_transit; distance from Kepler’s third law",
	},
	planet_periods: {
		label: "How long does one orbit take?",
		helpText:
			"For these same 1,604 candidates, how long one orbit takes says how Gaia spotted the planet. Short orbits, a few days long, show up when the planet passes in front of its star and the light dips; long ones, a few years long, when the star shifts sideways across the sky.",
	},
	transit_sizes: {
		label: "How big are they?",
		helpText:
			"When a planet passes in front of its star, the light dips: the deeper the dip, the bigger the planet. Gaia can only size this way the planets that pass in front of their star as seen from Earth: it estimated the size of 1,007 of them.",
	},
	binary_periods: {
		label: "How does Gaia see them orbit?",
		helpText:
			"A binary star is two stars bound by gravity, orbiting each other. Gaia sees them orbit in three ways, depending on how long one orbit takes: short orbits when one star passes in front of the other and the light dips; middle ones when the star moves toward and then away from us; long ones when it shifts sideways across the sky.\n\nOf the 813,687 likely binary stars it spotted, Gaia could measure 436,326 orbits: those are the ones in the chart. It has not yet watched the others long enough to see a full orbit.",
		sourceNote: "gaiadr3.nss_two_body_orbit, orbital period",
	},
	euclid_overlap: {
		label: "Who sees what, where both telescopes looked?",
		helpText:
			"The Euclid telescope, launched in 2023, published its first data in November 2026. So far it covers only about 5% of the sky, but there it sees objects far fainter than Gaia does. So the two catalogues are compared only where both looked, on fields drawn all over Euclid’s survey.\n\nFor each object, we look for its counterpart in the other catalogue, at the same position. We call it “sure” when a single Euclid object sits there, the Euclid team itself linked it to Gaia, and both telescopes see it as bright. Otherwise a doubt remains.",
		sourceNote: "Euclid DR1 MER + PHZ, Gaia DR3, IRSA",
	},
	euclid_recovery: {
		label: "Does Euclid find Gaia’s objects?",
		helpText:
			"The same fields, seen from Gaia: for each object Gaia listed, does Euclid find it? Here, objects are sorted by the type Gaia gives them.",
		sourceNote: "Euclid DR1 MER + PHZ, Gaia DR3, IRSA",
	},
	hr_diagram_bins: {
		label: "Three star families",
		helpText:
			"When you observe this many stars, do families show up?\n\nYes! Most of the objects Gaia flags are stars. For each one, when it can, it measures a brightness and a color. Plot them on a diagram and three clear groups appear: three broad families, each tied to a stage in a star’s life.",
		sourceNote: "Absolute G magnitude for sources with a reliable parallax",
	},
	galaxy_space3d: {
		label: "Where are they around us?",
		helpText:
			"100,000 galaxies drawn at random from the 1,367,120 whose distance Gaia estimates, placed in 3D around us. From blue to red, their light is shifted further and further toward red: the more it is, the farther the galaxy.\n\nWhat shows most is what Gaia can see: galaxies thin out with distance, and a wide gap cuts through the sphere where the disk of the Milky Way hides the rest of the Universe. Distances are only known to within several hundred million light-years, so clusters and filaments of galaxies blur, stretched toward Earth. Nearby galaxies, such as Andromeda, are not in it.",
		sourceNote: "redshift_ugc, comoving distance (Planck 2018), random sample",
	},
	"galaxy_space3d@dr4": {
		label: "Where are they around us?",
		helpText:
			"100,000 galaxies drawn at random from the 6,342,198 whose distance Gaia estimates, placed in 3D around us. From blue to red, their light is shifted further and further toward red: the more it is, the farther the galaxy.\n\nWhat shows most is what Gaia can see: galaxies thin out with distance, and a wide gap cuts through the sphere where the disk of the Milky Way hides the rest of the Universe. Distances are only known to within several hundred million light-years, so clusters and filaments of galaxies blur, stretched toward Earth. Nearby galaxies, such as Andromeda, are not in it.",
		sourceNote: "redshift_ugc, comoving distance (Planck 2018), random sample",
	},
	milky_way_space3d: {
		label: "Our Galaxy",
		helpText:
			"When you observe this many celestial bodies, does a shape emerge?\n\nIf we keep only the objects whose distance Gaia measures well, almost all within 12,000 light-years, the shape of the Milky Way, our galaxy, emerges.",
	},
}

const rowEn: Record<string, string> = {
	objects_total: "Objects listed by Gaia, including…",
	galaxy_candidates: "likely galaxies",
	qso_reference:
		"reference quasars\n(very distant quasars whose positions Gaia measures to set a fixed frame on the sky)",
	qso_candidates:
		"likely quasars\n(quasars are ultra-bright galactic cores powered by a supermassive black hole)",
	binary_stars:
		"likely binary stars\n(two stars bound by gravity, orbiting each other)",
	other_sources: "likely single stars and other objects",
	other_sources_all: "stars and other objects",
	black_holes:
		"black holes\n(dead stars so dense that not even light escapes, spotted through the star orbiting them)",
	exoplanet_candidates:
		"exoplanet candidates\n(planets orbiting other stars, spotted through their effect on their star)",
	asteroids:
		"asteroids\n(small rocky bodies orbiting the Sun, whose paths Gaia measured)",
	comets:
		"comets\n(bodies of ice and dust from the far reaches of the Solar System)",
	galaxy_candidates_total:
		"Likely galaxies\nThe ones Gaia tells apart from stars.",
	galaxy_candidates_with_redshift:
		"With an estimated distance\nGaia can only estimate the distance of galaxies bright enough for their light to be analysed well.\nThe more their light is stretched toward red, the farther they are.",
	galaxy_candidates_with_shape:
		"With a measured shape\nGaia scans each galaxy on every pass, from a different angle each time, and works out its shape.\nIt only manages this for those it has seen often and clearly enough.",
	galaxy_candidates_without_redshift: "No known far distance",
	object_type: "Object type",
}

const axisEn: Record<string, string> = {
	bp_rp: "Surface temperature (estimated from the blue–red color)",
	mg: "Luminosity (times the Sun)",
}

const fieldEn: Record<string, string> = {
	source_id: "identifier",
	ra: "right ascension",
	dec: "declination",
	phot_g_mean_mag: "brightness",
	parallax: "parallax",
	bp_rp: "color",
	x_gc: "x",
	y_gc: "y",
	z_gc: "z",
	distance_pc: "distance",
	redshift: "redshift",
	light_travel_distance_gly: "distance",
}

export function localizedDataset(
	loc: Locale,
	meta: DatasetMeta,
): Pick<DatasetMeta, "label" | "helpText" | "sourceNote"> {
	if (loc === "fr") {
		return {
			label: meta.label,
			helpText: meta.helpText,
			sourceNote: meta.sourceNote,
		}
	}
	// A release can override a text that quotes its own numbers: "id@dr4".
	const en =
		(meta.release && datasetEn[`${meta.id}@${meta.release}`]) ||
		datasetEn[meta.id]
	if (!en) {
		return {
			label: meta.label,
			helpText: meta.helpText,
			sourceNote: meta.sourceNote,
		}
	}
	return {
		label: en.label,
		helpText: en.helpText,
		sourceNote: en.sourceNote ?? meta.sourceNote,
	}
}

export function localizedRowLabel(loc: Locale, row: CountRow): string {
	if (loc === "fr") return row.label
	const key = row.id ?? row.object_type
	if (key && rowEn[key]) return rowEn[key]
	return row.label
}

export function localizedRows(loc: Locale, rows: CountRow[]): CountRow[] {
	if (loc === "fr") return rows
	return rows.map((row) => ({ ...row, label: localizedRowLabel(loc, row) }))
}

export function localizedBins(loc: Locale, bins: Binned2d): Binned2d {
	if (loc === "fr") return bins
	return {
		...bins,
		x: { ...bins.x, label: axisEn[bins.x.id] ?? bins.x.label },
		y: { ...bins.y, label: axisEn[bins.y.id] ?? bins.y.label },
	}
}

export function localizedFieldLabel(loc: Locale, name: string): string {
	if (loc === "fr") return fieldFr[name] ?? name
	return fieldEn[name] ?? name
}

const fieldFr: Record<string, string> = {
	source_id: "identifiant",
	ra: "ascension droite",
	dec: "déclinaison",
	phot_g_mean_mag: "brillance",
	parallax: "parallaxe",
	bp_rp: "couleur",
	x_gc: "x",
	y_gc: "y",
	z_gc: "z",
	distance_pc: "distance",
	redshift: "redshift",
	light_travel_distance_gly: "distance",
}
