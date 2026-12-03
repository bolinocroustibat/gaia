<script lang="ts" generics="T">
import { armReveal, type RevealKind } from "../reveal"

let {
	data,
	render,
	entrance,
	revealKey,
}: {
	data: T
	render: (data: T, width: number) => HTMLElement
	entrance?: RevealKind
	revealKey?: string
} = $props()

let host = $state<HTMLDivElement | undefined>()
let width = $state(0)

$effect(() => {
	const node = host
	if (!node) return
	let frame = 0
	const observer = new ResizeObserver((entries) => {
		const next = Math.floor(entries[0]?.contentRect.width ?? 0)
		cancelAnimationFrame(frame)
		frame = requestAnimationFrame(() => {
			if (next !== width) width = next
		})
	})
	observer.observe(node)
	return () => {
		cancelAnimationFrame(frame)
		observer.disconnect()
	}
})

$effect(() => {
	const node = host
	const nextWidth = width
	const value = data
	if (!node || nextWidth < 32) return
	const plot = render(value, nextWidth)
	node.replaceChildren(plot)
	let disarm = () => {}
	if (entrance && revealKey) {
		const svg = plot instanceof SVGSVGElement ? plot : plot.querySelector("svg")
		disarm = armReveal(
			entrance === "fade" ? node : (svg ?? node),
			entrance,
			revealKey,
		)
	}
	return () => {
		disarm()
		plot.remove()
	}
})
</script>

<div class="plot-host" bind:this={host}></div>

<style>
  .plot-host {
    width: 100%;
  }

  .plot-host :global(figure) {
    position: relative;
    margin: 0;
  }

  .plot-host :global(.orbit-figure figcaption),
  .plot-host :global(.asteroid-figure figcaption),
  .plot-host :global(.distance-figure figcaption),
  .plot-host :global(.binary-figure figcaption),
  .plot-host :global(.transit-figure figcaption),
  .plot-host :global(.crossmatch-figure figcaption),
  .plot-host :global(.orbit-credit) {
    margin: 0.9rem 0 0;
    max-width: 36rem;
    color: var(--muted);
    font-family: var(--font-mono);
    font-size: 0.78rem;
    line-height: 1.45;
  }

  /* One method per line: the labels carry an explanation and run long. */
  .plot-host :global(.binary-legend) {
    display: grid;
    justify-items: start;
    gap: 0.5rem;
    max-width: 40rem;
    margin: 0.85rem 0 0;
    padding: 0;
    list-style: none;
    color: var(--paper);
    font-family: var(--font-mono);
    font-size: 0.78rem;
    line-height: 1.35;
  }

  /* A wrapped label lines up under its text, not under the swatch. */
  .plot-host :global(.binary-legend li) {
    display: flex;
    align-items: flex-start;
    gap: 0.45rem;
  }

  .plot-host :global(.binary-swatch) {
    width: 0.7rem;
    height: 0.7rem;
    flex: none;
    margin-top: 0.2rem;
  }

  .plot-host :global(.orbit-credit) {
    margin-top: 0.35rem;
    font-size: 0.68rem;
    letter-spacing: 0.02em;
  }

  .plot-host :global(svg) {
    display: block;
    max-width: 100%;
    height: auto;
    overflow: visible;
  }

  .plot-host :global(text) {
    font-family: var(--font-mono);
  }

  .plot-host :global(.family-tip) {
    position: absolute;
    z-index: 2;
    display: grid;
    gap: 0.28rem;
    margin: 0;
    padding: 0.55rem 0.7rem;
    background: var(--bg);
    border: 1px solid var(--line);
    color: var(--paper);
    font-family: var(--font-mono);
    font-size: 11px;
    line-height: 1.45;
    pointer-events: none;
  }

  .plot-host :global(.family-tip p) {
    margin: 0;
  }

  .plot-host :global(.family-tip::before) {
    content: "";
    position: absolute;
    width: 0;
    height: 0;
    border: 6px solid transparent;
  }

  .plot-host :global(.family-tip[data-aim="left"]::before) {
    left: -12px;
    top: 1.15rem;
    border-right-color: var(--accent);
  }

  .plot-host :global(.family-tip[data-aim="left-low"]::before) {
    left: -12px;
    bottom: 1.5rem;
    border-right-color: var(--accent);
  }

  .plot-host :global(.family-name) {
    color: var(--accent);
    letter-spacing: 0.02em;
  }

  .plot-host :global(.hr-figure:not(.is-visible) .hr-mark),
  .plot-host :global(.hr-figure:not(.is-visible) .family-tip) {
    opacity: 0;
  }

  .plot-host :global(.hr-figure .hr-mark),
  .plot-host :global(.hr-figure .family-tip) {
    transition: opacity 0.95s ease;
  }

  .plot-host :global(.hr-figure.is-visible .hr-mark[data-family="main"]),
  .plot-host :global(.hr-figure.is-visible .family-tip[data-family="main"]) {
    transition-delay: 0.15s;
  }

  .plot-host :global(.hr-figure.is-visible .hr-mark[data-family="giants"]),
  .plot-host :global(.hr-figure.is-visible .family-tip[data-family="giants"]) {
    transition-delay: 1.2s;
  }

  .plot-host :global(.hr-figure.is-visible .hr-mark[data-family="dwarfs"]),
  .plot-host :global(.hr-figure.is-visible .family-tip[data-family="dwarfs"]) {
    transition-delay: 2.25s;
  }

  @media (prefers-reduced-motion: reduce) {
    .plot-host :global(.hr-figure:not(.is-visible) .hr-mark),
    .plot-host :global(.hr-figure:not(.is-visible) .family-tip) {
      opacity: 1;
    }

    .plot-host :global(.hr-figure .hr-mark),
    .plot-host :global(.hr-figure .family-tip) {
      transition: none;
    }
  }
</style>
