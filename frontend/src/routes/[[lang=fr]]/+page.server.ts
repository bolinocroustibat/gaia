import type { Manifest } from "#lib/types.ts"
import manifest from "../../../../data/processed/manifest.json"
import type { PageServerLoad } from "./$types"

// Runs at build time only: the page is prerendered, so section titles and
// texts are in its HTML. Chart data still loads from /processed in the page.
export const load: PageServerLoad = () => ({ manifest: manifest as Manifest })
