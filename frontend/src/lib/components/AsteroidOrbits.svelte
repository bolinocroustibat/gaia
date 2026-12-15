<script lang="ts">
import { untrack } from "svelte"
import { localeState } from "../i18n/locale.svelte"
import { t } from "../i18n/messages"
import { theme } from "../theme"
import type { AsteroidOrbits, OrbitColumns } from "../types"

let { orbits }: { orbits: AsteroidOrbits } = $props()

const GM_SUN = 0.01720209895 ** 2
/** About one turn of Jupiter (12 years) in 30 seconds. */
const DAYS_PER_SECOND = 146
const PLANET_KEYS: Record<
	string,
	"asteroidEarth" | "asteroidMars" | "asteroidJupiter"
> = {
	earth: "asteroidEarth",
	mars: "asteroidMars",
	jupiter: "asteroidJupiter",
}

let host = $state<HTMLDivElement | undefined>()
let canvas = $state<HTMLCanvasElement | undefined>()
let size = $state(0)
let playing = $state(
	typeof window === "undefined" ||
		!window.matchMedia("(prefers-reduced-motion: reduce)").matches,
)
let visible = $state(false)
let days = $state(0)

type Orbit = {
	count: number
	a: Float64Array
	e: Float64Array
	b: Float64Array
	m: Float64Array
	n: Float64Array
	px: Float64Array
	py: Float64Array
	qx: Float64Array
	qy: Float64Array
	anomaly: Float64Array
}

function prepare(columns: OrbitColumns): Orbit {
	const count = columns.a.length
	const a = Float64Array.from(columns.a)
	const e = Float64Array.from(columns.e)
	return {
		count,
		a,
		e,
		b: a.map((value, index) => value * Math.sqrt(1 - e[index] ** 2)),
		m: Float64Array.from(columns.m),
		n: a.map((value) => Math.sqrt(GM_SUN / value ** 3)),
		px: Float64Array.from(columns.px),
		py: Float64Array.from(columns.py),
		qx: Float64Array.from(columns.qx),
		qy: Float64Array.from(columns.qy),
		anomaly: Float64Array.from(columns.m),
	}
}

const asteroids = $derived(prepare(orbits.columns))
const planets = $derived(prepare(orbits.planets))

/** Moves every body to ``time``, starting Newton from its last anomaly. */
function place(orbit: Orbit, time: number, out: Float64Array): void {
	for (let index = 0; index < orbit.count; index++) {
		const e = orbit.e[index]
		const mean = orbit.m[index] + orbit.n[index] * time
		let anomaly = orbit.anomaly[index]
		for (let step = 0; step < 6; step++) {
			const delta =
				(anomaly - e * Math.sin(anomaly) - mean) / (1 - e * Math.cos(anomaly))
			anomaly -= delta
			if (Math.abs(delta) < 1e-9) break
		}
		orbit.anomaly[index] = anomaly
		const x = orbit.a[index] * (Math.cos(anomaly) - e)
		const y = orbit.b[index] * Math.sin(anomaly)
		out[2 * index] = x * orbit.px[index] + y * orbit.qx[index]
		out[2 * index + 1] = x * orbit.py[index] + y * orbit.qy[index]
	}
}

function ellipse(orbit: Orbit, index: number): [number, number][] {
	const points: [number, number][] = []
	for (let step = 0; step <= 180; step++) {
		const anomaly = (step / 180) * 2 * Math.PI
		const x = orbit.a[index] * (Math.cos(anomaly) - orbit.e[index])
		const y = orbit.b[index] * Math.sin(anomaly)
		points.push([
			x * orbit.px[index] + y * orbit.qx[index],
			x * orbit.py[index] + y * orbit.qy[index],
		])
	}
	return points
}

function dateLabel(time: number): string {
	const start = new Date(`${orbits.date}T00:00:00Z`)
	const shown = new Date(start.getTime() + time * 86_400_000)
	return shown.toLocaleDateString(localeState.value, {
		month: "long",
		year: "numeric",
		timeZone: "UTC",
	})
}

function draw(time: number): void {
	const context = canvas?.getContext("2d")
	if (!canvas || !context || size <= 0) return
	const ratio = window.devicePixelRatio || 1
	const scale = size / 2 / orbits.extent_au
	const toX = (x: number) => size / 2 + x * scale
	const toY = (y: number) => size / 2 - y * scale
	context.setTransform(ratio, 0, 0, ratio, 0, 0)
	context.fillStyle = theme.bg
	context.fillRect(0, 0, size, size)

	context.strokeStyle = theme.paper
	context.globalAlpha = 0.35
	context.setLineDash([2, 4])
	context.lineWidth = 1
	for (let index = 0; index < planets.count; index++) {
		context.beginPath()
		ellipse(planets, index).forEach(([x, y], step) => {
			if (step === 0) context.moveTo(toX(x), toY(y))
			else context.lineTo(toX(x), toY(y))
		})
		context.stroke()
	}
	context.setLineDash([])

	const spots = new Float64Array(asteroids.count * 2)
	place(asteroids, time, spots)
	context.fillStyle = theme.accent
	context.globalAlpha = 0.5
	const dot = size < 480 ? 1 : 1.3
	for (let index = 0; index < asteroids.count; index++) {
		context.fillRect(
			toX(spots[2 * index]) - dot / 2,
			toY(spots[2 * index + 1]) - dot / 2,
			dot,
			dot,
		)
	}

	context.globalAlpha = 1
	context.fillStyle = theme.paper
	context.beginPath()
	context.arc(size / 2, size / 2, 5, 0, 2 * Math.PI)
	context.fill()

	const where = new Float64Array(planets.count * 2)
	place(planets, time, where)
	context.font = "11px 'Geist Mono', monospace"
	context.textAlign = "center"
	for (let index = 0; index < planets.count; index++) {
		const x = toX(where[2 * index])
		const y = toY(where[2 * index + 1])
		context.beginPath()
		context.arc(x, y, 3.5, 0, 2 * Math.PI)
		context.fillStyle = theme.bg
		context.fill()
		context.strokeStyle = theme.paper
		context.lineWidth = 1.5
		context.stroke()
		context.fillStyle = theme.paper
		const key = PLANET_KEYS[orbits.planets.id[index]]
		if (key) context.fillText(t(localeState.value, key), x, y - 9)
	}
	context.fillText(t(localeState.value, "asteroidSun"), size / 2, size / 2 + 18)

	context.textAlign = "left"
	context.fillStyle = theme.muted
	context.fillText(dateLabel(time), 10, 20)
}

$effect(() => {
	const element = host
	if (!element) return
	const resize = new ResizeObserver((entries) => {
		size = Math.min(680, Math.floor(entries[0]?.contentRect.width ?? 0))
	})
	resize.observe(element)
	const seen = new IntersectionObserver((entries) => {
		visible = entries[0]?.isIntersecting ?? false
	})
	seen.observe(element)
	return () => {
		resize.disconnect()
		seen.disconnect()
	}
})

$effect(() => {
	if (!canvas || size <= 0) return
	const ratio = window.devicePixelRatio || 1
	canvas.width = Math.round(size * ratio)
	canvas.height = Math.round(size * ratio)
	void localeState.value
	draw(untrack(() => days))
})

$effect(() => {
	if (!playing || !visible) return
	let frame = 0
	let last = performance.now()
	const tick = (now: number) => {
		days += (Math.min(now - last, 100) / 1000) * DAYS_PER_SECOND
		last = now
		draw(days)
		frame = requestAnimationFrame(tick)
	}
	frame = requestAnimationFrame(tick)
	return () => cancelAnimationFrame(frame)
})
</script>

<div class="orbits" bind:this={host}>
  <div role="img" aria-label={t(localeState.value, "asteroidMapLabel")}>
    <canvas
      bind:this={canvas}
      style:width="{size}px"
      style:height="{size}px"
    ></canvas>
  </div>
  <button type="button" class="play" onclick={() => (playing = !playing)}>
    {playing ? t(localeState.value, "asteroidPause") : t(localeState.value, "asteroidPlay")}
  </button>
</div>

<style>
  .orbits {
    display: grid;
    gap: 0.75rem;
    justify-items: start;
  }

  canvas {
    display: block;
    border: 1px solid var(--line);
  }

  .play {
    padding: 0.4rem 0.8rem;
    border: 1px solid var(--line);
    background: transparent;
    color: var(--paper);
    font-family: var(--font-mono);
    font-size: 0.78rem;
    cursor: pointer;
  }

  .play:hover,
  .play:focus-visible {
    border-color: var(--accent);
  }
</style>
