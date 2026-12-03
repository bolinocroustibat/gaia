import type { Locale } from "#lib/i18n/locale.svelte.ts"
import type { LayoutLoad } from "./$types"

export const prerender = true
// `/fr/` becomes `fr/index.html`, which any static server finds on its own.
export const trailingSlash = "always"

export const load: LayoutLoad = ({ params }) => ({
	locale: (params.lang === "fr" ? "fr" : "en") satisfies Locale as Locale,
})
