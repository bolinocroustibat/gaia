import type { Handle } from "@sveltejs/kit/hooks"

// app.html is shared: give the French page its own lang attribute. Pages are
// prerendered, so this only runs at build time.
export const handle: Handle = ({ event, resolve }) =>
	resolve(event, {
		transformPageChunk: ({ html }) =>
			event.params.lang === "fr"
				? html.replace('<html lang="en">', '<html lang="fr">')
				: html,
	})
