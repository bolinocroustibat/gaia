<script lang="ts">
import { localeState } from "../i18n/locale.svelte"
import { type MessageKey, t } from "../i18n/messages"

type SwitchOption = { id: string; label: string; year: number }

/** In time order, read left to right like a timeline. */
const RELEASES: SwitchOption[] = [
	{ id: "dr1", label: "DR1", year: 2016 },
	{ id: "dr2", label: "DR2", year: 2018 },
	{ id: "dr3", label: "DR3", year: 2022 },
	{ id: "dr4", label: "DR4", year: 2026 },
]

let {
	missingHints = {},
	available,
	value,
	onchange,
}: {
	/** Replaces the "no data" tooltip of a release, to say why. */
	missingHints?: Record<string, string>
	available: string[]
	value: string
	onchange: (id: string) => void
} = $props()

const uid = $props.id()

// Tooltip opened by a tap, for touch screens without hover.
let tapped = $state<string | null>(null)

const ABOUT: Record<string, MessageKey> = {
	dr4: "releaseAboutDr4",
	dr3: "releaseAboutDr3",
	dr2: "releaseAboutDr2",
	dr1: "releaseAboutDr1",
}

function unavailableText(option: SwitchOption): string {
	return t(localeState.value, "releaseUnavailable").replace(
		"{release}",
		`Gaia ${option.label}`,
	)
}

function tooltipText(
	option: SwitchOption,
	enabled: boolean,
): string | undefined {
	if (!enabled) return missingHints[option.id] ?? unavailableText(option)
	const about = ABOUT[option.id]
	return about ? t(localeState.value, about) : undefined
}
</script>

<div class="release-switch" role="group" aria-label={t(localeState.value, "releaseSwitch")}>
  {#each RELEASES as option (option.id)}
    {@const enabled = available.includes(option.id)}
    {@const tip = tooltipText(option, enabled)}
    {@const tipId = `${uid}-${option.id}-tip`}
    <button
      type="button"
      class:active={value === option.id}
      class:tapped={tapped === option.id}
      aria-pressed={value === option.id}
      aria-disabled={enabled ? undefined : "true"}
      aria-describedby={tip ? tipId : undefined}
      onclick={() => {
        if (!enabled) {
          tapped = tapped === option.id ? null : option.id
          return
        }
        if (option.id !== value) onchange(option.id)
      }}
      onblur={() => {
        if (tapped === option.id) tapped = null
      }}
    >
      <span class="dot" aria-hidden="true"></span>
      <span class="name">{option.label}</span>
      <span class="year">{option.year}</span>
      {#if tip}
        <span class="tooltip" role="tooltip" id={tipId}>{tip}</span>
      {/if}
    </button>
  {/each}
  <!-- Not a choice: where the timeline goes next. -->
  <span class="future">
    <span class="dot" aria-hidden="true"></span>
    <span class="name">DR5</span>
    <span class="year">~2030</span>
    <span class="tooltip">{t(localeState.value, "releaseAboutDr5")}</span>
  </span>
</div>

<style>
  .release-switch {
    --step: 4rem;
    --dot: 0.7rem;
    position: relative;
    display: inline-grid;
    grid-template-columns: repeat(5, var(--step));
    margin-top: 0.9rem;
  }

  @media (max-width: 420px) {
    .release-switch {
      --step: 3.4rem;
    }
  }

  /* The timeline: solid from DR1 to DR4, dotted on to DR5. */
  .release-switch::before,
  .release-switch::after {
    content: "";
    position: absolute;
    top: calc(0.4rem + var(--dot) / 2);
    height: 0;
    border-top: 1px solid var(--line);
  }

  .release-switch::before {
    left: calc(var(--step) / 2);
    width: calc(var(--step) * 3);
  }

  .release-switch::after {
    left: calc(var(--step) * 3.5);
    width: var(--step);
    border-top-style: dashed;
  }

  button,
  .future {
    display: grid;
    justify-items: center;
    gap: 0.2rem;
    margin: 0;
    padding: 0.4rem 0 0.3rem;
    border: none;
    background: transparent;
    color: var(--muted);
    font-family: var(--font-mono);
    cursor: pointer;
    transition: color 0.15s ease;
  }

  .dot {
    position: relative;
    width: var(--dot);
    height: var(--dot);
    margin-bottom: 0.25rem;
    border: 1px solid var(--muted);
    border-radius: 50%;
    background: var(--bg);
    transition: background 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease;
  }

  .name {
    font-size: 0.74rem;
    letter-spacing: 0.02em;
  }

  .year {
    font-size: 0.66rem;
    color: color-mix(in srgb, var(--muted) 75%, transparent);
  }

  button:hover:not([aria-disabled="true"]) {
    color: var(--paper);
  }

  button:hover:not([aria-disabled="true"]) .dot {
    border-color: var(--paper);
  }

  button:focus-visible {
    outline: 1px solid var(--accent);
    outline-offset: 2px;
  }

  button.active {
    color: var(--accent);
    cursor: default;
  }

  button.active .dot {
    border-color: var(--accent);
    background: var(--accent);
    box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 25%, transparent);
  }

  button[aria-disabled="true"] {
    color: color-mix(in srgb, var(--muted) 50%, transparent);
    cursor: not-allowed;
  }

  button[aria-disabled="true"] .dot {
    border-style: dashed;
    border-color: color-mix(in srgb, var(--muted) 50%, transparent);
  }

  .future {
    color: color-mix(in srgb, var(--muted) 50%, transparent);
    cursor: default;
  }

  .future .dot {
    border-style: dashed;
    border-color: color-mix(in srgb, var(--muted) 40%, transparent);
  }

  /* Anchored to the switch's left edge so it never overflows a narrow screen. */
  .tooltip {
    position: absolute;
    top: calc(100% + 0.45rem);
    left: 0;
    z-index: 10;
    width: max-content;
    max-width: min(17rem, calc(100vw - 2.5rem));
    padding: 0.5rem 0.65rem;
    border: 1px solid var(--line);
    background: var(--bg);
    color: var(--paper);
    font-family: var(--font);
    font-size: 0.78rem;
    letter-spacing: 0;
    line-height: 1.4;
    text-align: left;
    white-space: normal;
    pointer-events: none;
    opacity: 0;
    visibility: hidden;
    transition: opacity 0.12s ease, visibility 0.12s;
  }

  button:hover .tooltip,
  button:focus-visible .tooltip,
  button.tapped .tooltip,
  .future:hover .tooltip {
    opacity: 1;
    visibility: visible;
  }
</style>
