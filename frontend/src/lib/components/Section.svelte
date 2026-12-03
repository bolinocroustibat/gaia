<script lang="ts">
import type { Snippet } from "svelte"
import { keepPunctuation, splitNumbers } from "../format"
import type { IconKind } from "./ObjectIcon.svelte"
import ObjectIcon from "./ObjectIcon.svelte"

let {
	id,
	title,
	icon,
	help,
	caption,
	controls,
	children,
}: {
	id: string
	title: string
	icon?: IconKind
	help: string
	caption?: string
	controls?: Snippet
	children: Snippet
} = $props()

const paragraphs = $derived(
	help
		.split(/\n\s*\n/)
		.map((part) => part.trim())
		.filter(Boolean),
)
</script>

<section aria-labelledby="section-{id}">
  <header>
    {#if icon}
      <div class="heading">
        <ObjectIcon kind={icon} width="clamp(2.6rem, 5vw, 3.6rem)" />
        <h2 id="section-{id}"><a class="anchor" href="#section-{id}">{keepPunctuation(title)}</a></h2>
      </div>
    {:else}
      <h2 id="section-{id}"><a class="anchor" href="#section-{id}">{keepPunctuation(title)}</a></h2>
    {/if}
    <div class="help">
      {#each paragraphs as paragraph}
        <p>{#each splitNumbers(keepPunctuation(paragraph)) as part}{#if part.number}<strong class="num">{part.text}</strong>{:else}{part.text}{/if}{/each}</p>
      {/each}
    </div>
    {#if caption}
      <p class="caption">{caption}</p>
    {/if}
    {@render controls?.()}
  </header>
  <div class="stage">
    {@render children()}
  </div>
</section>

<style>
  section {
    display: grid;
    gap: clamp(1.75rem, 4vw, 2.75rem);
    padding: clamp(4.5rem, 10vw, 8rem) clamp(1.25rem, 6vw, 5.5rem);
  }

  h2 {
    margin: 0 0 0.9rem;
    font-size: clamp(2rem, 4vw, 3.25rem);
    font-weight: 500;
    letter-spacing: -0.045em;
    line-height: 0.92;
  }

  .help {
    display: grid;
    gap: 0.85rem;
    max-width: 28rem;
    color: var(--muted);
    line-height: 1.45;
  }

  .help p {
    margin: 0;
  }

  .caption {
    margin: 1.25rem 0 0;
    font-family: var(--font-mono);
    font-size: 0.72rem;
    letter-spacing: 0.04em;
    color: var(--muted);
    line-height: 1.4;
  }

  .stage {
    min-width: 0;
    min-height: 8rem;
  }


  .heading {
    display: flex;
    align-items: center;
    gap: clamp(0.7rem, 2vw, 1.1rem);
    margin-bottom: 0.9rem;
  }

  .heading h2 {
    margin-bottom: 0;
  }
</style>
