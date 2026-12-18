<script lang="ts">
import { untrack } from "svelte"
import { asteroidTypesPlot } from "../charts/asteroids"
import { binaryPeriodPlot, planetPeriodPlot } from "../charts/binaryPeriods"
import { blackHolePlot } from "../charts/blackHoles"
import { euclidOverlapPlot, euclidRecoveryPlot } from "../charts/crossmatch"
import { funnelRows } from "../charts/funnel"
import { galaxyDistancePlot } from "../charts/galaxyDistances"
import { hrPlot } from "../charts/hr"
import { orbitPlot } from "../charts/orbits"
import { transitSizePlot } from "../charts/transitSizes"
import { localizedBins, localizedRows } from "../i18n/data"
import { localeState } from "../i18n/locale.svelte"
import { t } from "../i18n/messages"
import { loadPanel } from "../load"
import type { PanelPayload, SectionKind } from "../types"
import AsteroidOrbits from "./AsteroidOrbits.svelte"
import Funnel from "./Funnel.svelte"
import GalaxyCloud from "./GalaxyCloud.svelte"
import KpiStrip from "./KpiStrip.svelte"
import PlotFrame from "./PlotFrame.svelte"

let {
	id,
	kind,
	path,
	comparePath,
}: { id: string; kind: SectionKind; path: string; comparePath?: string } =
	$props()

let host = $state<HTMLDivElement | undefined>()
let payload = $state.raw<PanelPayload | null>(null)
let failed = $state(false)

$effect(() => {
	const node = host
	const target = path
	const compare = comparePath
	const panel = kind
	if (!node) return
	let cancelled = false
	let started = false
	if (untrack(() => payload?.kind) !== panel) payload = null
	failed = false

	const observer = new IntersectionObserver(
		(entries) => {
			if (started || !entries.some((entry) => entry.isIntersecting)) return
			started = true
			observer.disconnect()
			loadPanel(panel, target, compare)
				.then((value) => {
					if (!cancelled) payload = value
				})
				.catch(() => {
					if (cancelled) return
					payload = null
					failed = true
				})
		},
		{ rootMargin: "320px" },
	)
	observer.observe(node)

	return () => {
		cancelled = true
		observer.disconnect()
	}
})

const kpiRows = $derived(
	payload?.kind === "kpi"
		? localizedRows(localeState.value, payload.summary.rows ?? [])
		: [],
)
const kpiBarRows = $derived(
	payload?.kind === "kpi"
		? localizedRows(localeState.value, payload.summary.bar_rows ?? [])
		: [],
)
const funnel = $derived(
	payload?.kind === "funnel"
		? localizedRows(localeState.value, funnelRows(payload.summary.steps ?? []))
		: [],
)
const hrBins = $derived(
	payload?.kind === "hr"
		? localizedBins(localeState.value, payload.bins)
		: null,
)
const asteroidTypesView = $derived(
	payload?.kind === "asteroid-types"
		? { bins: payload.bins, locale: localeState.value }
		: null,
)
const hrView = $derived(
	hrBins ? { bins: hrBins, locale: localeState.value } : null,
)
const orbitView = $derived(
	payload?.kind === "orbits"
		? { planets: payload.planets, locale: localeState.value }
		: payload?.kind === "planet-distances"
			? {
					planets: payload.planets,
					candidates: payload.candidates,
					locale: localeState.value,
				}
			: null,
)
const planetPeriodView = $derived(
	payload?.kind === "planet-periods"
		? { bins: payload.bins, locale: localeState.value }
		: null,
)
const blackHoleView = $derived(
	payload?.kind === "black-holes"
		? { ...payload.chart, locale: localeState.value }
		: null,
)
const transitView = $derived(
	payload?.kind === "transit-sizes"
		? { planets: payload.planets, locale: localeState.value }
		: null,
)
const distanceView = $derived(
	payload?.kind === "galaxy-distances"
		? { bins: payload.bins, locale: localeState.value }
		: null,
)
const overlapView = $derived(
	payload?.kind === "euclid-overlap"
		? { summary: payload.summary, locale: localeState.value }
		: null,
)
const recoveryView = $derived(
	payload?.kind === "euclid-recovery"
		? { summary: payload.summary, locale: localeState.value }
		: null,
)
const binaryView = $derived(
	payload?.kind === "binary-periods"
		? { bins: payload.bins, locale: localeState.value }
		: null,
)
</script>

<div bind:this={host}>
  {#if payload?.kind === "kpi"}
    <KpiStrip rows={kpiRows} barRows={kpiBarRows} revealKey={id} />
  {:else if payload?.kind === "funnel"}
    <Funnel rows={funnel} revealKey={id} />
  {:else if hrView}
    <PlotFrame data={hrView} render={hrPlot} />
  {:else if payload?.kind === "asteroid-orbits"}
    <AsteroidOrbits orbits={payload.orbits} />
  {:else if asteroidTypesView}
    <PlotFrame data={asteroidTypesView} render={asteroidTypesPlot} entrance="rise" revealKey={id} />
  {:else if orbitView}
    <PlotFrame data={orbitView} render={orbitPlot} entrance="fade" revealKey={id} />
  {:else if distanceView}
    <PlotFrame data={distanceView} render={galaxyDistancePlot} entrance="rise" revealKey={id} />
  {:else if binaryView}
    <PlotFrame data={binaryView} render={binaryPeriodPlot} entrance="rise" revealKey={id} />
  {:else if planetPeriodView}
    <PlotFrame data={planetPeriodView} render={planetPeriodPlot} entrance="rise" revealKey={id} />
  {:else if transitView}
    <PlotFrame data={transitView} render={transitSizePlot} entrance="fade" revealKey={id} />
  {:else if blackHoleView}
    <PlotFrame data={blackHoleView} render={blackHolePlot} entrance="fade" revealKey={id} />
  {:else if overlapView}
    <PlotFrame data={overlapView} render={euclidOverlapPlot} entrance="fade" revealKey={id} />
  {:else if recoveryView}
    <PlotFrame data={recoveryView} render={euclidRecoveryPlot} entrance="fade" revealKey={id} />
  {:else if payload?.kind === "galaxy-3d"}
    <GalaxyCloud table={payload.table} />
  {:else if payload?.kind === "galaxy-map"}
    <GalaxyCloud
      table={payload.table}
      view="galaxies"
      fields={["source_id", "redshift", "light_travel_distance_gly", "phot_g_mean_mag"]}
      labelKey="galaxyMapCanvasLabel"
      markerKey="milkyWay"
    />
  {:else if failed}
    <p class="pending">{t(localeState.value, "panelLoadFailed")}</p>
  {:else}
    <p class="pending" aria-hidden="true">…</p>
  {/if}
</div>

<style>
  .pending {
    margin: 0;
    color: var(--muted);
    font-family: var(--font-mono);
    letter-spacing: 0.02em;
  }
</style>
