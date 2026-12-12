# Control de personajes (obligatorio antes de entregar cualquier tira)

Azu, 10 dic: "en ninguna soy yo", "las instrucciones te las salteás siempre". Por eso este control no depende de acordarse: `tira.py` NO arma la tira si el control no dio PASA con las mismas imágenes.

1. ANTES de generar: anotar en control.json qué personajes van en cada imagen y adjuntar a Gemini la hoja de cada uno.
2. Elenco de Cozy: India (mov01-sentada), la gatita real (j0-gatita-sola / gatita-hoja-a), mamá = Azu (azu-hoja-a), papá = Lauti (su hoja). Copias en handycalcs `tmp-referencia-cozy7/refs/`.
3. DESPUÉS de generar: mirar cada imagen al lado de cada hoja y escribir por personaje "OK" o "FALLA: motivo", y "fisica" (nada atraviesa nada).
4. `python3 control.py <carpeta-del-reel> control.json` → arma `control.jpg`. Si da NO SE ENTREGA, se rehace la imagen y se vuelve a correr.
5. Recién con PASA: `python3 tira.py <carpeta> spec.json`. La tira se entrega SIEMPRE con su `control.jpg` al lado.
6. Ningún clip se anima (ni Gemini video ni Flow) mientras una imagen tenga un personaje en FALLA. Ninguna imagen se genera sin la hoja de cada personaje adjunta (Azu 10 dic: "que no se gaste crédito ni nada con los personajes incorrectos").

## Cambio 12 dic (Azu: el reel 7 pasó el control con una mamá que no era Azu y un Lauti de cabeza gigante)
Por qué falló: el control mostraba el cuadro entero en chico (420 px de alto) y el OK lo escribía quien revisaba; la cara no se veía de verdad y nada medía proporciones.
Ahora es obligatorio en cada imagen:
- "caras": {"Azu": [x0,y0,x1,y1], ...} en fracciones de la imagen, para CADA personaje. El control pone esa cara grande (300 px) al lado de la cara de la hoja (elenco/caras.json) y se compara ahí.
- Personas de cuerpo entero: "cuerpo": {"Lauti": [y_arriba_cabeza, y_menton, y_pies]}. Si cabeza/cuerpo se aleja más de 30% de la hoja (Azu 0,153; Lauti 0,162), falla solo.
Sin "caras" el control no pasa.
