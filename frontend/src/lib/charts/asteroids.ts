import * as Plot from "@observablehq/plot"
import type { Locale } from "../i18n/locale.svelte"
import { t } from "../i18n/messages"
import { plotStyle, rampHex, theme } from "../theme"
import type { AsteroidPositions, AsteroidTypes } from "../types"

type Cell = { x: number; y: number; fill: string }

function centers(edges: number[]): number[] {
	return edges.slice(1).map((edge, index) => (edge + edges[index]) / 2)
}

function densityCells(
	counts: number[][],
	xs: number[],
	ys: number[],
	color: (count: number, row: number, col: number) => string | null,
): Cell[] {
	const cells: Cell[] = []
	counts.forEach((row, rowIndex) => {
		row.forEach((count, colIndex) => {
			if (count <= 0) return
			const fill = color(count, rowIndex, colIndex)
			if (fill) cells.push({ x: xs[colIndex], y: ys[rowIndex], fill })
		})
	})
	return cells
}

function logMax(counts: number[][]): number {
	const highest = Math.max(1, ...counts.flat())
	return Math.log(highest + 1)
}

function presence(count: number, max: number): number {
	return Math.log(count + 1) / max
}

const ORBITS = [
	{ id: "earth", au: 1.0 },
	{ id: "mars", au: 1.524 },
	{ id: "jupiter", au: 5.203 },
] as const

const PLANET_KEYS = {
	earth: "asteroidEarth",
	mars: "asteroidMars",
	jupiter: "asteroidJupiter",
} as const

function circle(radius: number): { x: number; y: number }[] {
	return Array.from({ length: 181 }, (_, index) => {
		const angle = (index / 180) * 2 * Math.PI
		return { x: radius * Math.cos(angle), y: radius * Math.sin(angle) }
	})
}

export type AsteroidMapInput = { bins: AsteroidPositions; locale: Locale }

export function asteroidMapPlot(
	input: AsteroidMapInput,
	width: number,
): HTMLElement {
	const { bins, locale } = input
	const xs = centers(bins.x.edges)
	const ys = centers(bins.y.edges)
	const max = logMax(bins.counts)
	const cells = densityCells(bins.counts, xs, ys, (count) =>
		rampHex(0.18 + 0.8 * presence(count, max) ** 1.4),
	)
	const extent = bins.x.edges[bins.x.edges.length - 1]
	const size = Math.round(Math.min(width, 680))
	const planets = Object.entries(bins.planets).map(([id, [x, y]]) => ({
		id,
		x,
		y,
		label: t(locale, PLANET_KEYS[id as keyof typeof PLANET_KEYS]),
	}))

	const svg = Plot.plot({
		width: size,
		height: size,
		margin: 12,
		style: plotStyle,
		x: { domain: [-extent, extent], axis: null },
		y: { domain: [-extent, extent], axis: null },
		marks: [
			Plot.frame({ stroke: theme.line }),
			Plot.raster(cells, {
				x: "x",
				y: "y",
				fill: "fill",
				width: bins.counts[0].length,
				height: bins.counts.length,
				x1: -extent,
				x2: extent,
				y1: -extent,
				y2: extent,
				imageRendering: "pixelated",
			}),
			...ORBITS.map((orbit) =>
				Plot.line(circle(orbit.au), {
					x: "x",
					y: "y",
					stroke: theme.paper,
					strokeOpacity: 0.35,
					strokeDasharray: "2 4",
				}),
			),
			Plot.dot([{ x: 0, y: 0 }], {
				x: "x",
				y: "y",
				r: 5,
				fill: theme.paper,
			}),
			Plot.dot(planets, {
				x: "x",
				y: "y",
				r: 3.5,
				fill: theme.bg,
				stroke: theme.paper,
				strokeWidth: 1.5,
			}),
			Plot.text(planets, {
				x: "x",
				y: "y",
				text: "label",
				dy: -11,
				fill: theme.paper,
				fontSize: 11,
			}),
			Plot.text([{ x: 0, y: 0, label: t(locale, "asteroidSun") }], {
				x: "x",
				y: "y",
				text: "label",
				dy: 14,
				fill: theme.paper,
				fontSize: 11,
			}),
		],
	}) as SVGSVGElement

	const figure = document.createElement("figure")
	figure.className = "asteroid-figure"
	figure.append(svg)
	return figure
}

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
