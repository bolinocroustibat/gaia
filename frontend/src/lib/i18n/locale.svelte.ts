export type Locale = "fr" | "en"

/** English lives at the root, French under /fr/; each page has its own meta. */
export const LOCALE_PATHS: Record<Locale, string> = { en: "/", fr: "/fr/" }

const STORAGE_KEY = "gaia-locale"

/** Set from the route by the layout, so every component reads the same value. */
export const localeState = $state({ value: "en" as Locale })

function readStored(): string | null {
	try {
		return localStorage.getItem(STORAGE_KEY)
	} catch {
		return null
	}
}

export function preferredLocale(): Locale {
	const saved = readStored()
	if (saved === "fr" || saved === "en") return saved
	return navigator.language.toLowerCase().startsWith("fr") ? "fr" : "en"
}

export function saveLocale(next: Locale): void {
	try {
		localStorage.setItem(STORAGE_KEY, next)
	} catch {
		// Private mode: the choice just lasts for this visit.
	}
}
