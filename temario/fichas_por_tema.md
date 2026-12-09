# Fase 2 — qué fichas leer para cada tema

Para escribir el resumen de un tema, leer SOLO estas fichas (en `fichas/`), en este orden:
general → especies → Getty (complemento). Volver a `libros/.../paginas/` solo si algo queda dudoso.
Páginas exactas de cada libro: `temario/mapa.md`.

| ID | Tema | Fichas Dyce (general) | Fichas Dyce (especies) | Fichas Getty |
|---|---|---|---|---|
| U1.1 | Esplacnocráneo | B01 | B08, B11, B14 | G02 |
| U1.2 | Cavidad nasal y senos | B04, B07 (vomeronasal) | B08, B11, B14, B17 | G02, G07 |
| U1.3 | Cavidad bucal, dientes, lengua, hioides, masticación, salivales | B01, B02 | B08, B11, B14, B17 | G02, G03 |
| U1.4 | Faringe | B02 | B08, B11, B14, B17 | G03 |
| U1.5 | Laringe | B04 | B08, B11, B14, B17 | G03, G07 |
| U1.6 | Irrigación e inervación de cabeza | B06, B07 | B08, B11, B14 | — (opcional: Getty p667-683, p762-780) |
| U2.1 | Cavidad torácica, pared, pleura, mediastino | B01, B04, B06, B07 | B09, B12, B14, B17 | G01, G04 |
| U2.2 | Vísceras torácicas, corazón, grandes vasos | B04, B06 | B09, B12, B14, B17 | G09 |
| U2.3 | Topografía torácica | — | B09, B12, B14, B17 | — |
| U2.4 | Región ventral del cuello | B01 | B08, B11, B14, B17 | G04 |
| U3.1 | Cavidad abdominal, pared, peritoneo | B01, B02, B05, B06, B07 | B09, B12, B15, B17 | G01, G04, G09 |
| U3.2 | Estómago | B03 | B09, B12, B15, B17 | G05 |
| U3.3 | Intestinos | B03 | B09, B12, B15, B17 | G05 |
| U3.4 | Hígado, páncreas, bazo | B03, B06 | B09, B12, B15, B17 | G05 |
| U3.5 | Topografía abdominal por especie + irrigación | B03, B06 | B09 (perro), B12 (equino), B15 (bovino), B17 (cerdo) | G09 |
| U4.1 | Cavidad pelviana | B01 | B10, B12, B13, B16, B17 | G01 |
| U4.2 | Riñones, ovarios, testículos, escroto, cordón | B05 | B09, B10, B12, B13, B15, B16, B17 | — |
| U4.3 | Vísceras pelvianas, genitales, mama | B05, B07 | B09, B10, B13, B16, B17 | — |
| U4.4 | Topografía pelviana + vasos | B06 | B10, B13, B16, B17 | G09 |
| U4.5 | SNA: organización | B07 | — | — |
| U4.6 | Simpático | B07 | — | — |
| U4.7 | Parasimpático | B07 | — | — |

Archivos: B01 = `dyce_B01_esqueleto_musculos.md`, B02 = `dyce_B02_boca_faringe_peritoneo.md`,
B03 = `dyce_B03_estomago_intestino_higado.md`, B04 = `dyce_B04_respiratorio.md`, B05 = `dyce_B05_urogenital.md`,
B06 = `dyce_B06_corazon_vasos.md`, B07 = `dyce_B07_nervios_sna_mama.md`, B08 = `dyce_B08_perro_cabeza_cuello.md`,
B09 = `dyce_B09_perro_torax_abdomen.md`, B10 = `dyce_B10_perro_pelvis.md`, B11 = `dyce_B11_caballo_cabeza_cuello.md`,
B12 = `dyce_B12_caballo_torax_abdomen.md`, B13 = `dyce_B13_caballo_pelvis.md`, B14 = `dyce_B14_rumiantes_cabeza_torax.md`,
B15 = `dyce_B15_rumiantes_abdomen.md`, B16 = `dyce_B16_rumiantes_pelvis_ubre.md`, B17 = `dyce_B17_cerdo.md`,
G01 = `getty_G01_peritoneo_pelvis.md`, G02 = `getty_G02_craneo_senos_hioides_atm.md`, G03 = `getty_G03_musculos_cabeza_dientes.md`,
G04 = `getty_G04_paredes_cuello_torax_abdomen.md`, G05 = `getty_G05_estomago_rumiante_higado_bazo.md`,
G07 = `getty_G07_nariz_laringe.md`, G09 = `getty_G09_arterias_bovino.md`.

Truco para no leer fichas enteras: cada ficha está organizada por `## U<id>`; se puede extraer solo la sección
del tema con `python -I tools/seccion.py U3.2` (junta esa sección de todas las fichas).
