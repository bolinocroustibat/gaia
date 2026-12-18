import { localizedFieldLabel } from "./i18n/data"
import type { Locale } from "./i18n/locale.svelte"

function tag(loc: Locale): string {
	return loc === "fr" ? "fr-FR" : "en-US"
}

export function formatCount(value: number, loc: Locale): string {
	return new Intl.NumberFormat(tag(loc)).format(value)
}

export function formatCompact(value: number, loc: Locale): string {
	return new Intl.NumberFormat(tag(loc), {
		notation: "compact",
		maximumFractionDigits: 1,
	}).format(value)
}

export function formatMeasure(value: number, loc: Locale): string {
	return new Intl.NumberFormat(tag(loc), {
		maximumFractionDigits: 2,
	}).format(value)
}

export function formatDate(iso: string, loc: Locale): string {
	const date = new Date(iso)
	if (Number.isNaN(date.getTime())) return iso
	return new Intl.DateTimeFormat(tag(loc), { dateStyle: "long" }).format(date)
}

const FIELD_UNITS: Record<string, string> = {
	ra: "°",
	dec: "°",
	phot_g_mean_mag: "mag",
	x_gc: "kpc",
	y_gc: "kpc",
	z_gc: "kpc",
	distance_pc: "pc",
	parallax: "mas",
}

const FIELD_UNITS_BY_LOCALE: Record<string, Record<Locale, string>> = {
	light_travel_distance_gly: {
		fr: "milliards d’années-lumière",
		en: "billion light-years",
	},
}

export function formatField(
	name: string,
	value: string | number,
	loc: Locale,
): string {
	const label = localizedFieldLabel(loc, name)
	if (name === "source_id") return `${label} ${value}`
	const unit = FIELD_UNITS_BY_LOCALE[name]?.[loc] ?? FIELD_UNITS[name]
	const text = typeof value === "number" ? formatMeasure(value, loc) : value
	return unit ? `${label} ${text} ${unit}` : `${label} ${text}`
}

/**
 * French puts a space before ? ! : ; that must not break: a lone "?" at the
 * start of a line reads as an error. English never has a space there, so
 * this is safe in both languages.
 */
export function keepPunctuation(text: string): string {
	return text.replace(/ ([?!:;])/g, "\u202f$1")
}

export type TextPart = { text: string; number: boolean }

const NUMBER =
	/(?<![\p{L}\p{N}:-])\d+(?:[\u202f\u00a0 ,.]\d{1,3})*(?:[\u202f\u00a0 ]?%)?(?: (?:millions?|milliards?|billions?))?(?![\p{L}\p{N}:])/gu
const SCALE = / (?:millions?|milliards?|billions?)$/
const YEAR = /^(?:1[89]|20)\d{2}$/
const DURATION =
	/^[\u202f\u00a0 ](?:mois|ans?|années?(?!-)|jours?|heures?|minutes?|months?|years?(?!-)|days?|hours?|minutes?)(?![\p{L}-])/u
const DECIMAL = /[,.]\d{1,2}$|[,.]\d{4,}$/

function isHighlighted(figure: string, after: string): boolean {
	if (YEAR.test(figure) || figure.endsWith("%")) return false
	if (SCALE.test(figure)) return true
	if (DURATION.test(after)) return false
	if (DECIMAL.test(figure)) return Number(figure.replace(",", ".")) >= 1
	return true
}

export function splitNumbers(text: string): TextPart[] {
	const parts: TextPart[] = []
	let last = 0
	for (const match of text.matchAll(NUMBER)) {
		const start = match.index ?? 0
		const end = start + match[0].length
		if (!isHighlighted(match[0], text.slice(end, end + 12))) continue
		if (start > last)
			parts.push({ text: text.slice(last, start), number: false })
		parts.push({ text: match[0], number: true })
		last = start + match[0].length
	}
	if (last < text.length) parts.push({ text: text.slice(last), number: false })
	return parts
}

export function setHighlightedText(element: HTMLElement, text: string): void {
	element.replaceChildren(
		...splitNumbers(text).map((part) => {
			if (!part.number) return document.createTextNode(part.text)
			const strong = document.createElement("strong")
			strong.className = "num"
			strong.textContent = part.text
			return strong
		}),
	)
}
