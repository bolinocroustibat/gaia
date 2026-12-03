<script lang="ts">
export type IconKind =
	| "galaxy"
	| "qso"
	| "binary"
	| "star"
	| "exoplanet"
	| "blackhole"
	| "milkyway"
	| "asteroid"
	| "comet"

const COLORS: Record<IconKind, string> = {
	galaxy: "var(--kpi-galaxy)",
	qso: "var(--kpi-qso)",
	binary: "var(--kpi-binary)",
	star: "var(--kpi-other)",
	exoplanet: "var(--muted)",
	blackhole: "var(--muted)",
	milkyway: "var(--accent)",
	asteroid: "var(--muted)",
	comet: "var(--muted)",
}

let { kind, width }: { kind: IconKind; width: string } = $props()
</script>

<svg
  class="icon"
  viewBox="0 0 96 64"
  aria-hidden="true"
  style:width
  style:color={COLORS[kind]}
>
  {#if kind === "galaxy"}
    <ellipse cx="48" cy="32" rx="34" ry="16" fill="currentColor" opacity="0.12" transform="rotate(-28 48 32)" />
    <path d="M50 30c10-8 22-8 30-2 6 5 8 12 4 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" />
    <path d="M46 34C36 42 24 42 16 36c-6-5-8-12-4-16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" />
    <ellipse cx="48" cy="32" rx="6.5" ry="4" fill="currentColor" transform="rotate(-28 48 32)" />
    <circle cx="78" cy="22" r="1" fill="currentColor" />
    <circle cx="18" cy="44" r="1" fill="currentColor" />
    <circle cx="72" cy="46" r="0.8" fill="currentColor" opacity="0.65" />
  {:else if kind === "qso"}
    <circle cx="48" cy="32" r="22" fill="currentColor" opacity="0.08" />
    <circle cx="48" cy="32" r="7" fill="currentColor" />
    <path d="M48 32 L8 20 M48 32 L88 20 M48 32 L8 44 M48 32 L88 44" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" opacity="0.55" />
  {:else if kind === "binary"}
    <ellipse cx="48" cy="34" rx="32" ry="15" fill="none" stroke="currentColor" stroke-width="1.2" opacity="0.45" transform="rotate(-18 48 34)" />
    <circle cx="34" cy="38" r="10" class="paper" />
    <circle cx="64" cy="28" r="6" fill="currentColor" />
  {:else if kind === "star"}
    <circle cx="48" cy="32" r="16" fill="currentColor" opacity="0.1" />
    <circle cx="48" cy="32" r="9" fill="currentColor" />
    <path
    d="M48 10 V18 M48 46 V54 M26 32 H34 M62 32 H70 M32 16 L37 21 M59 43 L64 48 M64 16 L59 21 M32 48 L37 43"
    fill="none"
    stroke="currentColor"
    stroke-width="1.6"
    stroke-linecap="round"
    opacity="0.7"
    />
    <circle cx="78" cy="18" r="1.1" fill="currentColor" opacity="0.55" />
    <circle cx="16" cy="46" r="0.9" fill="currentColor" opacity="0.45" />
    <circle cx="82" cy="42" r="0.8" fill="currentColor" opacity="0.4" />
  {:else if kind === "exoplanet"}
    <ellipse cx="48" cy="32" rx="34" ry="12" fill="none" stroke="currentColor" stroke-width="1.2" opacity="0.45" />
    <circle cx="48" cy="32" r="9" fill="currentColor" opacity="0.85" />
    <circle cx="80" cy="27" r="3.2" class="paper" />
  {:else if kind === "blackhole"}
    <ellipse cx="48" cy="32" rx="34" ry="12" fill="none" stroke="currentColor" stroke-width="1.2" opacity="0.45" />
    <circle cx="48" cy="32" r="11" fill="currentColor" opacity="0.18" />
    <circle cx="48" cy="32" r="8" fill="var(--bg)" stroke="currentColor" stroke-width="1.4" />
    <circle cx="16" cy="36" r="3.6" class="paper" />
  {:else if kind === "milkyway"}
    <ellipse cx="48" cy="32" rx="40" ry="7" fill="currentColor" opacity="0.18" />
    <ellipse cx="48" cy="32" rx="28" ry="3.2" fill="currentColor" opacity="0.45" />
    <ellipse cx="48" cy="32" rx="9" ry="6" fill="currentColor" />
    <circle cx="70" cy="31" r="2.6" class="paper" />
  {:else if kind === "asteroid"}
    <ellipse cx="48" cy="32" rx="40" ry="14" fill="none" stroke="currentColor" stroke-width="1.2" opacity="0.45" />
    <circle cx="48" cy="32" r="6" fill="currentColor" opacity="0.85" />
    <path d="M76 22 l5 -2 4 3 -1 5 -5 2 -4 -3 z" class="paper" />
    <circle cx="18" cy="40" r="1.6" class="paper" />
    <circle cx="30" cy="20" r="1.2" class="paper" />
  {:else if kind === "comet"}
    <path d="M70 18 L16 44 M70 18 L22 52 M70 18 L12 36" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" opacity="0.5" />
    <circle cx="70" cy="18" r="8" fill="currentColor" opacity="0.18" />
    <circle cx="70" cy="18" r="4.2" class="paper" />
  {/if}
</svg>

<style>
  .icon {
    height: auto;
    flex: none;
    overflow: visible;
  }

  .icon :global(.paper) {
    fill: var(--paper);
  }
</style>
