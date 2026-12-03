import type { Locale } from "./locale.svelte"

export const messages = {
	fr: {
		siteTitle: "Qu’a vu le télescope spatial Gaia ?",
		siteIntro1:
			"Depuis 2013, le télescope Gaia tourne autour de la Terre pour accomplir la plus grande mission de cartographie de l’histoire de l’humanité. Comme tous les explorateurs avant elle, elle répond à une envie très ancienne : dresser la carte de notre voisinage, de l’univers, à une échelle que personne n’avait encore atteinte avant.",
		siteIntro2:
			"Ses mesures sont publiques. Avec Gaia DR4, publiée le 2\u00a0décembre 2026, le télescope livre sa plus grande moisson : plus de 2\u00a0milliards d’objets, suivis pendant plus de cinq ans. Voici ce qu’on\u00a0y découvre.",
		siteHeroAlt:
			"Le télescope spatial Gaia, vu de trois quarts sur fond d’étoiles",
		sectionGalaxies: "Des galaxies",
		sectionBinaries: "Des étoiles binaires",
		sectionEuclid: "Et le télescope Euclid ?",
		crossStars: "Étoiles",
		crossGalaxies: "Galaxies",
		crossQuasars: "Quasars",
		crossOther: "Type indécis",
		crossGaiaOnly:
			"Gaia seule (Euclid ne voit rien à cet endroit : par exemple une étoile si brillante qu’elle l’éblouit)",
		crossSure:
			"Les deux, même objet à coup sûr (un seul objet Euclid à cet endroit, relié à Gaia par l’équipe d’Euclid, aussi brillant pour les deux)",
		crossUncertain:
			"Les deux, avec un doute (plusieurs objets proches, lien non confirmé, ou brillances qui ne collent pas)",
		crossEuclidOnly: "Euclid seul (trop faible pour que Gaia le voie)",
		crossGaiaOnlyName: "Gaia seule",
		crossSureName: "Les deux, même objet à coup sûr",
		crossUncertainName: "Les deux, avec un doute",
		crossEuclidOnlyName: "Euclid seul",
		crossOverlapLegend:
			"{fields} zones de {radius}° de rayon dans le relevé d’Euclid, soit {area} deg² : {euclid} objets vus par Euclid, {gaia} par Gaia. Chaque barre fait 100 % ; le chiffre à côté du type compte ses objets. Un objet vu par les deux prend le type que lui donne Euclid.",
		crossRecoveryLegend:
			"{uncertain} correspondances gardent un doute. Un doute peut avoir plusieurs causes : {crowded} fois plusieurs objets Euclid à moins d’une seconde d’arc, {link} fois un lien que l’équipe d’Euclid n’a pas fait (ou a fait plusieurs fois), {magnitude} fois une brillance qui diffère de plus d’une magnitude.",
		ledeFallback:
			"Ses mesures sont publiques. La dernière version, Gaia DR4, publiée le 2\u00a0décembre 2026, est la plus complète à ce jour : elle repose sur 66 mois d’observations. Voici ce qu’on peut y voir.",
		catalogLoadFailed: "Le catalogue n’a pas pu être chargé.",
		panelLoadFailed: "Ces données n’ont pas pu être chargées.",
		galaxyCanvasLabel:
			"Échantillon du disque de la Voie lactée, en trois dimensions, avec la position de la Terre",
		earth: "Terre",
		galaxyHint: "Faites tourner la vue à la souris ou au doigt.",
		hrGiants: "Géantes",
		hrGiantsText:
			"Étoiles en fin de vie qui gonflent et rougissent après avoir épuisé leur cœur en hydrogène.",
		hrMainSequence: "« Séquence principale »",
		hrMainSequenceText:
			"Étoiles au stade adulte, où elles passent l’essentiel de leur vie. Plus l’étoile est massive, plus elle est chaude, brillante et bleue.",
		hrLuminosity: "Luminosité (fois le Soleil)",
		hrColorAxis:
			"Température de surface (estimée d’après la couleur bleu–rouge)",
		hrColorBlue: "Bleu",
		hrColorWhite: "Blanc",
		hrColorYellow: "Jaune",
		hrColorOrange: "Orange",
		hrColorRed: "Rouge",
		hrWhiteDwarfs: "Naines blanches",
		hrWhiteDwarfsText:
			"Cœurs d’étoiles mortes ultra-denses qui ne fusionnent plus rien et se refroidissent lentement au fil des milliards d’années.",
		orbitDistance: "Distance à l’étoile (ua)",
		orbitStar: "étoile",
		orbitMercury: "Mercure",
		orbitVenus: "Vénus",
		orbitEarth: "Terre",
		orbitMars: "Mars",
		orbitJupiter: "Jupiter",
		orbitSaturn: "Saturne",
		orbitUranus: "Uranus",
		orbitNeptune: "Neptune",
		orbitLegend:
			"La foule proche de l’étoile est celle qu’on découvre le plus facilement, pas un recensement du ciel.",
		orbitCredit: "NASA Exoplanet Archive",
		viewNasa: "NASA",
		viewNasaHint:
			"Planètes confirmées par tous les télescopes, d’après le NASA Exoplanet Archive",
		viewDr4: "DR4",
		sectionExoplanets: "Des exoplanètes",
		exoplanetsHelp:
			"Une exoplanète, c’est une planète qui tourne autour d’une autre étoile que le Soleil. Elle est bien trop petite et trop sombre pour que Gaia la voie. Mais Gaia peut repérer son effet sur l’étoile : la planète la fait bouger un peu dans le ciel, la rapproche et l’éloigne de nous, ou cache un peu de sa lumière en passant devant. Cet effet n’est assez fort que pour les planètes géantes : les plus petites, comme la Terre, échappent presque toutes à Gaia.",
		planetMass: "{mass} masses de Jupiter",
		planetTransit:
			"Transits (la planète passe devant son étoile et la lumière baisse)",
		planetTransitName: "Transits",
		planetCountAxis: "Nombre de planètes",
		bhDistanceAxis: "Distance (années-lumière)",
		bhMassAxis: "Masse (fois le Soleil)",
		bhConfirmed: "Trous noirs confirmés",
		bhCandidate: "Candidat",
		bhCandidates: "Candidats",
		bhClosest: "le plus proche de la Terre",
		bhHeaviest: "le plus lourd",
		bhFastest: "un tour en {hours} heures",
		bhMassValue: "{mass} fois la masse du Soleil",
		bhDistanceValue: "{distance} années-lumière",
		bhPeriodValue: "un tour en {days} jours",
		transitRadiusAxis: "Rayon (rayons de Jupiter)",
		transitJupiter: "Jupiter",
		transitNeptune: "Neptune",
		transitEarth: "Terre",
		transitRadius: "{radius} rayons de Jupiter",
		langSwitch: "Langue",
		langFr: "Français",
		langEn: "English",
		releaseSwitch: "Version du catalogue Gaia",
		viewSwitch: "Source des données",
		releaseUnavailable: "Pas de données {release} pour cette visualisation.",
		releaseDr4Pending:
			"Les données Gaia DR4 ne sont pas encore publiées. Elles le seront à partir de décembre 2026.",
		footerSourceCode: "Code source",
		footerGaiaCatalog: "Catalogue Gaia",
		footerByBolino: "par bolino",
		footerExported: "Dernière mise à jour des données\u202f:",
		kpiShareTitle: "Répartition du catalogue",
		kpiShareHint:
			"Cette bande représente le catalogue des objets recensés par Gaia.",
		funnelShare: "soit {share}",
		galaxyDistanceAxis: "Milliards d'années-lumière",
		galaxyRedshiftAxis: "Décalage vers le rouge",
		galaxyNearby: "Galaxies voisines",
		galaxyDistanceLegend:
			"0,2 veut dire que la lumière est étirée d'un cinquième. La foule lointaine est celle que Gaia arrive encore à situer, pas un recensement de l'Univers.",
		binaryPeriodAxis: "Durée d’un tour",
		binaryCountAxis: "Nombre d’orbites",
		binaryEclipse:
			"Éclipses (une étoile passe devant l’autre et la lumière baisse)",
		binarySpectrum: "Spectroscopie (l’étoile s’approche et s’éloigne de nous)",
		binaryBoth: "Plusieurs méthodes (Gaia a combiné deux de ces mesures)",
		binaryPosition: "Astrométrie (l’étoile se déplace de côté dans le ciel)",
		binaryEclipseName: "Éclipses",
		binarySpectrumName: "Spectroscopie",
		binaryBothName: "Plusieurs méthodes",
		binaryPositionName: "Astrométrie",
		binaryPeriodLegend:
			"Ce graphique montre les {count} orbites dont Gaia a pu mesurer la durée, parmi les {binaries} étoiles binaires probables qu’elle a repérées. Les autres, elle ne les a pas encore observées assez longtemps pour mesurer un tour complet.",
	},
	en: {
		siteTitle: "What has the Gaia space telescope seen?",
		siteIntro1:
			"Since 2013, the Gaia telescope has orbited Earth to carry out the greatest mapping mission in human history. Like all explorers before it, it answers an old drive: to map our cosmic neighborhood and the universe at a scale no one had reached before.",
		siteIntro2:
			"Its measurements are public. With Gaia DR4, published on 2\u00a0December 2026, the telescope delivers its biggest harvest yet: more than 2\u00a0billion objects, followed for more than five years. Here is what we discover in it.",
		siteHeroAlt:
			"The Gaia space telescope, seen from an angle against a star field",
		sectionGalaxies: "Galaxies",
		sectionBinaries: "Binary stars",
		sectionEuclid: "And the Euclid telescope?",
		crossStars: "Stars",
		crossGalaxies: "Galaxies",
		crossQuasars: "Quasars",
		crossOther: "Undecided type",
		crossGaiaOnly:
			"Gaia only (Euclid sees nothing there: for example a star so bright it dazzles Euclid)",
		crossSure:
			"Both, surely the same object (a single Euclid object there, linked to Gaia by the Euclid team, as bright for both)",
		crossUncertain:
			"Both, with a doubt (several objects close by, link not confirmed, or brightnesses that do not agree)",
		crossEuclidOnly: "Euclid only (too faint for Gaia to see)",
		crossGaiaOnlyName: "Gaia only",
		crossSureName: "Both, surely the same object",
		crossUncertainName: "Both, with a doubt",
		crossEuclidOnlyName: "Euclid only",
		crossOverlapLegend:
			"{fields} fields of {radius}° radius in Euclid’s survey, {area} deg² in all: {euclid} objects seen by Euclid, {gaia} by Gaia. Each bar is 100%; the number next to the type counts its objects. An object seen by both takes the type Euclid gives it.",
		crossRecoveryLegend:
			"{uncertain} matches keep a doubt. One doubt can have several causes: {crowded} times several Euclid objects within one arcsecond, {link} times a link the Euclid team did not make (or made more than once), {magnitude} times a brightness that differs by more than one magnitude.",
		ledeFallback:
			"Its measurements are public. The latest release, Gaia DR4, published on 2\u00a0December 2026, is the most complete to date: it rests on 66 months of observations. Here is what we can see in it.",
		catalogLoadFailed: "The catalogue could not be loaded.",
		panelLoadFailed: "This data could not be loaded.",
		galaxyCanvasLabel:
			"Sample of the Milky Way disk in three dimensions, with Earth’s position",
		earth: "Earth",
		galaxyHint: "Rotate the view with your mouse or finger.",
		hrGiants: "Giants",
		hrGiantsText:
			"Stars near the end of their life. They swell and turn red after exhausting the hydrogen in their core.",
		hrMainSequence: "“Main sequence”",
		hrMainSequenceText:
			"Stars in their adult stage, where they spend most of their life. The more massive a star, the hotter, brighter, and bluer it is.",
		hrLuminosity: "Luminosity (times the Sun)",
		hrColorAxis: "Surface temperature (estimated from the blue–red color)",
		hrColorBlue: "Blue",
		hrColorWhite: "White",
		hrColorYellow: "Yellow",
		hrColorOrange: "Orange",
		hrColorRed: "Red",
		hrWhiteDwarfs: "White dwarfs",
		hrWhiteDwarfsText:
			"Ultra-dense cores of dead stars. They no longer fuse anything and cool slowly over billions of years.",
		orbitDistance: "Distance from the star (AU)",
		orbitStar: "star",
		orbitMercury: "Mercury",
		orbitVenus: "Venus",
		orbitEarth: "Earth",
		orbitMars: "Mars",
		orbitJupiter: "Jupiter",
		orbitSaturn: "Saturn",
		orbitUranus: "Uranus",
		orbitNeptune: "Neptune",
		orbitLegend:
			"The crowd close to the star is the one we find most easily, not a census of the sky.",
		orbitCredit: "NASA Exoplanet Archive",
		viewNasa: "NASA",
		viewNasaHint:
			"Planets confirmed by all telescopes, from the NASA Exoplanet Archive",
		viewDr4: "DR4",
		sectionExoplanets: "Exoplanets",
		exoplanetsHelp:
			"An exoplanet is a planet that orbits a star other than the Sun. It is far too small and too dark for Gaia to see. But Gaia can spot its effect on the star: the planet makes it move a little across the sky, brings it toward and away from us, or hides a little of its light as it passes in front. The effect is only strong enough for giant planets: the smaller ones, like Earth, almost all escape Gaia.",
		planetMass: "{mass} Jupiter masses",
		planetTransit:
			"Transits (the planet passes in front of its star and the light dips)",
		planetTransitName: "Transits",
		planetCountAxis: "Number of planets",
		bhDistanceAxis: "Distance (light-years)",
		bhMassAxis: "Mass (times the Sun)",
		bhConfirmed: "Confirmed black holes",
		bhCandidate: "Candidate",
		bhCandidates: "Candidates",
		bhClosest: "the closest to Earth",
		bhHeaviest: "the heaviest",
		bhFastest: "one orbit in {hours} hours",
		bhMassValue: "{mass} times the Sun’s mass",
		bhDistanceValue: "{distance} light-years",
		bhPeriodValue: "one orbit in {days} days",
		transitRadiusAxis: "Radius (Jupiter radii)",
		transitJupiter: "Jupiter",
		transitNeptune: "Neptune",
		transitEarth: "Earth",
		transitRadius: "{radius} Jupiter radii",
		langSwitch: "Language",
		langFr: "Français",
		langEn: "English",
		releaseSwitch: "Gaia catalogue release",
		viewSwitch: "Data source",
		releaseUnavailable: "No {release} data for this visualization.",
		releaseDr4Pending:
			"Gaia DR4 data is not published yet. It will be from December 2026.",
		footerSourceCode: "Source code",
		footerGaiaCatalog: "Gaia catalogue",
		footerByBolino: "by bolino",
		footerExported: "Data last updated on",
		kpiShareTitle: "Share of the catalogue",
		kpiShareHint: "This strip is the catalogue of objects listed by Gaia.",
		funnelShare: "{share} of them",
		galaxyDistanceAxis: "Billions of light-years",
		galaxyRedshiftAxis: "Stretch toward red",
		galaxyNearby: "Nearby galaxies",
		galaxyDistanceLegend:
			"0.2 means the light is stretched by a fifth. The distant crowd is the one Gaia can still place, not a census of the Universe.",
		binaryPeriodAxis: "Time for one orbit",
		binaryCountAxis: "Number of orbits",
		binaryEclipse:
			"Eclipses (one star passes in front of the other and the light dips)",
		binarySpectrum: "Spectroscopy (the star moves toward and away from us)",
		binaryBoth: "Several methods (Gaia combined two of these measurements)",
		binaryPosition: "Astrometry (the star shifts sideways across the sky)",
		binaryEclipseName: "Eclipses",
		binarySpectrumName: "Spectroscopy",
		binaryBothName: "Several methods",
		binaryPositionName: "Astrometry",
		binaryPeriodLegend:
			"This chart shows the {count} orbits whose length Gaia could measure, out of the {binaries} likely binary stars it spotted. It has not yet watched the others long enough to measure a full orbit.",
	},
} as const

/** External links shown in the site footer. */
export const footerLinks = {
	sourceRepo: "https://github.com/bolinocroustibat/gaia",
	gaiaArchive: "https://gea.esac.esa.int/archive/",
	author: "https://adriencarpentier.com",
} as const

export type MessageKey = keyof (typeof messages)["fr"]

export function t(loc: Locale, key: MessageKey): string {
	return messages[loc][key]
}
