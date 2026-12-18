export type DatasetFormat = "summary" | "binned2d" | "columnar"

export type ReleaseId = "dr1" | "dr2" | "dr3" | "dr4"

export type DatasetMeta = {
	id: string
	release?: ReleaseId
	/** A second file the chart compares against, such as the NASA orbits. */
	comparePath?: string
	path: string
	tier: string
	format: DatasetFormat | string
	label: string
	helpText: string
	sourceNote?: string
	credit?: string
	count?: number
	tooltipFields?: string[]
}

export type Manifest = {
	schemaVersion: number
	release: string
	generated_at: string
	license: { id: string; url: string }
	credit: string
	source_id_type: string
	datasets: DatasetMeta[]
}

export type CountRow = {
	id?: string
	object_type?: string
	label: string
	count: number
}

export type SummaryFile = {
	release: string
	generated_at: string
	credit: string
	license: { id: string; url: string }
	rows?: CountRow[]
	bar_rows?: CountRow[]
	steps?: CountRow[]
}

export type BinnedAxis = {
	id: string
	label: string
	unit: string
	edges: number[]
}

export type Binned2d = {
	x: BinnedAxis
	y: BinnedAxis
	counts: number[][]
}

export type OrbitColumns = {
	a: number[]
	e: number[]
	m: number[]
	px: number[]
	py: number[]
	qx: number[]
	qy: number[]
}

export type AsteroidOrbits = {
	date: string
	extent_au: number
	planets: OrbitColumns & { id: string[] }
	columns: OrbitColumns
	shown: number
	asteroids: number
}

export type AsteroidTypes = {
	x: { id: string; unit: string; edges: number[] }
	series: { id: string; counts: number[] }[]
	families?: { name: string; members: number; from_au: number; to_au: number }[]
	asteroids: number
}

export type ColumnField = {
	name: string
	type: "string" | "number"
	unit?: string
}

export type ColumnarFile = {
	schemaVersion: number
	dataset: string
	count: number
	fields: ColumnField[]
	columns: Record<string, string[] | number[]>
}

export type ColumnarTable = {
	count: number
	fields: ColumnField[]
	strings: Record<string, string[]>
	numbers: Record<string, Float32Array>
}

export type OrbitPlanet = {
	name: string
	host: string
	au: number
	period: number | null
}

/** One Gaia DR4 planet candidate placed by its distance to its star. */
export type OrbitCandidate = {
	id: string
	method: string
	au: number
	period: number | null
	mass: number | null
	radius: number | null
}

export type BlackHole = {
	id: string
	name: string
	status: "confirmed" | "candidate"
	mass: number | null
	distance: number
	period: number | null
}

export type BlackHoleChart = {
	blackHoles: BlackHole[]
	axis: { distance: [number, number]; mass: [number, number] } | null
	labelAll: boolean
}

/** One transiting Gaia DR4 candidate with an estimated radius. */
export type TransitPlanet = {
	id: string
	au: number
	period: number | null
	radius: number
}

export type DistanceHistogram = {
	cosmology: string
	distance_kind: string
	z: { id: string; edges: number[] }
	distance: { id: string; unit: string; edges: number[] }
	counts: number[]
}

export type PeriodSeries = {
	id: string
	counts: number[]
}

export type PeriodHistogram = {
	period: { id: string; unit: string; edges: number[] }
	series: PeriodSeries[]
	solutions: number
	sources?: number
}

export type CrossmatchCategory =
	"gaia_only" | "both_sure" | "both_uncertain" | "euclid_only"

export type CrossmatchObjectType = "star" | "galaxy" | "qso" | "other"

export type CrossmatchRow = {
	id: CrossmatchObjectType
	counts: Partial<Record<CrossmatchCategory, number>>
}

/** Euclid DR1 × Gaia DR3 on the sample fields both telescopes observed. */
export type CrossmatchSummary = {
	release: string
	generated_at: string
	area_deg2: number
	field_radius_deg: number
	fields: { ra: number; dec: number; b: number }[]
	/** Every object, typed by Euclid when Euclid sees it. */
	rows: CrossmatchRow[]
	/** Gaia sources only, typed by Gaia. */
	gaia_rows: CrossmatchRow[]
	uncertain_reasons: Record<string, number>
}

export type SectionKind =
	| "kpi"
	| "hr"
	| "galaxy-3d"
	| "galaxy-map"
	| "funnel"
	| "orbits"
	| "galaxy-distances"
	| "binary-periods"
	| "planet-distances"
	| "planet-periods"
	| "transit-sizes"
	| "black-holes"
	| "euclid-overlap"
	| "euclid-recovery"
	| "asteroid-orbits"
	| "asteroid-types"

export type PanelPayload =
	| { kind: "kpi" | "funnel"; summary: SummaryFile }
	| { kind: "hr"; bins: Binned2d }
	| { kind: "asteroid-orbits"; orbits: AsteroidOrbits }
	| { kind: "asteroid-types"; bins: AsteroidTypes }
	| { kind: "galaxy-3d" | "galaxy-map"; table: ColumnarTable }
	| { kind: "orbits"; planets: OrbitPlanet[] }
	| { kind: "galaxy-distances"; bins: DistanceHistogram }
	| { kind: "binary-periods"; bins: PeriodHistogram }
	| {
			kind: "planet-distances"
			planets: OrbitPlanet[]
			candidates: OrbitCandidate[]
	  }
	| { kind: "planet-periods"; bins: PeriodHistogram }
	| { kind: "transit-sizes"; planets: TransitPlanet[] }
	| { kind: "black-holes"; chart: BlackHoleChart }
	| {
			kind: "euclid-overlap" | "euclid-recovery"
			summary: CrossmatchSummary
	  }
