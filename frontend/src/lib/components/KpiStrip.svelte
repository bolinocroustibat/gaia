<script lang="ts">
import { formatCount } from "../format"
import { localeState } from "../i18n/locale.svelte"
import { t } from "../i18n/messages"
import type { CountRow } from "../types"
import ObjectIcon, { type IconKind } from "./ObjectIcon.svelte"

let { rows, barRows = [] }: { rows: CountRow[]; barRows?: CountRow[] } =
	$props()

const ORDER = [
	"galaxy_candidates",
	"qso_candidates",
	"qso_reference",
	"binary_stars",
	"other_sources",
] as const

const SWATCH: Record<string, string> = {
	galaxy_candidates: "var(--kpi-galaxy)",
	qso_candidates: "var(--kpi-qso)",
	qso_reference: "var(--kpi-qso)",
	binary_stars: "var(--kpi-binary)",
	other_sources: "var(--kpi-other)",
}

const ICON_WIDTH = "clamp(2.4rem, 6vw, 3.6rem)"
const SOLAR_ICON_WIDTH = "clamp(2rem, 4.5vw, 2.8rem)"
const SEG_ICON: Record<string, IconKind> = {
	galaxy_candidates: "galaxy",
	qso_candidates: "qso",
	qso_reference: "qso",
	binary_stars: "binary",
	other_sources: "star",
}
const ROW_ICON: Record<string, IconKind> = {
	exoplanet_candidates: "exoplanet",
	black_holes: "blackhole",
	asteroids: "asteroid",
	comets: "comet",
}

const SECTION: Record<string, string> = {
	galaxy_candidates: "section-galaxies",
	binary_stars: "section-binary_periods",
	other_sources: "section-hr_diagram_bins",
	exoplanet_candidates: "section-exoplanets",
	black_holes: "section-black_holes",
}

const SOLAR_SYSTEM = new Set(["asteroids", "comets"])

type Connector = { key: string; d: string; color: string }

let chartEl = $state<HTMLDivElement | undefined>()
let connectors = $state.raw<Connector[]>([])

function rowKey(row: CountRow): string {
	return row.object_type ?? row.id ?? row.label
}

const totalRow = $derived(
	rows.find((row) => row.id === "objects_total") ?? null,
)

const labelById = $derived.by(() => {
	const map = new Map<string, string>()
	for (const row of rows) {
		if (row.id) map.set(row.id, row.label)
	}
	return map
})

const segments = $derived.by(() => {
	const total = barRows.reduce((sum, row) => sum + row.count, 0)
	if (total <= 0) return []
	const byKey = new Map(barRows.map((row) => [rowKey(row), row]))
	const ordered = ORDER.map((key) => byKey.get(key)).filter(
		(row): row is CountRow => row != null,
	)
	const seen = new Set(ordered.map(rowKey))
	for (const row of barRows) {
		const key = rowKey(row)
		if (!seen.has(key)) ordered.push(row)
	}

	const mapped = ordered.map((row) => {
		const key = rowKey(row)
		return {
			key,
			label: labelById.get(key) ?? row.label,
			count: row.count,
			share: row.count / total,
			color: SWATCH[key] ?? "var(--muted)",
			isRest: key === "other_sources",
		}
	})

	const MIN_PCT = 0.18
	let reserved = 0
	for (const seg of mapped) {
		if (!seg.isRest) reserved += Math.max(seg.share * 100, MIN_PCT)
	}
	return mapped.map((seg) => ({
		...seg,
		widthPct: seg.isRest
			? Math.max(100 - reserved, 0)
			: Math.max(seg.share * 100, MIN_PCT),
	}))
})

const extraRows = $derived(
	rows.filter(
		(row) =>
			row.id &&
			row.id !== "objects_total" &&
			!SOLAR_SYSTEM.has(row.id) &&
			!segments.some((seg) => seg.key === row.id),
	),
)

const solarRows = $derived(
	rows.filter((row) => row.id && SOLAR_SYSTEM.has(row.id)),
)

function measureConnectors() {
	const chart = chartEl
	if (!chart || segments.length === 0) {
		connectors = []
		return
	}

	const chartRect = chart.getBoundingClientRect()
	if (chartRect.width <= 0 || chartRect.height <= 0) {
		connectors = []
		return
	}

	const next: Connector[] = []
	for (const seg of segments) {
		const bar = chart.querySelector<HTMLElement>(`[data-seg="${seg.key}"]`)
		const item = chart.querySelector<HTMLElement>(`[data-legend="${seg.key}"]`)
		const swatch = item?.querySelector<HTMLElement>(".swatch")
		if (!bar || !item || !swatch) continue

		const barRect = bar.getBoundingClientRect()
		const swatchRect = swatch.getBoundingClientRect()

		// Tiny slices: aim at the centre. Wide remainder: aim near its left edge.
		const targetX = seg.isRest
			? barRect.left + Math.min(48, barRect.width * 0.08) - chartRect.left
			: barRect.left + barRect.width / 2 - chartRect.left
		const targetY = barRect.bottom - chartRect.top
		const startX = swatchRect.left + swatchRect.width / 2 - chartRect.left
		const startY = swatchRect.top - chartRect.top
		const midY = startY + (targetY - startY) * 0.45

		next.push({
			key: seg.key,
			color: seg.color,
			d: `M ${startX.toFixed(1)} ${startY.toFixed(1)} C ${startX.toFixed(1)} ${midY.toFixed(1)}, ${targetX.toFixed(1)} ${midY.toFixed(1)}, ${targetX.toFixed(1)} ${targetY.toFixed(1)}`,
		})
	}
	connectors = next
}

$effect(() => {
	// Re-measure when layout inputs change.
	void segments
	void localeState.value
	const chart = chartEl
	if (!chart) return

	measureConnectors()
	const frame = requestAnimationFrame(measureConnectors)
	const observer = new ResizeObserver(() => measureConnectors())
	observer.observe(chart)
	window.addEventListener("resize", measureConnectors)

	return () => {
		cancelAnimationFrame(frame)
		observer.disconnect()
		window.removeEventListener("resize", measureConnectors)
	}
})
</script>

{#snippet content(count: number, text: string, icon: IconKind | undefined, color: string | undefined)}
  <div class="figure" style:color={color}>
    <p class="value">{formatCount(count, localeState.value)}</p>
    {#if icon}
      <ObjectIcon kind={icon} width={ICON_WIDTH} />
    {/if}
  </div>
  <p class="label">{text}</p>
{/snippet}

{#snippet body(key: string, count: number, text: string, icon: IconKind | undefined, color?: string)}
  {#if SECTION[key]}
    <a class="body body-link" href="#{SECTION[key]}">
      {@render content(count, text, icon, color)}
    </a>
  {:else}
    <div class="body">
      {@render content(count, text, icon, color)}
    </div>
  {/if}
{/snippet}

<div class="block">
  {#if totalRow}
    <div class="total">
      <p class="value accent">{formatCount(totalRow.count, localeState.value)}</p>
      <p class="label">{totalRow.label}</p>
    </div>
  {/if}

  <div class="chart" bind:this={chartEl}>
    {#if segments.length > 0}
      <div class="strip-wrap">
        <p class="hint">{t(localeState.value, "kpiShareHint")}</p>
        <div class="strip" role="img" aria-label={t(localeState.value, "kpiShareTitle")}>
          {#each segments as seg (seg.key)}
            <span
              class="seg"
              data-seg={seg.key}
              style:width="{seg.widthPct}%"
              style:background={seg.color}
              title="{seg.label.split('\n')[0]} — {formatCount(seg.count, localeState.value)}"
            ></span>
          {/each}
        </div>
      </div>
    {/if}

    <svg class="connectors" aria-hidden="true">
      <defs>
        {#each segments as seg (seg.key)}
          <marker
            id="kpi-arrow-{seg.key}"
            viewBox="0 0 10 10"
            refX="5"
            refY="5"
            markerWidth="5"
            markerHeight="5"
            orient="auto-start-reverse"
          >
            <path d="M 0 1.5 L 5 5 L 0 8.5" fill="none" stroke={seg.color} stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
          </marker>
        {/each}
      </defs>
      {#each connectors as link (link.key)}
        <path
          d={link.d}
          fill="none"
          stroke={link.color}
          stroke-width="1.25"
          stroke-linecap="round"
          opacity="0.7"
          marker-end="url(#kpi-arrow-{link.key})"
        />
      {/each}
    </svg>

    <ul class="legend">
      {#each segments as seg (seg.key)}
        <li data-legend={seg.key}>
          <span class="swatch" style:background={seg.color}></span>
          {@render body(seg.key, seg.count, seg.label, SEG_ICON[seg.key], seg.color)}
        </li>
      {/each}
      {#each extraRows as row (row.id)}
        <li class="extra">
          <span></span>
          {@render body(row.id ?? "", row.count, row.label, row.id ? ROW_ICON[row.id] : undefined)}
        </li>
      {/each}
    </ul>
  </div>

  {#if solarRows.length > 0}
    <div class="solar">
      <p class="solar-title">{t(localeState.value, "kpiSolarSystem")}</p>
      <ul class="legend">
        {#each solarRows as row (row.id)}
          <li class="extra">
            <span></span>
            <div class="body">
              <div class="figure">
                <p class="value">{formatCount(row.count, localeState.value)}</p>
                {#if row.id && ROW_ICON[row.id]}
                  <ObjectIcon kind={ROW_ICON[row.id]} width={SOLAR_ICON_WIDTH} />
                {/if}
              </div>
              <p class="label">{row.label}</p>
            </div>
          </li>
        {/each}
      </ul>
    </div>
  {/if}
</div>

<style>
  .block {
    display: grid;
    gap: 1.25rem;
  }

  .strip-wrap {
    display: grid;
    gap: 0.45rem;
  }

  .hint {
    margin: 0;
    max-width: 36rem;
    color: var(--muted);
    font-size: 0.85rem;
    line-height: 1.4;
  }

  .total .value {
    margin: 0;
  }

  .total .label {
    margin: 0.55rem 0 0;
  }

  .chart {
    position: relative;
    display: grid;
    gap: 2.4rem;
  }

  .strip {
    display: flex;
    width: 100%;
    height: 28px;
    overflow: hidden;
    background: var(--line);
  }

  .seg {
    flex: none;
    height: 100%;
    min-width: 2px;
  }

  .connectors {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    overflow: visible;
  }

  .solar {
    display: grid;
    gap: 1.6rem;
    margin-top: 1.4rem;
    padding-top: 2rem;
    border-top: 1px solid var(--line);
  }

  .solar-title {
    margin: 0;
    color: var(--paper);
    font-size: 1.05rem;
  }

  .legend {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    gap: 2.2rem;
  }

  .legend > li {
    display: grid;
    grid-template-columns: 0.85rem minmax(0, 1fr);
    gap: clamp(0.85rem, 2.5vw, 1.25rem);
    align-items: start;
  }

  .swatch {
    width: 0.85rem;
    height: 0.85rem;
    margin-top: 0.55rem;
    flex: none;
  }

  .body {
    min-width: 0;
  }

  .figure {
    display: flex;
    flex-direction: row-reverse;
    justify-content: flex-end;
    align-items: center;
    gap: clamp(1rem, 3vw, 1.75rem);
  }



  .value {
    margin: 0;
    font-size: clamp(1.7rem, 4.5vw, 3.2rem);
    font-weight: 500;
    letter-spacing: -0.055em;
    line-height: 0.9;
    font-variant-numeric: tabular-nums;
    color: var(--paper);
  }

  .total .value {
    font-size: clamp(2.1rem, 7vw, 5rem);
  }

  .solar .value {
    font-size: clamp(1.5rem, 3.5vw, 2.4rem);
  }

  .value.accent {
    color: var(--accent);
  }


  .body-link {
    display: block;
    color: inherit;
    text-decoration: none;
    transition: opacity 0.15s ease;
  }

  .body-link:hover,
  .body-link:focus-visible {
    opacity: 0.75;
  }

  .label {
    margin: 0.55rem 0 0;
    color: var(--muted);
    font-family: var(--font-mono);
    font-size: 0.78rem;
    letter-spacing: 0.04em;
    white-space: pre-line;
  }
</style>
