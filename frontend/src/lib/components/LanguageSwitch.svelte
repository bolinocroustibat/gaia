<script lang="ts">
import {
	LOCALE_PATHS,
	type Locale,
	localeState,
	saveLocale,
} from "../i18n/locale.svelte"
import { t } from "../i18n/messages"

const options: { value: Locale; labelKey: "langFr" | "langEn" }[] = [
	{ value: "en", labelKey: "langEn" },
	{ value: "fr", labelKey: "langFr" },
]
</script>

<nav class="lang-switch" aria-label={t(localeState.value, "langSwitch")}>
  {#each options as option (option.value)}
    <a
      href={LOCALE_PATHS[option.value]}
      hreflang={option.value}
      data-sveltekit-noscroll
      class:active={localeState.value === option.value}
      aria-current={localeState.value === option.value ? "true" : undefined}
      onclick={() => saveLocale(option.value)}
    >
      {option.value.toUpperCase()}
      <span class="visually-hidden">{t(localeState.value, option.labelKey)}</span>
    </a>
  {/each}
</nav>

<style>
  .lang-switch {
    position: fixed;
    top: clamp(1rem, 3vw, 1.35rem);
    right: clamp(1.25rem, 6vw, 5.5rem);
    z-index: 20;
    display: flex;
    gap: 0;
    border: 1px solid var(--line);
    background: color-mix(in srgb, var(--bg) 88%, transparent);
    backdrop-filter: blur(8px);
  }

  a {
    margin: 0;
    padding: 0.45rem 0.65rem;
    border: none;
    background: transparent;
    color: var(--muted);
    font-family: var(--font-mono);
    font-size: 0.72rem;
    letter-spacing: 0.02em;
    text-decoration: none;
    cursor: pointer;
    transition: color 0.15s ease, background 0.15s ease;
  }

  a:hover {
    color: var(--paper);
  }

  a.active {
    background: var(--line);
    color: var(--accent);
  }

  a + a {
    border-left: 1px solid var(--line);
  }

  .visually-hidden {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
  }
</style>
