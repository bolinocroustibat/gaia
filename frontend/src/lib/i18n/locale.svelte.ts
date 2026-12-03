export type Locale = "fr" | "en"

/** English lives at the root, French under /fr/; each page has its own meta. */
export const LOCALE_PATHS: Record<Locale, string> = { en: "/", fr: "/fr/" }

const STORAGE_KEY = "gaia-locale"

function readStored(): Locale | null {
	try {
		const saved = localStorage.getItem(STORAGE_KEY)
		return saved === "fr" || saved === "en" ? saved : null
	} catch {
		return null
	}
}

function localeOfPath(pathname: string): Locale {
	return pathname.startsWith("/fr") ? "fr" : "en"
}

/**
 * The URL decides, except at the root: a reader who chose French, or whose
 * browser is in French, is sent on to /fr/ as before.
 */
function readInitial(): Locale {
	if (typeof location === "undefined") return "en"
	const fromPath = localeOfPath(location.pathname)
	if (fromPath === "fr") return "fr"
	const saved = readStored()
	if (saved) return saved
	if (
		typeof navigator !== "undefined" &&
		navigator.language.toLowerCase().startsWith("fr")
	) {
		return "fr"
	}
	return "en"
}

export const localeState = $state({ value: readInitial() as Locale })

function syncUrl(locale: Locale): void {
	if (typeof location === "undefined") return
	if (localeOfPath(location.pathname) === locale) return
	history.replaceState(
		history.state,
		"",
		LOCALE_PATHS[locale] + location.search + location.hash,
	)
}

export function setLocale(next: Locale): void {
	localeState.value = next
	try {
		localStorage.setItem(STORAGE_KEY, next)
	} catch {
		// Private mode: the choice just lasts for this visit.
	}
	syncDocumentLang()
}

export function syncDocumentLang(): void {
	if (typeof document !== "undefined") {
		document.documentElement.lang = localeState.value
	}
	syncUrl(localeState.value)
}
