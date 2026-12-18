import type { IconKind } from "./components/ObjectIcon.svelte"
import type { MessageKey } from "./i18n/messages"
import type { SectionKind } from "./types"

export type StoryPanel = {
	type: "panel"
	id: string
	kind: SectionKind
	caption?: string
	icon?: IconKind
	titleKey?: MessageKey
}

/** Charts under one title and one release switch for the whole section. */
export type StoryGroup = {
	type: "group"
	id: string
	titleKey:
		| "sectionGalaxies"
		| "sectionBinaries"
		| "sectionEuclid"
		| "sectionAsteroids"
		| "sectionExoplanets"
	icon?: IconKind
	helpKey?: MessageKey
	children: Omit<StoryPanel, "type">[]
}

export type StoryItem = StoryPanel | StoryGroup

export const storyItems: StoryItem[] = [
	{ type: "panel", id: "catalog_totals", kind: "kpi" },
	{
		type: "group",
		id: "galaxies",
		titleKey: "sectionGalaxies",
		icon: "galaxy",
		children: [
			{ id: "galaxy_funnel", kind: "funnel" },
			{ id: "galaxy_distances", kind: "galaxy-distances" },
			{ id: "galaxy_space3d", kind: "galaxy-map" },
		],
	},
	{
		type: "panel",
		id: "binary_periods",
		kind: "binary-periods",
		icon: "binary",
		titleKey: "sectionBinaries",
	},
	{ type: "panel", id: "hr_diagram_bins", kind: "hr", icon: "star" },
	{
		type: "group",
		id: "exoplanets",
		titleKey: "sectionExoplanets",
		icon: "exoplanet",
		helpKey: "exoplanetsHelp",
		children: [
			{ id: "planet_distances", kind: "planet-distances" },
			{ id: "planet_periods", kind: "planet-periods" },
			{ id: "transit_sizes", kind: "transit-sizes" },
		],
	},
	{ type: "panel", id: "black_holes", kind: "black-holes", icon: "blackhole" },
	{
		type: "group",
		id: "asteroids",
		titleKey: "sectionAsteroids",
		icon: "asteroid",
		children: [
			{ id: "asteroid_orbits", kind: "asteroid-orbits" },
			{ id: "asteroid_types", kind: "asteroid-types" },
		],
	},
	{
		type: "group",
		id: "euclid",
		titleKey: "sectionEuclid",
		children: [
			{ id: "euclid_overlap", kind: "euclid-overlap" },
			{ id: "euclid_recovery", kind: "euclid-recovery" },
		],
	},
	{
		type: "panel",
		id: "milky_way_space3d",
		kind: "galaxy-3d",
		icon: "milkyway",
	},
]

/**
 * Why a chart has no data in a release, shown on its greyed-out button or in
 * its place. A release left out keeps the generic "no data" text.
 */
export const MISSING_HINTS: Record<
	string,
	Partial<Record<string, MessageKey>>
> = {
	hr_diagram_bins: { dr1: "missingHrDr1" },
	galaxy_funnel: { dr1: "missingGalaxies", dr2: "missingGalaxies" },
	galaxy_distances: { dr1: "missingGalaxies", dr2: "missingGalaxies" },
	galaxy_space3d: { dr1: "missingGalaxies", dr2: "missingGalaxies" },
	binary_periods: { dr1: "missingOrbits", dr2: "missingOrbits" },
	black_holes: { dr1: "missingBlackHoles", dr2: "missingBlackHoles" },
	exoplanets: {
		dr1: "missingPlanets",
		dr2: "missingPlanets",
		dr3: "exoplanetsDr3Hint",
	},
	asteroid_orbits: { dr1: "missingSolarSystem", dr2: "missingAsteroidsDr2" },
	asteroid_types: {
		dr1: "missingSolarSystem",
		dr2: "missingAsteroidsDr2",
		dr3: "missingAsteroidTypes",
	},
}
