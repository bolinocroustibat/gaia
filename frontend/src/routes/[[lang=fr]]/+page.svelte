<script lang="ts">
import LanguageSwitch from "#lib/components/LanguageSwitch.svelte"
import PageMeta from "#lib/components/PageMeta.svelte"
import ReleaseSwitch from "#lib/components/ReleaseSwitch.svelte"
import Section from "#lib/components/Section.svelte"
import SectionGroup from "#lib/components/SectionGroup.svelte"
import StoryPanel from "#lib/components/StoryPanel.svelte"
import Subsection from "#lib/components/Subsection.svelte"
import { formatDate } from "#lib/format.ts"
import { localizedDataset } from "#lib/i18n/data.ts"
import { localeState } from "#lib/i18n/locale.svelte.ts"
import { footerLinks, type MessageKey, t } from "#lib/i18n/messages.ts"
import { MISSING_HINTS, type StoryGroup, storyItems } from "#lib/sections.ts"
import type { DatasetMeta, ReleaseId } from "#lib/types.ts"
import type { PageProps } from "./$types"

const { data }: PageProps = $props()

const manifest = $derived(data.manifest)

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
function groupReleases(item: StoryGroup): ReleaseId[] {
	return [...new Set(item.children.flatMap((child) => releasesOf(child.id)))]
}

function groupRelease(item: StoryGroup): ReleaseId | undefined {
	const available = groupReleases(item)
	const chosen = selected[item.id]
	if (chosen && available.includes(chosen as ReleaseId))
		return chosen as ReleaseId
	return available.includes("dr4") ? "dr4" : available[0]
}

function groupCharts(item: StoryGroup, release: ReleaseId | undefined) {
	return item.children.flatMap((child) => {
		const list = variants.get(child.id) ?? []
		if (!list.length) return []
		const meta = release
			? list.find((dataset) => dataset.release === release)
			: list[0]
		return [{ child, meta, label: meta ?? list[0] }]
	})
}

function hintText(release: string, key: MessageKey | undefined): string {
	if (key) return t(localeState.value, key)
	return t(localeState.value, "releaseUnavailable").replace(
		"{release}",
		`Gaia ${release.toUpperCase()}`,
	)
}

function missingHints(id: string): Record<string, string> {
	return Object.fromEntries(
		Object.entries(MISSING_HINTS[id] ?? {}).flatMap(([release, key]) =>
			key ? [[release, t(localeState.value, key)]] : [],
		),
	)
}

// A section's own hint, or the one all its charts give for that release.
function groupHints(item: StoryGroup): Record<string, string> {
	const own = missingHints(item.id)
	const releases = new Set(
		item.children.flatMap((child) =>
			Object.keys(MISSING_HINTS[child.id] ?? {}),
		),
	)
	for (const release of releases) {
		if (own[release]) continue
		const keys = new Set(
			item.children.map((child) => MISSING_HINTS[child.id]?.[release]),
		)
		const [key] = keys
		if (keys.size === 1 && key) own[release] = t(localeState.value, key)
	}
	return own
}
</script>

<PageMeta locale={localeState.value} />

{#snippet releaseControls(id: string, meta: DatasetMeta)}
  {#if meta.release}
    <ReleaseSwitch
      available={releasesOf(id)}
      value={meta.release}
      missingHints={missingHints(id)}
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
      width="1584"
      height="891"
      fetchpriority="high"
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

  {#if manifest}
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
            <StoryPanel id={item.id} kind={item.kind} path={meta.path} />
          </Section>
        {/if}
      {:else}
        {@const release = groupRelease(item)}
        {@const charts = groupCharts(item, release)}
        {#if charts.length}
          {#snippet groupControls()}
            {#if release}
              <ReleaseSwitch
                available={groupReleases(item)}
                value={release}
                missingHints={groupHints(item)}
                onchange={(next) => choose(item.id, next)}
              />
            {/if}
          {/snippet}
          {#snippet chartList()}
            {#each charts as { child, meta, label } (child.id)}
              {@const copy = localizedDataset(localeState.value, label)}
              <Subsection id={child.id} title={copy.label} help={meta ? copy.helpText : ""}>
                {#if meta}
                  <StoryPanel id={child.id} kind={child.kind} path={meta.path} comparePath={meta.comparePath} />
                {:else if release}
                  <p class="missing">{hintText(release, MISSING_HINTS[child.id]?.[release])}</p>
                {/if}
              </Subsection>
            {/each}
          {/snippet}
          {#if item.helpKey}
            <Section
              id={item.id}
              title={t(localeState.value, item.titleKey)}
              help={t(localeState.value, item.helpKey)}
              icon={item.icon}
              controls={groupControls}
            >
              <div class="views">{@render chartList()}</div>
            </Section>
          {:else}
            <SectionGroup
              id={item.id}
              title={t(localeState.value, item.titleKey)}
              icon={item.icon}
              controls={groupControls}
            >
              {@render chartList()}
            </SectionGroup>
          {/if}
        {/if}
      {/if}
    {/each}

    <footer>
      <p>
        <a href={footerLinks.sourceRepo} target="_blank" rel="noopener noreferrer">
          {t(localeState.value, "footerSourceCode")}
        </a>
        <a
          href="{footerLinks.sourceRepo}/releases/tag/v{__APP_VERSION__}"
          target="_blank"
          rel="noopener noreferrer">v{__APP_VERSION__}</a
        >
        (<a
          href="{footerLinks.sourceRepo}/commit/{__APP_COMMIT__}"
          target="_blank"
          rel="noopener noreferrer">{__APP_COMMIT__}</a
        >) ·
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

  .missing {
    margin: 0;
    max-width: 28rem;
    padding: 1rem 1.1rem;
    border: 1px dashed var(--line);
    color: var(--muted);
    line-height: 1.45;
  }

  .views {
    display: grid;
    gap: clamp(3rem, 7vw, 4.5rem);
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
