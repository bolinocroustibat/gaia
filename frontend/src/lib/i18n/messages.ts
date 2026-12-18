import type { Locale } from "./locale.svelte"

export const messages = {
	fr: {
		siteTitle: "Qu’a vu le télescope spatial Gaia ?",
		siteDescription:
			"Depuis 2013, Gaia cartographie le ciel à une échelle inédite. Explorez ce que montrent ses catalogues publics : étoiles, galaxies, exoplanètes, trous noirs, astéroïdes.",
		siteIntro1:
			"Depuis 2013, le télescope Gaia tourne autour de la Terre pour accomplir la plus grande mission de cartographie de l’histoire de l’humanité. Comme tous les explorateurs avant elle, elle répond à une envie très ancienne : dresser la carte de notre voisinage à une échelle que personne n’avait encore atteinte avant.",
		siteIntro2:
			"Ses mesures sont publiques. Avec Gaia DR4, publiée le 2\u00a0décembre 2026, le télescope livre sa plus grande moisson : plus de 2\u00a0milliards d’objets, suivis pendant plus de cinq ans. Voici ce qu’on\u00a0y découvre.",
		siteHeroAlt:
			"Le télescope spatial Gaia, vu de trois quarts sur fond d’étoiles",
		sectionGalaxies: "Des galaxies",
		sectionBinaries: "Des étoiles binaires",
		sectionEuclid: "Et le télescope Euclid ?",
		sectionAsteroids: "Des astéroïdes",
		asteroidSun: "Soleil",
		asteroidMapLabel:
			"Les astéroïdes vus de dessus, en mouvement autour du Soleil, avec les orbites de la Terre, de Mars et de Jupiter",
		asteroidPlay: "Lecture",
		asteroidPause: "Pause",
		asteroidEarth: "Terre",
		asteroidMars: "Mars",
		asteroidJupiter: "Jupiter",
		asteroidDistanceAxis: "Distance moyenne au Soleil (unités astronomiques)",
		asteroidCountAxis: "Nombre d’astéroïdes",
		asteroidFamily: "{name}\n{count} membres",
		asteroidTypeS: "Type S (rochers clairs)",
		asteroidTypeC: "Type C (corps sombres, riches en carbone)",
		asteroidTypeX: "Type X (entre les deux)",
		asteroidTypeV: "Type V (basalte arraché à Vesta)",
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
		panelLoadFailed: "Ces données n’ont pas pu être chargées.",
		galaxyCanvasLabel:
			"Échantillon du disque de la Voie lactée, en trois dimensions, avec la position de la Terre",
		earth: "Terre",
		galaxyHint: "Faites tourner la vue à la souris ou au doigt.",
		galaxyMapCanvasLabel:
			"Échantillon de galaxies vues par Gaia, en trois dimensions autour de la Voie lactée",
		milkyWay: "Voie lactée",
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
		orbitNasaSeries: "Déjà confirmées par les autres télescopes (NASA)",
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
		sectionExoplanets: "Des exoplanètes",
		exoplanetsHelp:
			"Une exoplanète, c’est une planète qui tourne autour d’une autre étoile que le Soleil. Elle est bien trop petite et trop sombre pour que Gaia la voie. Mais Gaia peut repérer son effet sur l’étoile : la planète la fait bouger un peu dans le ciel, la rapproche et l’éloigne de nous, ou cache un peu de sa lumière en passant devant. Cet effet n’est assez fort que pour les planètes géantes : les plus petites, comme la Terre, échappent presque toutes à Gaia.",
		missingHrDr1:
			"Gaia DR1 ne donnait pas encore la couleur des étoiles, seulement leur éclat : impossible de les placer sur ce diagramme.",
		missingGalaxies:
			"Gaia n’a commencé à repérer les galaxies qu’avec DR3, en analysant la lumière de chaque objet pour la distinguer de celle d’une étoile.",
		missingOrbits:
			"Pour mesurer une orbite, il faut voir les deux étoiles tourner assez longtemps : le premier catalogue d’orbites est arrivé avec Gaia DR3.",
		missingBlackHoles:
			"On trouve ces trous noirs par l’orbite de leur étoile compagne, et Gaia ne publiait pas encore d’orbites.",
		missingPlanets:
			"Gaia repère ces planètes par leur effet sur leur étoile, et ne publiait pas encore les orbites ni les transits qui le révèlent.",
		missingSolarSystem: "Gaia DR1 ne contenait aucun objet du Système solaire.",
		missingAsteroidsDr2:
			"Gaia DR2 publiait la position de 14\u202f099 astéroïdes, mais pas encore leur orbite ni leur type.",
		missingAsteroidTypes:
			"Gaia DR3 publiait déjà la lumière de 60\u202f518 astéroïdes, mais sans les classer par type.",
		exoplanetsDr3Hint:
			"Pas de version Gaia DR3 : elle ne reposait que sur 34 mois d’observations, trop peu pour voir une planète lointaine faire un tour complet autour de son étoile. Elle n’avait publié que près de 300 candidates.",
		planetMass: "{mass} masses de Jupiter",
		planetTransit:
			"Par transit (la planète passe devant son étoile et la lumière baisse)",
		planetTransitName: "Lumière qui baisse",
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
		releaseAboutDr5:
			"Gaia DR5 : le dernier catalogue, attendu au plus tôt fin 2030, rassemblera toutes les observations de la mission.",
		releaseAboutDr4:
			"Gaia DR4 : publiée le 2\u00a0décembre 2026, 66 mois d’observations.",
		releaseAboutDr3:
			"Gaia DR3 : publiée le 13\u00a0juin 2022, 34 mois d’observations.",
		releaseAboutDr2:
			"Gaia DR2 : publiée le 25\u00a0avril 2018, 22 mois d’observations.",
		releaseAboutDr1:
			"Gaia DR1 : publiée le 14\u00a0septembre 2016, 14 mois d’observations.",
		releaseUnavailable: "Pas de données {release} pour cette visualisation.",
		footerSourceCode: "Code source",
		footerGaiaCatalog: "Catalogue Gaia",
		footerByBolino: "par bolino",
		footerExported: "Dernière mise à jour des données\u202f:",
		kpiShareTitle: "Répartition du catalogue",
		kpiShareHint:
			"Cette bande représente le catalogue des objets recensés par Gaia.",
		kpiSolarSystem: "Et dans notre Système solaire\u202f:",
		funnelShare: "soit {share}",
		galaxyDistanceAxis: "Milliards d'années-lumière",
		galaxyRedshiftAxis: "Décalage vers le rouge",
		galaxyNearby: "Galaxies voisines",
		galaxyDistanceLegend:
			"0,2 veut dire que la lumière est étirée d'un cinquième. La foule lointaine est celle que Gaia arrive encore à situer, pas un recensement de l'Univers.",
		binaryPeriodAxis: "Durée d’un tour",
		binaryCountAxis: "Nombre d’orbites",
		binaryEclipse:
			"Par éclipse (une étoile passe devant l’autre et la lumière baisse)",
		binarySpectrum:
			"Par spectroscopie (l’étoile s’approche puis s’éloigne de nous)",
		binaryBoth: "Plusieurs de ces signes à la fois",
		binaryPosition:
			"Par astrométrie (l’étoile se déplace de côté dans le ciel)",
		binaryEclipseName: "Lumière qui baisse",
		binarySpectrumName: "Approche et éloignement",
		binaryBothName: "Plusieurs signes",
		binaryPositionName: "Déplacement dans le ciel",
	},
	en: {
		siteTitle: "What has the Gaia space telescope seen?",
		siteDescription:
			"Since 2013, Gaia has been mapping the sky at an unprecedented scale. Explore what its public catalogues show: stars, galaxies, exoplanets, black holes, asteroids.",
		siteIntro1:
			"Since 2013, the Gaia telescope has orbited Earth to carry out the greatest mapping mission in human history. Like all explorers before it, it answers an old drive: to map our cosmic neighborhood at a scale no one had reached before.",
		siteIntro2:
			"Its measurements are public. With Gaia DR4, published on 2\u00a0December 2026, the telescope delivers its biggest harvest yet: more than 2\u00a0billion objects, followed for more than five years. Here is what we discover in it.",
		siteHeroAlt:
			"The Gaia space telescope, seen from an angle against a star field",
		sectionGalaxies: "Galaxies",
		sectionBinaries: "Binary stars",
		sectionEuclid: "And the Euclid telescope?",
		sectionAsteroids: "Asteroids",
		asteroidSun: "Sun",
		asteroidMapLabel:
			"The asteroids seen from above, moving around the Sun, with the orbits of Earth, Mars and Jupiter",
		asteroidPlay: "Play",
		asteroidPause: "Pause",
		asteroidEarth: "Earth",
		asteroidMars: "Mars",
		asteroidJupiter: "Jupiter",
		asteroidDistanceAxis: "Mean distance from the Sun (astronomical units)",
		asteroidCountAxis: "Number of asteroids",
		asteroidFamily: "{name}\n{count} members",
		asteroidTypeS: "S type (light-coloured rock)",
		asteroidTypeC: "C type (dark, carbon-rich bodies)",
		asteroidTypeX: "X type (in between)",
		asteroidTypeV: "V type (basalt torn from Vesta)",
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
		panelLoadFailed: "This data could not be loaded.",
		galaxyCanvasLabel:
			"Sample of the Milky Way disk in three dimensions, with Earth’s position",
		earth: "Earth",
		galaxyHint: "Rotate the view with your mouse or finger.",
		galaxyMapCanvasLabel:
			"Sample of galaxies seen by Gaia, in three dimensions around the Milky Way",
		milkyWay: "Milky Way",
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
		orbitNasaSeries: "Already confirmed by other telescopes (NASA)",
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
		sectionExoplanets: "Exoplanets",
		exoplanetsHelp:
			"An exoplanet is a planet that orbits a star other than the Sun. It is far too small and too dark for Gaia to see. But Gaia can spot its effect on the star: the planet makes it move a little across the sky, brings it toward and away from us, or hides a little of its light as it passes in front. The effect is only strong enough for giant planets: the smaller ones, like Earth, almost all escape Gaia.",
		missingHrDr1:
			"Gaia DR1 did not yet give the colour of stars, only their brightness: they cannot be placed on this diagram.",
		missingGalaxies:
			"Gaia only began to spot galaxies with DR3, by analysing each object’s light to tell it from a star’s.",
		missingOrbits:
			"Measuring an orbit takes watching the two stars go round long enough: the first catalogue of orbits came with Gaia DR3.",
		missingBlackHoles:
			"These black holes are found through the orbit of their companion star, and Gaia did not publish orbits yet.",
		missingPlanets:
			"Gaia spots these planets through their effect on their star, and did not yet publish the orbits or transits that reveal it.",
		missingSolarSystem: "Gaia DR1 held no Solar System objects.",
		missingAsteroidsDr2:
			"Gaia DR2 published the positions of 14,099 asteroids, but not yet their orbits or types.",
		missingAsteroidTypes:
			"Gaia DR3 already published the light of 60,518 asteroids, but did not sort them by type.",
		exoplanetsDr3Hint:
			"No Gaia DR3 version: it rested on only 34 months of observations, too few to see a distant planet go once around its star. It published only about 300 candidates.",
		planetMass: "{mass} Jupiter masses",
		planetTransit:
			"By transit (the planet passes in front of its star and the light dips)",
		planetTransitName: "Light dip",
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
		releaseAboutDr5:
			"Gaia DR5: the last catalogue, expected at the earliest in late 2030, will gather all the mission’s observations.",
		releaseAboutDr4:
			"Gaia DR4: published on 2\u00a0December 2026, 66 months of observations.",
		releaseAboutDr3:
			"Gaia DR3: published on 13\u00a0June 2022, 34 months of observations.",
		releaseAboutDr2:
			"Gaia DR2: published on 25\u00a0April 2018, 22 months of observations.",
		releaseAboutDr1:
			"Gaia DR1: published on 14\u00a0September 2016, 14 months of observations.",
		releaseUnavailable: "No {release} data for this visualization.",
		footerSourceCode: "Source code",
		footerGaiaCatalog: "Gaia catalogue",
		footerByBolino: "by bolino",
		footerExported: "Data last updated on",
		kpiShareTitle: "Share of the catalogue",
		kpiShareHint: "This strip is the catalogue of objects listed by Gaia.",
		kpiSolarSystem: "And in our Solar System:",
		funnelShare: "{share} of them",
		galaxyDistanceAxis: "Billions of light-years",
		galaxyRedshiftAxis: "Stretch toward red",
		galaxyNearby: "Nearby galaxies",
		galaxyDistanceLegend:
			"0.2 means the light is stretched by a fifth. The distant crowd is the one Gaia can still place, not a census of the Universe.",
		binaryPeriodAxis: "Time for one orbit",
		binaryCountAxis: "Number of orbits",
		binaryEclipse:
			"By eclipse (one star passes in front of the other and the light dips)",
		binarySpectrum:
			"By spectroscopy (the star moves toward and then away from us)",
		binaryBoth: "Several of these signs at once",
		binaryPosition: "By astrometry (the star shifts sideways across the sky)",
		binaryEclipseName: "Light dip",
		binarySpectrumName: "Toward and away",
		binaryBothName: "Several signs",
		binaryPositionName: "Shift in the sky",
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
