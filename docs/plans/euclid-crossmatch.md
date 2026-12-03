# Plan : section Euclid DR1 × Gaia DR3

État au 15 novembre 2026. Le code est écrit et testé. Il manque les vraies données, parce que les archives ne répondaient pas : IRSA (le miroir NASA) renvoyait « 502 » sur toute requête, et les serveurs TAP de l'ESA (Euclid et Gaia) ne répondaient pas du tout. Tant que `data/processed/summary/euclid_crossmatch.json` n'existe pas, la section reste masquée.

## Ce qui est fait

- `gaia_export/euclid.py` : choix des zones, requêtes IRSA, classement de chaque objet, écriture du JSON et des entrées du manifeste.
- `scripts/export_data.py` : option `--fetch-euclid`.
- `tests/test_euclid.py` : 15 tests sur les règles d'appariement, le choix des zones et le format de sortie.
- Frontend : groupe « Et le télescope Euclid ? » avec deux graphiques en barres empilées à 100 % (`frontend/src/lib/charts/crossmatch.ts`), textes en français et en anglais.
- README et AGENTS mis à jour.
- Rendu vérifié avec des chiffres inventés, puis données factices supprimées.

## Méthode

Le calcul ne se fait que là où les deux télescopes ont observé. Euclid DR1 ne couvre qu'environ 5 % du ciel, alors que Gaia couvre tout le ciel.

1. **Choix des zones :** une seule requête, avec envoi d'une table, teste une grille de points espacés de 1,5°. On ne garde que les zones de 0,2° de rayon entièrement dans le Wide Survey (le centre et 4 points à 80 % du rayon contiennent tous des objets Euclid). Au plus 8 zones par bande de latitude galactique (15–30°, 30–45°, 45–60°, 60–90°), aussi éloignées que possible les unes des autres.
2. **Par zone :**
   - téléchargement des sources Gaia, avec leur position déplacée à l'époque 2024,8 selon le mouvement propre ;
   - comptage des objets Euclid par type, côté serveur (sans les objets marqués `spurious_flag`) ;
   - envoi des positions Gaia pour récupérer les objets Euclid situés à moins de 1″.
3. **Classement :**
   - **sûr** : un seul objet Euclid à moins de 1″, relié par le pipeline Euclid (`gaia_id`, rayon 0,3″), et un écart entre G et I_E inférieur à 1 magnitude ;
   - **doute** : tous les autres cas avec au moins un voisin, en comptant la ou les causes ;
   - **Gaia seule** : aucun objet Euclid à moins de 1″ ;
   - **Euclid seul** : le comptage du serveur, moins les objets Euclid déjà associés à une source Gaia.
4. **Types :** classement PHZ d'Euclid (1 étoile, 2 galaxie, 4 quasar, autre valeur = indécis) dans le graphique 1, probabilités DSC de Gaia supérieures à 0,5 dans le graphique 2.

Tables IRSA (noms vérifiés dans TAP_SCHEMA) : `euclid_dr1_mer_catalogue_wide_survey`, `euclid_dr1_phz_classification_wide`, `gaia_dr3_source`.

## À faire quand l'archive répond

1. Vérifier qu'IRSA accepte une vraie requête, et pas seulement la page de disponibilité :
   ```bash
   curl -sS "https://irsa.ipac.caltech.edu/TAP/sync" -d LANG=ADQL -d FORMAT=csv \
     --data-urlencode "QUERY=SELECT COUNT(*) FROM gaia_dr3_source WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 60.0, -50.0, 0.05)) = 1"
   ```
2. Lancer l'export :
   ```bash
   uv run scripts/export_data.py --fetch-euclid
   ```
   Les résultats de chaque zone sont mis en cache dans `data/cache/euclid/`. Une relance reprend là où l'export s'est arrêté. Il faut supprimer ce dossier pour tout retélécharger.
3. Remettre les fichiers que l'export DR3 réécrit avec seulement une nouvelle date d'export (`git diff data/` puis `git checkout --` sur ces fichiers). Ne garder que `summary/euclid_crossmatch.json` et les deux nouvelles entrées du manifeste.
4. Vérifier les résultats :
   - nombre de zones retenues, et leur répartition entre les bandes de latitude ;
   - les étoiles doivent être presque toutes appariées, et les galaxies presque toutes « Euclid seul » ;
   - l'étoile la plus brillante d'une zone ne doit pas tomber dans « doute » à cause de l'écart de magnitude (saturation dans Euclid) ; sinon, revoir le seuil de magnitude ou exclure les étoiles saturées ;
   - la part de « Gaia seule » doit rester faible ; une part élevée signale une zone au bord du relevé.
5. Regarder la section dans `bun run dev`, en français et en anglais, sur ordinateur et sur mobile.
6. Lint et format Python et frontend (voir AGENTS.md), puis commit.

## Risques à lever au premier vrai lancement

- **Taille de l'envoi :** la table de sondage fait environ 68 000 points. Si IRSA la refuse ou dépasse le délai, découper par bande de latitude ou augmenter `GRID_STEP_DEG`.
- **Doublons dans la jointure :** `object_id` n'est unique qu'à l'intérieur d'une tuile. L'export s'arrête si la jointure avec le classement PHZ compte plus d'objets que le catalogue seul. Dans ce cas, joindre aussi sur `tileid` (via `euclid.euclid_dr1_objectid_tileid`).
- **Seuils à confirmer :** l'unité de `flux_vis_psf` (µJy, lue dans TAP_SCHEMA) et l'écart de 1 magnitude entre G (Vega) et I_E (AB) pour les étoiles très rouges.
- **Gaia seule :** le texte dit « par exemple une étoile si brillante qu'elle éblouit Euclid ». C'est à confirmer sur les vraies données, en regardant la magnitude G de ces sources.

## Suites possibles

- Compter à part les objets dont Gaia et Euclid ne donnent pas le même type.
- Comparer les candidats quasars Gaia (sélection pure de `gaia_export/quasars.py`, champ par champ) aux redshifts Euclid.
- Ajouter les Deep Fields (`euclid_dr1_mer_catalogue_deep_survey`).
