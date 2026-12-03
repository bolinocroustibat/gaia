<script lang="ts">
import LanguageSwitch from "./lib/components/LanguageSwitch.svelte"
import ReleaseSwitch from "./lib/components/ReleaseSwitch.svelte"
import Section from "./lib/components/Section.svelte"
import SectionGroup from "./lib/components/SectionGroup.svelte"
import StoryPanel from "./lib/components/StoryPanel.svelte"
import Subsection from "./lib/components/Subsection.svelte"
import { formatDate } from "./lib/format"
import { localizedDataset } from "./lib/i18n/data"
import { localeState } from "./lib/i18n/locale.svelte"
import { footerLinks, t } from "./lib/i18n/messages"
import { loadManifest } from "./lib/load"
import { type StoryCompare, storyItems } from "./lib/sections"
import type { DatasetMeta, Manifest, ReleaseId } from "./lib/types"

let manifest = $state.raw<Manifest | null>(null)
let failed = $state(false)

$effect(() => {
	let cancelled = false
	loadManifest()
		.then((value) => {
			if (!cancelled) manifest = value
		})
		.catch(() => {
			if (!cancelled) failed = true
		})
	return () => {
		cancelled = true
	}
})

// One manifest entry per (dataset, release); non-Gaia datasets have no release.
const variants = $derived.by(() => {
	const byId = new Map<string, DatasetMeta[]>()
	for (const dataset of manifest?.datasets ?? []) {
		const list = byId.get(dataset.id) ?? []
		list.push(dataset)
		byId.set(dataset.id, list)
	}
	return byId
})

let selected = $state<Record<string, string>>({})

function releasesOf(id: string): ReleaseId[] {
	return (variants.get(id) ?? []).flatMap((dataset) =>
		dataset.release ? [dataset.release] : [],
	)
}

function pick(id: string): DatasetMeta | undefined {
	const list = variants.get(id) ?? []
	return (
		list.find((dataset) => dataset.release === selected[id]) ??
		list.find((dataset) => dataset.release === "dr4") ??
		list.find((dataset) => dataset.release === "dr3") ??
		list[0]
	)
}

function choose(id: string, release: string): void {
	selected = { ...selected, [id]: release }
}

// Section-wide switch: a release is available once one of its charts is.
function compareReleases(item: StoryCompare): ReleaseId[] {
	return [...new Set(item.children.flatMap((child) => releasesOf(child.id)))]
}

function compareRelease(item: StoryCompare): string {
	const available = compareReleases(item)
	const chosen = selected[item.id]
	if (chosen && available.includes(chosen as ReleaseId)) return chosen
	return available.includes("dr4") ? "dr4" : (available[0] ?? "dr4")
}

function missingHints(item: StoryCompare): Record<string, string> {
	return Object.fromEntries(
		Object.entries(item.missingHints ?? {}).map(([release, key]) => [
			release,
			t(localeState.value, key),
		]),
	)
}

$effect(() => {
	document.title = t(localeState.value, "siteTitle")
})
</script>

{#snippet releaseControls(id: string, meta: DatasetMeta)}
  {#if meta.release}
    <ReleaseSwitch
      available={releasesOf(id)}
      value={meta.release}
      onchange={(release) => choose(id, release)}
    />
  {/if}
{/snippet}

<LanguageSwitch />

<main>
  <header class="mast">
    <img
      class="mast-art"
      src="/mission-gaia.webp"
      alt={t(localeState.value, "siteHeroAlt")}
    />
    <div class="mast-copy">
      <h1>{t(localeState.value, "siteTitle")}</h1>
      <div class="lede">
        <p>{t(localeState.value, "siteIntro1")}</p>
        <p>{t(localeState.value, "siteIntro2")}</p>
      </div>
    </div>
  </header>

  {#if failed}
    <p class="pending">{t(localeState.value, "catalogLoadFailed")}</p>
  {:else if manifest}
    {#each storyItems as item (item.id)}
      {#if item.type === "panel"}
        {@const meta = pick(item.id)}
        {#if meta}
          {@const copy = localizedDataset(localeState.value, meta)}
          <Section
            id={item.id}
            title={item.titleKey ? t(localeState.value, item.titleKey) : copy.label}
            help={copy.helpText}
            caption={item.caption}
            icon={item.icon}
          >
            {#snippet controls()}
              {@render releaseControls(item.id, meta)}
            {/snippet}
            <StoryPanel kind={item.kind} path={meta.path} />
          </Section>
        {/if}
      {:else if item.type === "compare"}
        {@const release = compareRelease(item)}
        {@const reference = pick(item.reference.id)}
        {@const children = item.children.flatMap((child) => {
          const meta = (variants.get(child.id) ?? []).find(
            (dataset) => dataset.release === release,
          )
          return meta ? [{ child, meta }] : []
        })}
        {#if children.length}
          <Section
            id={item.id}
            title={t(localeState.value, item.titleKey)}
            help={t(localeState.value, item.helpKey)}
            icon={item.icon}
          >
            {#snippet controls()}
              <ReleaseSwitch
                available={compareReleases(item)}
                value={release}
                missingHints={missingHints(item)}
                onchange={(next) => choose(item.id, next)}
              />
            {/snippet}
            <div class="views">
              {#each children as { child, meta } (child.id)}
                {@const copy = localizedDataset(localeState.value, meta)}
                <Subsection id={child.id} title={copy.label} help={copy.helpText}>
                  {#if reference && meta.comparePath}
                    <div class="stacked">
                      <p class="stack-caption">
                        {localizedDataset(localeState.value, reference).label}
                      </p>
                      <StoryPanel
                        kind={item.reference.kind}
                        path={reference.path}
                        comparePath={meta.path}
                      />
                      <p class="stack-caption second">
                        {t(localeState.value, "exoplanetsGaiaCaption").replace(
                          "{release}",
                          release.toUpperCase(),
                        )}
                      </p>
                      <StoryPanel
                        kind={child.kind}
                        path={meta.path}
                        comparePath={meta.comparePath}
                      />
                    </div>
                  {:else}
                    <StoryPanel
                      kind={child.kind}
                      path={meta.path}
                      comparePath={meta.comparePath}
                    />
                  {/if}
                </Subsection>
              {/each}
            </div>
          </Section>
        {/if}
      {:else}
        {@const children = item.children.filter((child) => variants.has(child.id))}
        {#if children.length}
          <SectionGroup
            id={item.id}
            title={t(localeState.value, item.titleKey)}
            icon={item.icon}
          >
            {#each children as child (child.id)}
              {@const meta = pick(child.id)}
              {#if meta}
                {@const copy = localizedDataset(localeState.value, meta)}
                <Subsection id={child.id} title={copy.label} help={copy.helpText}>
                  {#snippet controls()}
                    {@render releaseControls(child.id, meta)}
                  {/snippet}
                  <StoryPanel kind={child.kind} path={meta.path} />
                </Subsection>
              {/if}
            {/each}
          </SectionGroup>
        {/if}
      {/if}
    {/each}

    <footer>
      <p>
        <a href={footerLinks.sourceRepo} target="_blank" rel="noopener noreferrer">
          {t(localeState.value, "footerSourceCode")}
        </a>
        v{__APP_VERSION__} ({__APP_COMMIT__}) ·
        <a href={footerLinks.author} target="_blank" rel="noopener noreferrer">
          {t(localeState.value, "footerByBolino")}
        </a>
        · {t(localeState.value, "footerExported")}
        {formatDate(manifest.generated_at, localeState.value)}
      </p>
      <p>
        <a href={footerLinks.gaiaArchive} target="_blank" rel="noopener noreferrer">
          {t(localeState.value, "footerGaiaCatalog")}
        </a>
        · {manifest.credit}
        · <a href={manifest.license.url}>{manifest.license.id}</a>
      </p>
    </footer>
  {:else}
    <p class="pending" aria-hidden="true">…</p>
  {/if}
</main>

<style>
  main {
    min-height: 100vh;
  }

  .mast {
    position: relative;
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    overflow: hidden;
    padding: clamp(4rem, 12vw, 8rem) clamp(1.25rem, 6vw, 5.5rem) clamp(3rem, 8vw, 5rem);
  }

  .mast-art {
    position: absolute;
    top: 3.25rem;
    right: -1rem;
    z-index: 0;
    display: block;
    width: min(70vw, 20rem);
    height: auto;
    pointer-events: none;
    user-select: none;
    mix-blend-mode: lighten;
    mask-image:
      linear-gradient(to right, transparent, #000 18%, #000 84%, transparent),
      linear-gradient(to bottom, transparent, #000 32%, #000 70%, transparent);
    mask-composite: intersect;
    -webkit-mask-image:
      linear-gradient(to right, transparent, #000 18%, #000 84%, transparent),
      linear-gradient(to bottom, transparent, #000 32%, #000 70%, transparent);
    -webkit-mask-composite: source-in;
  }

  .mast-copy {
    position: relative;
    z-index: 1;
  }

  @media (min-width: 900px) {
    .mast {
      grid-template-columns: minmax(22rem, 1fr) minmax(20rem, 40vw);
      align-items: center;
      column-gap: 0.75rem;
    }

    .mast-art {
      position: relative;
      top: auto;
      right: auto;
      width: 100%;
      max-width: 38rem;
      justify-self: end;
      grid-column: 2;
      grid-row: 1;
    }

    .mast-copy {
      grid-column: 1;
      grid-row: 1;
    }
  }

  h1 {
    margin: 0 0 1.25rem;
    max-width: 18em;
    font-size: clamp(2.1rem, 5.5vw, 3.6rem);
    font-weight: 500;
    letter-spacing: -0.045em;
    line-height: 1.02;
  }

  .lede {
    display: grid;
    gap: 1.1rem;
    max-width: 34rem;
    color: var(--paper);
    font-size: clamp(1.08rem, 1.5vw, 1.18rem);
    line-height: 1.44;
  }

  .lede p {
    margin: 0;
  }

  .pending {
    margin: 0;
    padding: 0 clamp(1.25rem, 6vw, 5.5rem) 4rem;
    color: var(--muted);
    font-family: var(--font-mono);
    letter-spacing: 0.02em;
  }

  .views {
    display: grid;
    gap: clamp(3rem, 7vw, 4.5rem);
  }

  .stacked {
    display: grid;
    gap: 0.4rem;
  }

  .stack-caption {
    margin: 0;
    color: var(--muted);
    font-size: 0.85rem;
  }

  .stack-caption.second {
    margin-top: 0.6rem;
  }

  footer {
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
    padding: 1.4rem clamp(1.25rem, 6vw, 5.5rem) 2.4rem;
    border-top: 1px solid var(--line);
    color: var(--muted);
    font-family: var(--font-mono);
    font-size: 0.72rem;
    letter-spacing: 0.02em;
  }

  footer p {
    margin: 0;
  }

  footer a {
    color: var(--accent);
    text-decoration: none;
    white-space: nowrap;
  }
</style>
