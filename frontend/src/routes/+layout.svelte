<script lang="ts">
import "@fontsource/geist/latin-400.css"
import "@fontsource/geist/latin-500.css"
import "@fontsource/geist-mono/latin-400.css"
import "../app.css"
import { onMount, untrack } from "svelte"
import {
	LOCALE_PATHS,
	localeState,
	preferredLocale,
} from "#lib/i18n/locale.svelte.ts"
import { goto } from "$app/navigation"
import type { LayoutProps } from "./$types"

const { children, data }: LayoutProps = $props()

// Crawlers render pages in en-US: redirecting them would hide the French page.
const CRAWLER = /bot|crawl|spider|slurp/i

// Set before the page renders, also when prerendering, where effects do not run.
localeState.value = untrack(() => data.locale)
$effect.pre(() => {
	localeState.value = data.locale
})

onMount(() => {
	if (
		data.locale === "en" &&
		preferredLocale() === "fr" &&
		!CRAWLER.test(navigator.userAgent)
	) {
		goto(LOCALE_PATHS.fr + location.hash, { replace: true, reset: false })
	}
})

$effect(() => {
	document.documentElement.lang = data.locale
})
</script>

{@render children()}
