import type {
	BlackHole,
	BlackHoleChart,
	ColumnarFile,
	ColumnarTable,
	Manifest,
	OrbitCandidate,
	OrbitPlanet,
	PanelPayload,
	SectionKind,
	TransitPlanet,
} from "./types"

const BASE = "/processed"

export async function loadJson<T>(relativePath: string): Promise<T> {
	const response = await fetch(`${BASE}/${relativePath}`)
	if (!response.ok) {
		throw new Error(`Failed to load ${relativePath} (${response.status})`)
	}
	return response.json() as Promise<T>
}

export function loadManifest(): Promise<Manifest> {
	return loadJson<Manifest>("manifest.json")
}

export async function loadColumnar(
	relativePath: string,
): Promise<ColumnarTable> {
	const file = await loadJson<ColumnarFile>(relativePath)
	const strings: Record<string, string[]> = {}
	const numbers: Record<string, Float32Array> = {}

	for (const field of file.fields) {
		const column = file.columns[field.name]
		if (!column) continue
		if (field.type === "string") {
			strings[field.name] = column.map((value) => String(value))
			continue
		}
		numbers[field.name] = Float32Array.from(column as number[])
	}

	return {
		count: file.count,
		fields: file.fields,
		strings,
		numbers,
	}
}

function finiteNumber(value: unknown): number | null {
	return typeof value === "number" && Number.isFinite(value) ? value : null
}

export async function loadOrbits(relativePath: string): Promise<OrbitPlanet[]> {
	const file = await loadJson<ColumnarFile>(relativePath)
	const names = file.columns.pl_name ?? []
	const hosts = file.columns.hostname ?? []
	const distances = file.columns.pl_orbsmax ?? []
	const periods = file.columns.pl_orbper ?? []
	const planets: OrbitPlanet[] = []
	for (let index = 0; index < names.length; index += 1) {
		const au = finiteNumber(distances[index])
		if (au === null || au <= 0) continue
		planets.push({
			name: String(names[index] ?? ""),
			host: String(hosts[index] ?? ""),
			au,
			period: finiteNumber(periods[index]),
		})
	}
	return planets
}

export async function loadCandidates(
	relativePath: string,
): Promise<OrbitCandidate[]> {
	const file = await loadJson<ColumnarFile>(relativePath)
	const ids = file.columns.source_id ?? []
	const candidates: OrbitCandidate[] = []
	for (let index = 0; index < ids.length; index += 1) {
		const au = finiteNumber(file.columns.au?.[index])
		if (au === null || au <= 0) continue
		candidates.push({
			id: String(ids[index] ?? ""),
			method: String(file.columns.method?.[index] ?? ""),
			au,
			period: finiteNumber(file.columns.period_day?.[index]),
			mass: finiteNumber(file.columns.mass_mjup?.[index]),
			radius: finiteNumber(file.columns.radius_rjup?.[index]),
		})
	}
	return candidates
}

export async function loadTransits(
	relativePath: string,
): Promise<TransitPlanet[]> {
	const file = await loadJson<ColumnarFile>(relativePath)
	const ids = file.columns.source_id ?? []
	const planets: TransitPlanet[] = []
	for (let index = 0; index < ids.length; index += 1) {
		const au = finiteNumber(file.columns.au?.[index])
		const radius = finiteNumber(file.columns.radius_rjup?.[index])
		if (au === null || au <= 0 || radius === null || radius <= 0) continue
		planets.push({
			id: String(ids[index] ?? ""),
			au,
			period: finiteNumber(file.columns.period_day?.[index]),
			radius,
		})
	}
	return planets
}

function bounds(value: unknown): [number, number] | null {
	if (!Array.isArray(value) || value.length !== 2) return null
	const [low, high] = value.map(finiteNumber)
	return low !== null && high !== null && low > 0 ? [low, high] : null
}

export async function loadBlackHoles(
	relativePath: string,
): Promise<BlackHoleChart> {
	const file = await loadJson<
		ColumnarFile & {
			axis?: { distance_ly?: unknown; mass_msun?: unknown }
			label_all?: boolean
		}
	>(relativePath)
	const ids = file.columns.source_id ?? []
	const holes: BlackHole[] = []
	for (let index = 0; index < ids.length; index += 1) {
		const distance = finiteNumber(file.columns.distance_ly?.[index])
		if (distance === null || distance <= 0) continue
		holes.push({
			id: String(ids[index] ?? ""),
			name: String(file.columns.name?.[index] ?? ""),
			status:
				file.columns.status?.[index] === "confirmed"
					? "confirmed"
					: "candidate",
			mass: finiteNumber(file.columns.mass_msun?.[index]),
			distance,
			period: finiteNumber(file.columns.period_day?.[index]),
		})
	}
	const distance = bounds(file.axis?.distance_ly)
	const mass = bounds(file.axis?.mass_msun)
	return {
		blackHoles: holes,
		axis: distance && mass ? { distance, mass } : null,
		labelAll: file.label_all === true,
	}
}

export async function loadPanel(
	kind: SectionKind,
	relativePath: string,
	comparePath?: string,
): Promise<PanelPayload> {
	if (kind === "kpi" || kind === "funnel") {
		return { kind, summary: await loadJson(relativePath) }
	}
	if (kind === "hr") {
		return { kind, bins: await loadJson(relativePath) }
	}
	if (kind === "orbits") {
		const [planets, candidates] = await Promise.all([
			loadOrbits(relativePath),
			comparePath ? loadCandidates(comparePath) : Promise.resolve([]),
		])
		return { kind, planets, extent: candidates.map((planet) => planet.au) }
	}
	if (kind === "galaxy-distances") {
		return { kind, bins: await loadJson(relativePath) }
	}
	if (kind === "binary-periods" || kind === "planet-periods") {
		return { kind, bins: await loadJson(relativePath) }
	}
	if (kind === "planet-distances") {
		const [candidates, planets] = await Promise.all([
			loadCandidates(relativePath),
			comparePath ? loadOrbits(comparePath) : Promise.resolve([]),
		])
		return { kind, planets, candidates }
	}
	if (kind === "euclid-overlap" || kind === "euclid-recovery") {
		return { kind, summary: await loadJson(relativePath) }
	}
	if (kind === "black-holes") {
		return { kind, chart: await loadBlackHoles(relativePath) }
	}
	if (kind === "transit-sizes") {
		return { kind, planets: await loadTransits(relativePath) }
	}
	return { kind, table: await loadColumnar(relativePath) }
}
