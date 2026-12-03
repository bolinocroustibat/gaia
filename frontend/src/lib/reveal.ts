import type { Action } from "svelte/action"

export type RevealKind = "rise" | "down" | "right" | "fade"

const played = new Set<string>()

/**
 * Hides the element until it first scrolls into view, then plays a short CSS
 * entrance (app.css). Each key plays once per page, so switching release does
 * not replay it.
 */
export function armReveal(
	node: Element,
	kind: RevealKind,
	key: string,
): () => void {
	if (
		played.has(key) ||
		window.matchMedia("(prefers-reduced-motion: reduce)").matches
	) {
		return () => {}
	}
	const classes = ["reveal-pending", "reveal-play", `reveal-${kind}`]
	let timer = 0
	const finish = (event?: Event) => {
		if (event && event.target !== node) return
		clearTimeout(timer)
		node.removeEventListener("animationend", finish)
		node.classList.remove(...classes)
	}
	const observer = new IntersectionObserver(
		(entries) => {
			if (!entries.some((entry) => entry.isIntersecting)) return
			observer.disconnect()
			played.add(key)
			node.addEventListener("animationend", finish)
			timer = window.setTimeout(() => finish(), 900)
			node.classList.replace("reveal-pending", "reveal-play")
		},
		{ threshold: 0.2 },
	)
	node.classList.add("reveal-pending", `reveal-${kind}`)
	observer.observe(node.parentElement ?? node)
	return () => {
		observer.disconnect()
		finish()
	}
}

export const reveal: Action<
	Element,
	{ kind: RevealKind; key?: string } | undefined
> = (node, options) => {
	if (!options?.key) return
	return { destroy: armReveal(node, options.kind, options.key) }
}
