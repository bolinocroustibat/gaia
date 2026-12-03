import { execSync } from "node:child_process"
import {
	cpSync,
	createReadStream,
	existsSync,
	mkdirSync,
	readFileSync,
	statSync,
	writeFileSync,
} from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"
import { svelte } from "@sveltejs/vite-plugin-svelte"
import { defineConfig, type Plugin } from "vite"
import type { Locale } from "./src/lib/i18n/locale.svelte"
import { t } from "./src/lib/i18n/messages"

const root = path.dirname(fileURLToPath(import.meta.url))
const processedSource = path.resolve(root, "../data/processed")
const pkg = JSON.parse(
	readFileSync(new URL("./package.json", import.meta.url), "utf8"),
) as {
	version: string
}
const commit = execSync("git rev-parse --short=8 HEAD", {
	encoding: "utf8",
}).trim()

function processedData(): Plugin {
	let outDir = path.resolve(root, "dist")

	return {
		name: "gaia-processed-data",
		configResolved(config) {
			outDir = path.resolve(config.root, config.build.outDir)
		},
		configureServer(server) {
			server.middlewares.use("/processed", (req, res, next) => {
				let relativePath = ""
				try {
					relativePath = decodeURIComponent(
						(req.url ?? "/").split("?")[0] ?? "/",
					).replace(/^\/+/, "")
				} catch {
					next()
					return
				}
				if (relativePath.includes("\0")) {
					next()
					return
				}
				const file = path.resolve(processedSource, relativePath)
				const relative = path.relative(processedSource, file)
				if (relative.startsWith("..") || path.isAbsolute(relative)) {
					next()
					return
				}
				if (!existsSync(file) || !statSync(file).isFile()) {
					next()
					return
				}
				res.setHeader("Content-Type", "application/json; charset=utf-8")
				res.setHeader("Cache-Control", "no-cache")
				createReadStream(file).pipe(res)
			})
		},
		closeBundle() {
			cpSync(processedSource, path.join(outDir, "processed"), {
				recursive: true,
			})
		},
	}
}

const SITE_URL = "https://gaia.adriencarpentier.com"
const LOCALE_PATHS: Record<Locale, string> = { en: "/", fr: "/fr/" }
const OG_LOCALES: Record<Locale, string> = { en: "en_US", fr: "fr_FR" }

function escapeAttribute(text: string): string {
	return text
		.replaceAll("&", "&amp;")
		.replaceAll('"', "&quot;")
		.replaceAll("<", "&lt;")
}

/** Fills the placeholders of index.html with one language's title and meta. */
function fillPage(html: string, locale: Locale): string {
	const other: Locale = locale === "en" ? "fr" : "en"
	const values: Record<string, string> = {
		__TITLE__: t(locale, "siteTitle"),
		__DESCRIPTION__: t(locale, "siteDescription"),
		__IMAGE_ALT__: t(locale, "siteHeroAlt"),
		__URL__: SITE_URL + LOCALE_PATHS[locale],
		__URL_EN__: SITE_URL + LOCALE_PATHS.en,
		__URL_FR__: SITE_URL + LOCALE_PATHS.fr,
		__OG_LOCALE__: OG_LOCALES[locale],
		__OG_LOCALE_ALTERNATE__: OG_LOCALES[other],
		__SITE_URL__: SITE_URL,
	}
	return html
		.replace('<html lang="en">', `<html lang="${locale}">`)
		.replace(/__[A-Z_]+__/g, (token) =>
			token in values ? escapeAttribute(values[token]) : token,
		)
}

/**
 * One HTML page per language, so link previews and search engines, which do
 * not run the app, read the right title and description: English at /, French
 * at /fr/.
 */
function localizedPages(): Plugin {
	let outDir = path.resolve(root, "dist")
	return {
		name: "gaia-localized-pages",
		configResolved(config) {
			outDir = path.resolve(config.root, config.build.outDir)
		},
		transformIndexHtml: {
			order: "post",
			handler(html, context) {
				if (context.bundle) return html
				const french = (context.originalUrl ?? context.path).startsWith("/fr")
				return fillPage(html, french ? "fr" : "en")
			},
		},
		closeBundle() {
			const page = path.join(outDir, "index.html")
			if (!existsSync(page)) return
			const template = readFileSync(page, "utf8")
			mkdirSync(path.join(outDir, "fr"), { recursive: true })
			writeFileSync(
				path.join(outDir, "fr", "index.html"),
				fillPage(template, "fr"),
			)
			writeFileSync(page, fillPage(template, "en"))
		},
	}
}

export default defineConfig({
	define: {
		__APP_VERSION__: JSON.stringify(pkg.version),
		__APP_COMMIT__: JSON.stringify(commit),
	},
	plugins: [svelte(), processedData(), localizedPages()],
})
