# Control de personajes (obligatorio antes de entregar cualquier tira)

Azu, 10 dic: "en ninguna soy yo", "las instrucciones te las salteás siempre". Por eso este control no depende de acordarse: `tira.py` NO arma la tira si el control no dio PASA con las mismas imágenes.

1. ANTES de generar: anotar en control.json qué personajes van en cada imagen y adjuntar a Gemini la hoja de cada uno.
2. Elenco de Cozy: India (mov01-sentada), la gatita real (j0-gatita-sola / gatita-hoja-a), mamá = Azu (azu-hoja-a), papá = Lauti (su hoja). Copias en handycalcs `tmp-referencia-cozy7/refs/`.
3. DESPUÉS de generar: mirar cada imagen al lado de cada hoja y escribir por personaje "OK" o "FALLA: motivo", y "fisica" (nada atraviesa nada).
4. `python3 control.py <carpeta-del-reel> control.json` → arma `control.jpg`. Si da NO SE ENTREGA, se rehace la imagen y se vuelve a correr.
5. Recién con PASA: `python3 tira.py <carpeta> spec.json`. La tira se entrega SIEMPRE con su `control.jpg` al lado.
6. Ningún clip se anima (ni Gemini video ni Flow) mientras una imagen tenga un personaje en FALLA. Ninguna imagen se genera sin la hoja de cada personaje adjunta (Azu 10 dic: "que no se gaste crédito ni nada con los personajes incorrectos").
