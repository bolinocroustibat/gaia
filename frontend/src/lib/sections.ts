import type { IconKind } from "./components/ObjectIcon.svelte"
import type { MessageKey } from "./i18n/messages"
import type { SectionKind } from "./types"

export type StoryPanel = {
	type: "panel"
	id: string
	kind: SectionKind
	caption?: string
	icon?: IconKind
}

export type StoryGroup = {
	type: "group"
	id: string
	titleKey: "sectionGalaxies" | "sectionBinaries" | "sectionEuclid"
	icon?: IconKind
	children: Omit<StoryPanel, "type">[]
}

/** One switch for a whole section: each position shows its own charts. */
export type StoryViews = {
	type: "views"
	id: string
	titleKey: "sectionExoplanets"
	icon?: IconKind
	/** Shared by every position, above the switch. */
	helpKey: MessageKey
	options: { id: string; labelKey: MessageKey; hintKey?: MessageKey }[]
	views: Record<string, Omit<StoryPanel, "type">[]>
}

export type StoryItem = StoryPanel | StoryGroup | StoryViews

export const storyItems: StoryItem[] = [
	{ type: "panel", id: "catalog_totals", kind: "kpi" },
	{ type: "panel", id: "hr_diagram_bins", kind: "hr", icon: "star" },
	{
		type: "group",
		id: "binaries",
		titleKey: "sectionBinaries",
		icon: "binary",
		children: [{ id: "binary_periods", kind: "binary-periods" }],
	},
	{ type: "panel", id: "black_holes", kind: "black-holes", icon: "blackhole" },
	{
		type: "views",
		id: "exoplanets",
		titleKey: "sectionExoplanets",
		icon: "exoplanet",
		helpKey: "exoplanetsHelp",
		options: [
			{ id: "dr4", labelKey: "viewDr4" },
			{ id: "nasa", labelKey: "viewNasa", hintKey: "viewNasaHint" },
		],
		views: {
			nasa: [{ id: "giant_orbits", kind: "orbits" }],
			dr4: [
				{ id: "planet_distances", kind: "planet-distances" },
				{ id: "planet_periods", kind: "planet-periods" },
				{ id: "transit_sizes", kind: "transit-sizes" },
			],
		},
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
