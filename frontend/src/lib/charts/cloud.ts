import * as THREE from "three"
import { OrbitControls } from "three/addons/controls/OrbitControls.js"
import { type Rgb, rampRgb } from "../theme"
import type { ColumnarTable } from "../types"

export type CloudHover = {
	index: number
	x: number
	y: number
}

export type CloudView = {
	axes: [string, string, string]
	/** Where the marker sits, in the units of the axes. */
	observer: [number, number, number]
	/** One scale for every release, so switching releases does not zoom. */
	span: number
	/** Camera offset from the observer, in spans. */
	camera: [number, number, number]
	color: string
	/** Brighter points for smaller values, as with magnitudes. */
	brightLow: boolean
	/** Ramp position of the dimmest point, from 0 (background) to 1. */
	shadeFloor: number
	/** Two colours to blend instead of the site ramp, low value first. */
	palette?: [Rgb, Rgb]
	/** Draw points from the highest value to the lowest, so low values stay on top. */
	lowOnTop: boolean
	/** Colour by rank, so the colours spread evenly however the values bunch up. */
	shadeByRank: boolean
	pointSize: number
	opacity: number
	/** Step back on a portrait screen so the whole cloud fits its width. */
	fitWidth: boolean
}

/** Sun in the galactocentric frame used for x_gc, y_gc, z_gc.
 * Matches DEFAULT_GALACTOCENTRIC_FRAME: 8.3 kpc from the Galactic center, 20.8 pc above the plane.
 * Earth and Gaia coincide with the Sun at kiloparsec scale.
 * The span is the bulk of the DR4 sample, the widest.
 */
export const MILKY_WAY_VIEW: CloudView = {
	axes: ["x_gc", "y_gc", "z_gc"],
	observer: [-8.3, 0, 0.0208],
	span: 7.4,
	camera: [0.262, -1.659, 0],
	color: "phot_g_mean_mag",
	brightLow: true,
	shadeFloor: 0.28,
	lowOnTop: false,
	shadeByRank: false,
	pointSize: 0.004,
	opacity: 0.92,
	fitWidth: false,
}

/** The Milky Way at the origin; the span is about the 99th percentile of DR4 distances. */
export const GALAXY_MAP_VIEW: CloudView = {
	axes: ["x_mpc", "y_mpc", "z_mpc"],
	observer: [0, 0, 0],
	span: 1800,
	camera: [0.8, -2.9, 0.65],
	color: "redshift",
	brightLow: false,
	shadeFloor: 0,
	palette: [
		[74, 132, 255],
		[255, 74, 61],
	],
	lowOnTop: true,
	shadeByRank: true,
	pointSize: 0.006,
	opacity: 0.8,
	fitWidth: true,
}

const ACCENT_HEX = 0xd6ff4a
const HALO_HEX = 0x0c0c0c

function dotMarker(
	at: THREE.Vector3,
	size: number,
	color: number,
	order: number,
): THREE.Points {
	const geometry = new THREE.BufferGeometry()
	geometry.setAttribute(
		"position",
		new THREE.BufferAttribute(new Float32Array(at.toArray()), 3),
	)
	const material = new THREE.PointsMaterial({
		color,
		size,
		sizeAttenuation: false,
		depthTest: false,
		depthWrite: false,
		transparent: true,
	})
	const dot = new THREE.Points(geometry, material)
	dot.renderOrder = order
	return dot
}

function blend([low, high]: [Rgb, Rgb], t: number): Rgb {
	return [0, 1, 2].map((k) => low[k] + (high[k] - low[k]) * t) as Rgb
}

export function mountGalaxyCloud(
	canvas: HTMLCanvasElement,
	table: ColumnarTable,
	onHover: (hover: CloudHover | null) => void,
	marker: HTMLElement,
	view: CloudView = MILKY_WAY_VIEW,
): () => void {
	const [x, y, z] = view.axes.map((name) => table.numbers[name])
	const shade = table.numbers[view.color]
	const count = table.count

	let minShade = Infinity
	let maxShade = -Infinity
	for (let i = 0; i < count; i++) {
		if (shade[i] < minShade) minShade = shade[i]
		if (shade[i] > maxShade) maxShade = shade[i]
	}
	const shadeSpan = maxShade - minShade || 1
	const span = view.span
	const observer = new THREE.Vector3(...view.observer)
	const { x: cx, y: cy, z: cz } = observer

	const order = Array.from({ length: count }, (_, i) => i)
	if (view.lowOnTop) order.sort((a, b) => shade[b] - shade[a])
	const rank = new Float32Array(count)
	if (view.shadeByRank) {
		const ascending = Array.from({ length: count }, (_, i) => i).sort(
			(a, b) => shade[a] - shade[b],
		)
		ascending.forEach((row, position) => {
			rank[row] = position / Math.max(1, count - 1)
		})
	}

	const positions = new Float32Array(count * 3)
	const colors = new Float32Array(count * 3)
	order.forEach((row, slot) => {
		positions[slot * 3] = x[row]
		positions[slot * 3 + 1] = y[row]
		positions[slot * 3 + 2] = z[row]
		const ratio = view.shadeByRank
			? rank[row]
			: (shade[row] - minShade) / shadeSpan
		const t = view.brightLow ? 1 - ratio : ratio
		const [r, g, b] = view.palette
			? blend(view.palette, t)
			: rampRgb(view.shadeFloor + (1 - view.shadeFloor) * t)
		colors[slot * 3] = r / 255
		colors[slot * 3 + 1] = g / 255
		colors[slot * 3 + 2] = b / 255
	})

	const geometry = new THREE.BufferGeometry()
	geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3))
	geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3))
	geometry.computeBoundingSphere()

	const material = new THREE.PointsMaterial({
		size: span * view.pointSize,
		vertexColors: true,
		transparent: true,
		opacity: view.opacity,
		sizeAttenuation: true,
		depthWrite: false,
	})
	const points = new THREE.Points(geometry, material)

	const dotHalo = dotMarker(observer, 14, HALO_HEX, 1)
	const dot = dotMarker(observer, 7, ACCENT_HEX, 2)

	const scene = new THREE.Scene()
	scene.add(points)
	scene.add(dotHalo)
	scene.add(dot)

	const camera = new THREE.PerspectiveCamera(42, 1, span / 200, span * 20)
	// Galactic height is z. Keep that axis upright so the disk lies flat, edge-on as a horizontal band.
	camera.up.set(0, 0, 1)
	const [ox, oy, oz] = view.camera
	camera.position.set(cx + span * ox, cy + span * oy, cz + span * oz)

	const renderer = new THREE.WebGLRenderer({
		canvas,
		antialias: true,
		alpha: true,
	})
	renderer.setClearColor(0x000000, 0)
	renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))

	const controls = new OrbitControls(camera, canvas)
	controls.target.set(cx, cy, cz)
	controls.enableDamping = true
	controls.dampingFactor = 0.08
	controls.update()

	const raycaster = new THREE.Raycaster()
	raycaster.params.Points.threshold = span * 0.012
	const pointer = new THREE.Vector2()
	const projected = new THREE.Vector3()
	let viewWidth = 1
	let viewHeight = 1

	const placeMarker = () => {
		projected.copy(observer).project(camera)
		const inView =
			projected.z >= -1 &&
			projected.z <= 1 &&
			projected.x >= -1 &&
			projected.x <= 1 &&
			projected.y >= -1 &&
			projected.y <= 1
		if (!inView) {
			marker.hidden = true
			return
		}
		const x = (projected.x * 0.5 + 0.5) * viewWidth
		const y = (-projected.y * 0.5 + 0.5) * viewHeight
		const flip = x > viewWidth * 0.72
		marker.hidden = false
		marker.style.transform = flip
			? `translate(${x - 10}px, ${y}px) translate(-100%, -50%)`
			: `translate(${x + 12}px, ${y}px) translateY(-50%)`
	}

	const resize = () => {
		const rect = canvas.getBoundingClientRect()
		const width = Math.max(1, Math.floor(rect.width))
		const height = Math.max(1, Math.floor(rect.height))
		viewWidth = width
		viewHeight = height
		camera.aspect = width / height
		camera.updateProjectionMatrix()
		renderer.setSize(width, height, false)
	}
	const resizeObserver = new ResizeObserver(resize)
	resizeObserver.observe(canvas)
	resize()
	if (view.fitWidth && camera.aspect < 1) {
		const back = Math.min(1 / camera.aspect, 2)
		camera.position
			.sub(controls.target)
			.multiplyScalar(back)
			.add(controls.target)
		controls.update()
	}

	const onMove = (event: PointerEvent) => {
		const rect = canvas.getBoundingClientRect()
		pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1
		pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1
		raycaster.setFromCamera(pointer, camera)
		const hits = raycaster.intersectObject(points)
		const hit = hits[0]
		if (!hit || hit.index === undefined) {
			onHover(null)
			return
		}
		onHover({
			index: order[hit.index],
			x: event.clientX - rect.left + 14,
			y: event.clientY - rect.top + 14,
		})
	}
	const onLeave = () => onHover(null)
	canvas.addEventListener("pointermove", onMove)
	canvas.addEventListener("pointerleave", onLeave)

	let frame = 0
	const loop = () => {
		controls.update()
		placeMarker()
		renderer.render(scene, camera)
		frame = requestAnimationFrame(loop)
	}
	loop()
	const visibility = new IntersectionObserver((entries) => {
		const visible = entries.some((entry) => entry.isIntersecting)
		cancelAnimationFrame(frame)
		frame = 0
		if (visible) loop()
	})
	visibility.observe(canvas)

	return () => {
		cancelAnimationFrame(frame)
		visibility.disconnect()
		resizeObserver.disconnect()
		canvas.removeEventListener("pointermove", onMove)
		canvas.removeEventListener("pointerleave", onLeave)
		controls.dispose()
		geometry.dispose()
		material.dispose()
		for (const object of [dotHalo, dot]) {
			object.geometry.dispose()
			const objectMaterial = object.material
			if (Array.isArray(objectMaterial)) {
				for (const entry of objectMaterial) entry.dispose()
			} else objectMaterial.dispose()
		}
		renderer.dispose()
	}
}
