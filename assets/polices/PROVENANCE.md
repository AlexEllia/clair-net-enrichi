# Provenance des polices de la charte

Charte du 05/12/2026 : **Fraunces 800** pour les titres et les mots-cles, **Inter** pour tout le reste. Aucun nombre n'est compose en Fraunces (refuse par `make check`).

Genere par `python video/outils/deriver_polices.py` : ne pas modifier a la main.

## Sources

Depot https://github.com/google/fonts, commit `4662aa00aa3cbe69de11428b65ead922c2ab9683` (04/12/2026). Licence : SIL Open Font License 1.1, sans nom reserve (`OFL.txt` dans chaque dossier).

| Fichier | Chemin dans le depot | Octets | Empreinte git (blob) |
|---|---|---|---|
| `fraunces/source/Fraunces[SOFT,WONK,opsz,wght].ttf` | `ofl/fraunces/Fraunces[SOFT,WONK,opsz,wght].ttf` | 360440 | `8210f9488d3c732359a9292dd09aca3f2bae830e` |
| `inter/source/Inter[opsz,wght].ttf` | `ofl/inter/Inter[opsz,wght].ttf` | 876576 | `047c92f6e2212473dc436020afed689527076d44` |
| `fraunces/OFL.txt` | `ofl/fraunces/OFL.txt` | 4391 | `22fa7ce5733434d0c634f6e55116f410858e938c` |
| `inter/OFL.txt` | `ofl/inter/OFL.txt` | 4377 | `21f6aff961064c2e429f570995e446bcdd555422` |

## Fichiers derives (axes figes)

| Fichier | Famille | Style | Axes | Chiffres tabulaires figes | Usage | md5 |
|---|---|---|---|---|---|---|
| `fraunces/Fraunces-ExtraBold.ttf` | Fraunces | ExtraBold | wght 800, opsz 144, SOFT 0, WONK 0 | non (aucun nombre en Fraunces) | titres et mots-cles | `19af031ecd47dc99cc386e072dd05026` |
| `inter/Inter-Regular.ttf` | Inter | Regular | wght 400, opsz 14 | oui (122 caracteres) | texte courant, graduations, sources | `fede11a2e9338f64abb4808978c167f7` |
| `inter/Inter-SemiBold.ttf` | Inter | SemiBold | wght 600, opsz 14 | oui (122 caracteres) | etiquettes, encarts, valeurs | `878a1d3ceb130e8a17018c1f248914df` |
| `inter/Inter-Bold.ttf` | Inter | Bold | wght 700, opsz 14 | oui (122 caracteres) | accents en petite taille | `60a77b5b3386e321cbf6be5c6ae6b8e3` |
| `inter/InterDisplay-SemiBold.ttf` | Inter Display | SemiBold | wght 600, opsz 32 | oui (122 caracteres) | nombres en grand (>= SZ_TITLE) | `ab2d787d1e45ea8fa1c45196383b300d` |
| `inter/InterDisplay-Bold.ttf` | Inter Display | Bold | wght 700, opsz 32 | oui (122 caracteres) | nombres d'un titre en Fraunces | `c2124d20e65440b01deb146ed568fcd9` |
| `inter/InterDisplay-ExtraBold.ttf` | Inter Display | ExtraBold | wght 800, opsz 32 | oui (122 caracteres) | chiffre geant des miniatures | `545a53efc3d2d1aef34803a8ef0e1d59` |

Fraunces : SOFT 0 (valeur par defaut). WONK 0, choix d'Alexandre du 05/12/2026 sur vignette : n, h, m droits. La valeur par defaut du fichier est WONK 1 (formes « penchees » des n, h, m aux grandes tailles optiques).
