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
	titleKey: "sectionGalaxies" | "sectionBinaries" | "sectionEuclid"
	icon?: IconKind
	children: Omit<StoryPanel, "type">[]
}

/** A fixed reference chart above Gaia charts that follow one release switch. */
export type StoryCompare = {
	type: "compare"
	id: string
	titleKey: "sectionExoplanets"
	icon?: IconKind
	helpKey: MessageKey
	reference: Omit<StoryPanel, "type">
	children: Omit<StoryPanel, "type">[]
	/** Shown on a release the section has no data for. */
	missingHints?: Record<string, MessageKey>
}

export type StoryItem = StoryPanel | StoryGroup | StoryCompare

export const storyItems: StoryItem[] = [
	{ type: "panel", id: "catalog_totals", kind: "kpi" },
	{ type: "panel", id: "hr_diagram_bins", kind: "hr", icon: "star" },
	{
		type: "panel",
		id: "binary_periods",
		kind: "binary-periods",
		icon: "binary",
		titleKey: "sectionBinaries",
	},
	{ type: "panel", id: "black_holes", kind: "black-holes", icon: "blackhole" },
	{
		type: "compare",
		id: "exoplanets",
		titleKey: "sectionExoplanets",
		icon: "exoplanet",
		helpKey: "exoplanetsHelp",
		reference: { id: "giant_orbits", kind: "orbits" },
		children: [
			{ id: "planet_distances", kind: "planet-distances" },
			{ id: "planet_periods", kind: "planet-periods" },
			{ id: "transit_sizes", kind: "transit-sizes" },
		],
		missingHints: { dr3: "exoplanetsDr3Hint" },
	},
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
		id: "milky_way_space3d",
		kind: "galaxy-3d",
		icon: "milkyway",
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
]
