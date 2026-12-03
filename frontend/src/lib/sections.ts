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

export type StoryGroup = {
	type: "group"
	id: string
	titleKey:
		| "sectionGalaxies"
		| "sectionBinaries"
		| "sectionEuclid"
		| "sectionAsteroids"
	icon?: IconKind
	children: Omit<StoryPanel, "type">[]
}

/** Gaia charts that follow one release switch for the whole section. */
export type StoryCompare = {
	type: "compare"
	id: string
	titleKey: "sectionExoplanets"
	icon?: IconKind
	helpKey: MessageKey
	children: Omit<StoryPanel, "type">[]
	/** Shown on a release the section has no data for. */
	missingHints?: Record<string, MessageKey>
}

export type StoryItem = StoryPanel | StoryGroup | StoryCompare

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
		type: "compare",
		id: "exoplanets",
		titleKey: "sectionExoplanets",
		icon: "exoplanet",
		helpKey: "exoplanetsHelp",
		children: [
			{ id: "planet_distances", kind: "planet-distances" },
			{ id: "planet_periods", kind: "planet-periods" },
			{ id: "transit_sizes", kind: "transit-sizes" },
		],
		missingHints: { dr3: "exoplanetsDr3Hint" },
	},
	{ type: "panel", id: "black_holes", kind: "black-holes", icon: "blackhole" },
	{
		type: "group",
		id: "asteroids",
		titleKey: "sectionAsteroids",
		icon: "asteroid",
		children: [
			{ id: "asteroid_positions", kind: "asteroid-orbits" },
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
