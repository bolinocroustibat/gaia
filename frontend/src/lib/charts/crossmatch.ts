import * as Plot from "@observablehq/plot"
import { formatCompact, formatCount, setHighlightedText } from "../format"
import type { Locale } from "../i18n/locale.svelte"
import { type MessageKey, t } from "../i18n/messages"
import { plotStyle, theme } from "../theme"
import type {
	CrossmatchCategory,
	CrossmatchObjectType,
	CrossmatchRow,
	CrossmatchSummary,
} from "../types"

type Segment = {
	id: CrossmatchCategory
	fill: string
	labelKey: MessageKey
	nameKey: MessageKey
}

// Left to right like a Venn diagram: Gaia alone, both, Euclid alone. Violet
// and cyan are close for deuteranopes, so they never touch.
const segments: Record<CrossmatchCategory, Segment> = {
	gaia_only: {
		id: "gaia_only",
		fill: theme.violet,
		labelKey: "crossGaiaOnly",
		nameKey: "crossGaiaOnlyName",
	},
	both_sure: {
		id: "both_sure",
		fill: theme.accent,
		labelKey: "crossSure",
		nameKey: "crossSureName",
	},
	both_uncertain: {
		id: "both_uncertain",
		fill: theme.pink,
		labelKey: "crossUncertain",
		nameKey: "crossUncertainName",
	},
	euclid_only: {
		id: "euclid_only",
		fill: theme.cyan,
		labelKey: "crossEuclidOnly",
		nameKey: "crossEuclidOnlyName",
	},
}

const overlapOrder: CrossmatchCategory[] = [
	"gaia_only",
	"both_sure",
	"both_uncertain",
	"euclid_only",
]
const recoveryOrder: CrossmatchCategory[] = [
	"both_sure",
	"both_uncertain",
	"gaia_only",
]

const typeOrder: CrossmatchObjectType[] = ["star", "galaxy", "qso", "other"]
const typeKeys: Record<CrossmatchObjectType, MessageKey> = {
	star: "crossStars",
	galaxy: "crossGalaxies",
	qso: "crossQuasars",
	other: "crossOther",
}

type Bar = {
	row: number
	x1: number
	x2: number
	count: number
	share: number
	type: CrossmatchObjectType
	segment: Segment
}

type Lane = { row: number; type: CrossmatchObjectType; total: number }

export type CrossmatchPlotInput = {
	summary: CrossmatchSummary
	locale: Locale
}

function percent(share: number, locale: Locale): string {
	const value = share * 100
	if (value > 0 && value < 0.1) return locale === "fr" ? "< 0,1 %" : "< 0.1%"
	// Rounding must not hide the other segments of the bar.
	if (value < 100 && value >= 99.95) {
		return locale === "fr" ? "> 99,9 %" : "> 99.9%"
	}
	const digits = value >= 10 || value === 0 ? 0 : 1
	const text = new Intl.NumberFormat(locale === "fr" ? "fr-FR" : "en-US", {
		maximumFractionDigits: digits,
		minimumFractionDigits: digits,
	}).format(value)
	return locale === "fr" ? `${text} %` : `${text}%`
}

function layout(
	rows: CrossmatchRow[],
	order: CrossmatchCategory[],
): { lanes: Lane[]; bars: Bar[] } {
	const byType = new Map(rows.map((row) => [row.id, row]))
	const lanes: Lane[] = []
	const bars: Bar[] = []
	for (const type of typeOrder) {
		const row = byType.get(type)
		if (!row) continue
		const total = order.reduce((sum, id) => sum + (row.counts[id] ?? 0), 0)
		if (total <= 0) continue
		const index = lanes.length
		lanes.push({ row: index, type, total })
		let x = 0
		for (const id of order) {
			const count = row.counts[id] ?? 0
			if (count <= 0) continue
			const share = count / total
			bars.push({
				row: index,
				x1: x,
				x2: x + share,
				count,
				share,
				type,
				segment: segments[id],
			})
			x += share
		}
	}
	return { lanes, bars }
}

function sum(rows: CrossmatchRow[], ids: CrossmatchCategory[]): number {
	return rows.reduce(
		(total, row) =>
			total + ids.reduce((part, id) => part + (row.counts[id] ?? 0), 0),
		0,
	)
}

function tip(bar: Bar, locale: Locale): string {
	return [
		t(locale, typeKeys[bar.type]),
		t(locale, bar.segment.nameKey),
		`${formatCount(bar.count, locale)} · ${percent(bar.share, locale)}`,
	].join("\n")
}

function stackedShares(
	input: CrossmatchPlotInput,
	width: number,
	rows: CrossmatchRow[],
	order: CrossmatchCategory[],
	caption: string,
): HTMLElement {
	const { locale } = input
	const { lanes, bars } = layout(rows, order)
	const laneHeight = 62
	const height = Math.max(1, lanes.length) * laneHeight + 8
	// Write the share inside a segment only when it has room for it.
	const labelled = bars.filter((bar) => (bar.x2 - bar.x1) * width >= 46)

	const svg = Plot.plot({
		width,
		height,
		marginTop: 4,
		marginRight: 2,
		marginBottom: 4,
		marginLeft: 2,
		style: plotStyle,
		x: { domain: [0, 1], axis: null },
		y: { domain: [0, Math.max(1, lanes.length)], axis: null, reverse: true },
		marks: [
			Plot.rect(lanes, {
				x1: 0,
				x2: 1,
				y1: (lane: Lane) => lane.row + 0.42,
				y2: (lane: Lane) => lane.row + 0.86,
				fill: theme.line,
			}),
			Plot.rect(bars, {
				x1: "x1",
				x2: "x2",
				y1: (bar: Bar) => bar.row + 0.42,
				y2: (bar: Bar) => bar.row + 0.86,
				fill: (bar: Bar) => bar.segment.fill,
				insetRight: 1,
				title: (bar: Bar) => tip(bar, locale),
			}),
			Plot.text(labelled, {
				x: (bar: Bar) => (bar.x1 + bar.x2) / 2,
				y: (bar: Bar) => bar.row + 0.64,
				text: (bar: Bar) => percent(bar.share, locale),
				// Every neon is light: dark text reads on all of them.
				fill: theme.bg,
				fontSize: 11,
				fontWeight: 600,
				pointerEvents: "none",
			}),
			Plot.text(lanes, {
				x: 0,
				y: (lane: Lane) => lane.row + 0.22,
				text: (lane: Lane) =>
					`${t(locale, typeKeys[lane.type])} · ${formatCompact(lane.total, locale)}`,
				textAnchor: "start",
				fill: theme.paper,
				fontSize: 12,
			}),
		],
	}) as SVGSVGElement

	const figure = document.createElement("figure")
	figure.className = "crossmatch-figure"
	const legend = document.createElement("ul")
	legend.className = "binary-legend"
	for (const id of order) {
		const segment = segments[id]
		const item = document.createElement("li")
		const swatch = document.createElement("span")
		swatch.className = "binary-swatch"
		swatch.style.background = segment.fill
		item.append(swatch, document.createTextNode(t(locale, segment.labelKey)))
		legend.append(item)
	}
	const note = document.createElement("figcaption")
	setHighlightedText(note, caption)
	figure.append(svg, legend, note)
	return figure
}

function fill(template: string, values: Record<string, string>): string {
	return template.replace(/\{(\w+)\}/g, (match, key: string) =>
		key in values ? (values[key] ?? match) : match,
	)
}

export function euclidOverlapPlot(
	input: CrossmatchPlotInput,
	width: number,
): HTMLElement {
	const { summary, locale } = input
	const area = new Intl.NumberFormat(locale === "fr" ? "fr-FR" : "en-US", {
		maximumFractionDigits: 1,
	}).format(summary.area_deg2)
	const radius = new Intl.NumberFormat(locale === "fr" ? "fr-FR" : "en-US", {
		maximumFractionDigits: 2,
	}).format(summary.field_radius_deg)
	const caption = fill(t(locale, "crossOverlapLegend"), {
		fields: formatCount(summary.fields.length, locale),
		radius,
		area,
		euclid: formatCount(
			sum(summary.rows, ["both_sure", "both_uncertain", "euclid_only"]),
			locale,
		),
		gaia: formatCount(
			sum(summary.gaia_rows, ["both_sure", "both_uncertain", "gaia_only"]),
			locale,
		),
	})
	return stackedShares(input, width, summary.rows, overlapOrder, caption)
}

export function euclidRecoveryPlot(
	input: CrossmatchPlotInput,
	width: number,
): HTMLElement {
	const { summary, locale } = input
	const reasons = summary.uncertain_reasons
	const caption = fill(t(locale, "crossRecoveryLegend"), {
		uncertain: formatCount(sum(summary.gaia_rows, ["both_uncertain"]), locale),
		crowded: formatCount(reasons.crowded ?? 0, locale),
		link: formatCount(
			(reasons.no_pipeline_link ?? 0) + (reasons.several_links ?? 0),
			locale,
		),
		magnitude: formatCount(reasons.magnitude_gap ?? 0, locale),
	})
	return stackedShares(input, width, summary.gaia_rows, recoveryOrder, caption)
}
