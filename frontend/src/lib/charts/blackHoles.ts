import * as Plot from "@observablehq/plot"
import { formatCount } from "../format"
import type { Locale } from "../i18n/locale.svelte"
import { t } from "../i18n/messages"
import { plotStyle, theme } from "../theme"
import type { BlackHole, BlackHoleChart } from "../types"

const marginTop = 24
const marginRight = 24
const marginBottom = 48
const marginLeft = 52

export type BlackHolePlotInput = BlackHoleChart & { locale: Locale }

function localeTag(locale: Locale): string {
	return locale === "fr" ? "fr-FR" : "en-US"
}

function formatNumber(value: number, locale: Locale, digits = 3): string {
	return new Intl.NumberFormat(localeTag(locale), {
		maximumSignificantDigits: digits,
	}).format(value)
}

function tip(hole: BlackHole & { mass: number }, locale: Locale): string {
	const parts = [
		hole.name || t(locale, "bhCandidate"),
		t(locale, "bhMassValue").replace("{mass}", formatNumber(hole.mass, locale)),
		t(locale, "bhDistanceValue").replace(
			"{distance}",
			formatCount(Math.round(hole.distance), locale),
		),
	]
	if (hole.period != null) {
		parts.push(
			t(locale, "bhPeriodValue").replace(
				"{days}",
				formatNumber(hole.period, locale),
			),
		)
	}
	return parts.join(" · ")
}

function logTicks([low, high]: [number, number]): number[] {
	const ticks: number[] = []
	for (
		let power = Math.floor(Math.log10(low));
		power <= Math.ceil(Math.log10(high));
		power += 1
	) {
		for (const step of [1, 2, 5]) {
			const value = step * 10 ** power
			if (value >= low && value <= high) ticks.push(value)
		}
	}
	return ticks
}

function wrap(text: string, max: number): string {
	const lines: string[] = []
	for (const word of text.split(" ")) {
		const last = lines.at(-1)
		if (last !== undefined && last.length + word.length + 1 <= max) {
			lines[lines.length - 1] = `${last} ${word}`
		} else {
			lines.push(word)
		}
	}
	return lines.join("\n")
}

function logDomain(values: number[], pad: number): [number, number] {
	return [Math.min(...values) / pad, Math.max(...values) * pad]
}

type Placed = BlackHole & { mass: number }

function pickBy(
	holes: Placed[],
	score: (hole: Placed) => number,
): Placed | undefined {
	return holes.reduce<Placed | undefined>(
		(best, hole) => (best && score(best) >= score(hole) ? best : hole),
		undefined,
	)
}

export function blackHolePlot(
	input: BlackHolePlotInput,
	width: number,
): HTMLElement {
	const { locale } = input
	const shown = input.blackHoles.filter(
		(hole): hole is BlackHole & { mass: number } =>
			hole.mass != null && hole.distance > 0,
	)
	const confirmed = shown.filter((hole) => hole.status === "confirmed")
	const candidates = shown.filter((hole) => hole.status === "candidate")
	const height = Math.round(Math.min(440, Math.max(320, width * 0.5)))
	const xDomain = logDomain(
		input.axis?.distance ?? shown.map((hole) => hole.distance),
		1.35,
	)
	const yDomain = logDomain(
		input.axis?.mass ?? shown.map((hole) => hole.mass),
		1.3,
	)

	const closest = pickBy(confirmed, (hole) => -hole.distance)
	const heaviest = pickBy(confirmed, (hole) => hole.mass)
	const fastest = pickBy(confirmed, (hole) => -(hole.period ?? Infinity))
	const narrow = width < 560
	const highlights = [
		closest && { hole: closest, text: t(locale, "bhClosest"), below: false },
		heaviest && { hole: heaviest, text: t(locale, "bhHeaviest"), below: false },
		fastest?.period != null && {
			hole: fastest,
			text: t(locale, "bhFastest").replace(
				"{hours}",
				formatCount(Math.round(fastest.period * 24), locale),
			),
			below: true,
		},
	].filter((note): note is { hole: Placed; text: string; below: boolean } =>
		Boolean(note),
	)
	const named = input.labelAll
		? confirmed.map((hole) => ({ hole, text: "", below: false }))
		: highlights
	const notes = named.map((note) => ({
		distance: note.hole.distance,
		mass: note.hole.mass,
		label: note.text
			? `${note.hole.name}\n${narrow ? wrap(note.text, 14) : note.text}`
			: note.hole.name,
		below: note.below,
	}))
	const beside = notes.filter((note) => !note.below)
	const under = narrow ? [] : notes.filter((note) => note.below)

	const svg = Plot.plot({
		width,
		height,
		marginTop,
		marginRight,
		marginBottom,
		marginLeft,
		style: plotStyle,
		x: {
			type: "log",
			domain: xDomain,
			label: t(locale, "bhDistanceAxis"),
			labelAnchor: "center",
			labelArrow: false,
			ticks: narrow
				? [1000, 10000].filter((v) => v > xDomain[0] && v < xDomain[1])
				: logTicks(xDomain),
			tickFormat: (value: number) => formatCount(value, locale),
			nice: false,
		},
		y: {
			type: "log",
			domain: yDomain,
			label: t(locale, "bhMassAxis"),
			labelArrow: false,
			ticks: logTicks(yDomain),
			tickFormat: (value: number) => formatNumber(value, locale, 2),
			nice: false,
		},
		marks: [
			Plot.frame({ stroke: theme.line }),
			Plot.dot(candidates, {
				x: "distance",
				y: "mass",
				r: width < 560 ? 3 : 3.6,
				fill: theme.muted,
				fillOpacity: 0.7,
				title: (hole: Placed) => tip(hole, locale),
			}),
			Plot.dot(confirmed, {
				x: "distance",
				y: "mass",
				r: width < 560 ? 4 : 5,
				fill: theme.accent,
				fillOpacity: 0.9,
				title: (hole: Placed) => tip(hole, locale),
			}),
			Plot.text(beside, {
				x: "distance",
				y: "mass",
				text: "label",
				textAnchor: "start",
				lineAnchor: narrow ? "bottom" : "middle",
				dx: narrow ? -4 : 10,
				dy: narrow ? -10 : 0,
				fill: theme.paper,
				fontSize: 11,
				lineHeight: 1.25,
			}),
			Plot.text(under, {
				x: "distance",
				y: "mass",
				text: "label",
				textAnchor: "end",
				lineAnchor: "top",
				dx: -8,
				dy: 10,
				fill: theme.paper,
				fontSize: 11,
				lineHeight: 1.25,
			}),
		],
	}) as SVGSVGElement

	const figure = document.createElement("figure")
	figure.className = "transit-figure"
	const legend = document.createElement("ul")
	legend.className = "binary-legend"
	for (const [fill, key, count] of [
		[theme.accent, "bhConfirmed", confirmed.length],
		[theme.muted, "bhCandidates", candidates.length],
	] as const) {
		if (count === 0) continue
		const item = document.createElement("li")
		const swatch = document.createElement("span")
		swatch.className = "binary-swatch"
		swatch.style.background = fill
		item.append(swatch, document.createTextNode(t(locale, key)))
		legend.append(item)
	}
	figure.append(svg, legend)
	return figure
}
