<script lang="ts">
import type { Snippet } from "svelte"
import { keepPunctuation } from "../format"
import type { IconKind } from "./ObjectIcon.svelte"
import ObjectIcon from "./ObjectIcon.svelte"

let {
	id,
	title,
	icon,
	controls,
	children,
}: {
	id: string
	title: string
	icon?: IconKind
	controls?: Snippet
	children: Snippet
} = $props()
</script>

<section aria-labelledby="section-{id}" class="group">
  <header>
    {#if icon}
      <div class="heading">
        <ObjectIcon kind={icon} width="clamp(2.6rem, 5vw, 3.6rem)" />
        <h2 id="section-{id}"><a class="anchor" href="#section-{id}">{keepPunctuation(title)}</a></h2>
      </div>
    {:else}
      <h2 id="section-{id}"><a class="anchor" href="#section-{id}">{keepPunctuation(title)}</a></h2>
    {/if}
    {@render controls?.()}
  </header>
  <div class="subsections">
    {@render children()}
  </div>
</section>

<style>
  .group {
    display: grid;
    gap: clamp(2rem, 5vw, 3.25rem);
    padding: clamp(4.5rem, 10vw, 8rem) clamp(1.25rem, 6vw, 5.5rem);
  }

  h2 {
    margin: 0;
    font-size: clamp(2rem, 4vw, 3.25rem);
    font-weight: 500;
    letter-spacing: -0.045em;
    line-height: 0.92;
  }

  .subsections {
    display: grid;
    gap: clamp(2.75rem, 6vw, 4.5rem);
  }

  header {
    display: grid;
    gap: 1.25rem;
  }

  .heading {
    display: flex;
    align-items: center;
    gap: clamp(0.7rem, 2vw, 1.1rem);
  }

  .heading h2 {
    margin-bottom: 0;
  }
</style>
