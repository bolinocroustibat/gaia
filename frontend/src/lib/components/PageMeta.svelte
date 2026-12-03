<script lang="ts">
import { LOCALE_PATHS, type Locale } from "../i18n/locale.svelte"
import { t } from "../i18n/messages"

const { locale }: { locale: Locale } = $props()

const SITE_URL = "https://gaia.adriencarpentier.com"
const OG_LOCALES: Record<Locale, string> = { en: "en_US", fr: "fr_FR" }

const url = (target: Locale) => SITE_URL + LOCALE_PATHS[target]
const alternate = $derived<Locale>(locale === "en" ? "fr" : "en")
const title = $derived(t(locale, "siteTitle"))
const description = $derived(t(locale, "siteDescription"))
const imageAlt = $derived(t(locale, "siteHeroAlt"))
const image = `${SITE_URL}/og-image.jpg`
</script>

<svelte:head>
  <title>{title}</title>
  <meta name="description" content={description} />
  <link rel="canonical" href={url(locale)} />
  <link rel="alternate" hreflang="en" href={url("en")} />
  <link rel="alternate" hreflang="fr" href={url("fr")} />
  <link rel="alternate" hreflang="x-default" href={url("en")} />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Gaia" />
  <meta property="og:title" content={title} />
  <meta property="og:description" content={description} />
  <meta property="og:url" content={url(locale)} />
  <meta property="og:locale" content={OG_LOCALES[locale]} />
  <meta property="og:locale:alternate" content={OG_LOCALES[alternate]} />
  <meta property="og:image" content={image} />
  <meta property="og:image:type" content="image/jpeg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content={imageAlt} />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content={title} />
  <meta name="twitter:description" content={description} />
  <meta name="twitter:image" content={image} />
  <meta name="twitter:image:alt" content={imageAlt} />
</svelte:head>
