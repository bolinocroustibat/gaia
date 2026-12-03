<script lang="ts">
import { localeState } from "../i18n/locale.svelte"
import { type MessageKey, t } from "../i18n/messages"

/** One position of the switch. `hint` is shown on hover even when enabled. */
export type SwitchOption = { id: string; label: string; hint?: string }

const RELEASES: SwitchOption[] = [
	{ id: "dr4", label: "DR4" },
	{ id: "dr3", label: "DR3" },
	{ id: "dr2", label: "DR2" },
	{ id: "dr1", label: "DR1" },
]

let {
	label,
	options = RELEASES,
	available,
	value,
	onchange,
}: {
	/** Name read by screen readers; the release name by default. */
	label?: string
	options?: SwitchOption[]
	available: string[]
	value: string
	onchange: (id: string) => void
} = $props()

const uid = $props.id()
const caption = $derived(label ?? t(localeState.value, "releaseSwitch"))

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
	if (!enabled) return unavailableText(option)
	const about = ABOUT[option.id]
	return option.hint ?? (about ? t(localeState.value, about) : undefined)
}
</script>

<div class="release-switch" role="group" aria-label={caption}>
  <div class="options">
    {#each options as option (option.id)}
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
        <span class="tick" aria-hidden="true"></span>
        {option.label}
        {#if tip}
          <span class="tooltip" role="tooltip" id={tipId}>{tip}</span>
        {/if}
      </button>
    {/each}
  </div>
</div>

<style>
  .release-switch {
    position: relative;
    display: inline-flex;
    margin-top: 0.9rem;
  }

  .options {
    display: inline-flex;
    border: 1px solid var(--line);
  }

  button {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    margin: 0;
    padding: 0.5rem 0.85rem;
    border: none;
    background: transparent;
    color: var(--muted);
    font-family: var(--font-mono);
    font-size: 0.74rem;
    letter-spacing: 0.02em;
    cursor: pointer;
    transition:
      color 0.15s ease,
      background 0.15s ease,
      box-shadow 0.15s ease;
  }

  .tick {
    width: 0.55rem;
    height: 0.55rem;
    border: 1px solid currentColor;
    transition:
      background 0.15s ease,
      box-shadow 0.15s ease;
  }

  button:hover:not([aria-disabled="true"]):not(.active) {
    background: color-mix(in srgb, var(--paper) 5%, transparent);
    color: var(--paper);
  }

  button:hover:not([aria-disabled="true"]):not(.active) .tick {
    border-color: var(--accent);
  }

  button:focus-visible {
    outline: 1px solid var(--accent);
    outline-offset: 2px;
  }

  button.active {
    box-shadow: inset 0 0 0 1px var(--accent);
    background: color-mix(in srgb, var(--accent) 12%, transparent);
    color: var(--accent);
    cursor: default;
  }

  button.active .tick {
    background: var(--accent);
    box-shadow: 0 0 0 2px color-mix(in srgb, var(--accent) 25%, transparent);
  }

  button[aria-disabled="true"] {
    color: color-mix(in srgb, var(--muted) 50%, transparent);
    cursor: not-allowed;
  }

  button + button {
    border-left: 1px solid var(--line);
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
  button.tapped .tooltip {
    opacity: 1;
    visibility: visible;
  }
</style>
