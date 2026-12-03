import { readFileSync } from "node:fs"
import path from "node:path"
import type { Manifest } from "#lib/types.ts"
import type { PageServerLoad } from "./$types"

// Runs at build time only: the page is prerendered, so section titles and
// texts are in its HTML. Chart data still loads from /processed in the page.
export const load: PageServerLoad = () => {
	const file = path.resolve("../data/processed/manifest.json")
	return { manifest: JSON.parse(readFileSync(file, "utf8")) as Manifest }
}
