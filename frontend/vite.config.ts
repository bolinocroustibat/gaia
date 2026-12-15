import { execSync } from "node:child_process"
import { createReadStream, existsSync, statSync } from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"
import adapter from "@sveltejs/adapter-static"
import { sveltekit } from "@sveltejs/kit/vite"
import { type Connect, defineConfig, type Plugin } from "vite"

const root = path.dirname(fileURLToPath(import.meta.url))
const processedSource = path.resolve(root, "../data/processed")
function latestTag(): string {
	try {
		return execSync("git describe --tags --abbrev=0", {
			encoding: "utf8",
			stdio: ["ignore", "pipe", "ignore"],
		})
			.trim()
			.replace(/^v/, "")
	} catch {
		return "0.0.0"
	}
}
const version = latestTag()
const commit = execSync("git rev-parse --short=8 HEAD", {
	encoding: "utf8",
}).trim()

/** Serves data/processed at /processed, in dev and in vite preview. */
const serveProcessed: Connect.NextHandleFunction = (req, res, next) => {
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
}

function processedData(): Plugin {
	return {
		name: "gaia-processed-data",
		configureServer(server) {
			server.middlewares.use("/processed", serveProcessed)
		},
		configurePreviewServer(server) {
			server.middlewares.use("/processed", serveProcessed)
		},
	}
}

export default defineConfig({
	define: {
		__APP_VERSION__: JSON.stringify(version),
		__APP_COMMIT__: JSON.stringify(commit),
	},
	plugins: [sveltekit({ adapter: adapter() }), processedData()],
})
