import * as Plot from "@observablehq/plot"
import type { Locale } from "../i18n/locale.svelte"
import { t } from "../i18n/messages"
import { plotStyle, theme } from "../theme"
import type { AsteroidTypes } from "../types"

const TYPE_COLORS: Record<string, string> = {
	s: theme.pink,
	c: theme.violet,
	x: theme.cyan,
	v: theme.accent,
}

const TYPE_KEYS = {
	s: "asteroidTypeS",
	c: "asteroidTypeC",
	x: "asteroidTypeX",
	v: "asteroidTypeV",
} as const

/** Kirkwood gaps: where an asteroid would go round n times for m of Jupiter's. */
const RESONANCES = [
	{ au: 2.502, label: "3:1" },
	{ au: 2.825, label: "5:2" },
	{ au: 2.958, label: "7:3" },
	{ au: 3.279, label: "2:1" },
]

export type AsteroidTypesInput = { bins: AsteroidTypes; locale: Locale }

export function asteroidTypesPlot(
	input: AsteroidTypesInput,
	width: number,
): HTMLElement {
	const { bins, locale } = input
	const edges = bins.x.edges
	const bars = bins.series.flatMap((series) =>
		series.counts.map((count, index) => ({
			id: series.id,
			x1: edges[index],
			x2: edges[index + 1],
			count,
		})),
	)
	const order = bins.series.map((series) => series.id)
	const totals = edges
		.slice(1)
		.map((_, index) =>
			bins.series.reduce((sum, series) => sum + series.counts[index], 0),
		)
	const peak = Math.max(...totals)
	const families = (bins.families ?? []).map((family) => ({
		...family,
		y: peak * 1.08,
		mid: (family.from_au + family.to_au) / 2,
		label: t(locale, "asteroidFamily")
			.replace("{name}", family.name)
			.replace(
				"{count}",
				family.members.toLocaleString(locale).replace(/\s/g, "\u202f"),
			),
	}))
	const height = Math.round(Math.min(440, Math.max(300, width * 0.5)))

	const svg = Plot.plot({
		width,
		height,
		marginTop: 24,
		marginRight: 16,
		marginBottom: 48,
		marginLeft: 52,
		style: plotStyle,
		x: {
			domain: [edges[0], edges[edges.length - 1]],
			label: t(locale, "asteroidDistanceAxis"),
			labelAnchor: "center",
			labelArrow: false,
		},
		y: {
			domain: [0, peak * (families.length ? 1.22 : 1.05)],
			label: t(locale, "asteroidCountAxis"),
			labelArrow: false,
			grid: true,
		},
		color: { domain: order, range: order.map((id) => TYPE_COLORS[id]) },
		marks: [
			Plot.rectY(
				bars,
				Plot.stackY({
					x1: "x1",
					x2: "x2",
					y: "count",
					fill: "id",
					order,
					inset: 0,
				}),
			),
			Plot.ruleX(RESONANCES, {
				x: "au",
				stroke: theme.paper,
				strokeOpacity: 0.45,
				strokeDasharray: "2 4",
			}),
			Plot.text(RESONANCES, {
				x: "au",
				text: "label",
				frameAnchor: "top",
				dy: -12,
				fill: theme.paper,
				fontSize: 11,
			}),
			Plot.link(families, {
				x1: "from_au",
				x2: "to_au",
				y1: "y",
				y2: "y",
				stroke: theme.paper,
				strokeWidth: 1.5,
			}),
			Plot.text(families, {
				x: "mid",
				y: "y",
				text: "label",
				dy: -10,
				fill: theme.paper,
				fontSize: 11,
			}),
			Plot.ruleY([0], { stroke: theme.line }),
		],
	}) as SVGSVGElement

	const figure = document.createElement("figure")
	figure.className = "asteroid-figure"
	const legend = document.createElement("ul")
	legend.className = "binary-legend"
	for (const id of order) {
		const item = document.createElement("li")
		const swatch = document.createElement("span")
		swatch.className = "binary-swatch"
		swatch.style.background = TYPE_COLORS[id]
		item.append(
			swatch,
			document.createTextNode(
				t(locale, TYPE_KEYS[id as keyof typeof TYPE_KEYS]),
			),
		)
		legend.append(item)
	}
	figure.append(svg, legend)
	return figure
}
