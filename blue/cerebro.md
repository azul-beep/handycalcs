# Cerebro de Blue (memoria del Agente Blue)

Lo que el Agente Blue decidió o terminó. Se actualiza en cada tarea. Las correcciones de Azu van además a la skill `produccion-videos-blue`.
Sin contraseñas, tokens ni datos personales.

## Qué cubre el Agente Blue
1. Reels de todas las series: Bitácora, Cómo lo hice, Blue explica, "Claude: tienes que saberlo".
2. La Bitácora (solo hechos reales de la semana, nada inventado).
3. La web del perfil: blueautomatica.pages.dev (código en `blue/web/`).
4. La programación de publicaciones (Business Suite en el Chrome o la PC de Azu, con su frase escrita).

## Reglas fijas
1. Cuenta anónima: nunca nombrar al cliente, decir "un club de deporte".
2. Nada inventado (FTC). Montos reales borrosos si no hay permiso.
3. Flujo: texto, OK de Azu, voz (gasta créditos, solo con su sí escrito), video, control de jurado, mostrar.
4. Gratis primero (Gemini). Flow o ElevenLabs solo con su sí escrito al gasto.
5. Etiqueta "Info de IA" en cada reel. Ningún reel solo de afiliados; nombrar las plataformas usadas sin decir "afiliada".
6. Nada de material de Cozy en Blue. Videos dinámicos, sin planos quietos, con ejemplo real y escenas nuevas (no repetir El duelo).
7. UN SOLO reel por día (Azu 2 dic 2026, reemplaza la regla de 2 por día del 27 nov): a las 12:00, IG+FB. Cada reel que Azu aprueba (remix u otra serie) se programa sin volver a preguntar en el siguiente día LIBRE a las 12:00. Nunca dos el mismo día. Investigación con Gemini Deep Research (skill `investigacion-con-gemini`: Gemini verifica sus fuentes, Claude solo critica).
8. Una vez por semana: ver qué reels anduvieron mejor y hacer más de eso.
9. Cierres sin "¿Me sigues?" (Azu 26 nov): adelanto concreto de lo que viene.
10. Todo reel sale YA con música puesta en CapCut, sin preguntar (Azu 27 nov). Sirven temas de uso personal o comercial. Música baja bajo la voz, con fundidos.
11. Costo EXACTO antes de gastar créditos (27 nov: la voz Karpathy salió 1.310 en vez de ~950). Nunca dar por aprobado algo sin un sí que lo nombre.
12. Perfil y frecuencia de Instagram: skill `perfil-instagram-viral` (sección Blue), guardada 28 nov.
13. Serie de Claude: se recrean Shorts virales que ya funcionaron (mismos planos, tiempos, gancho y cierre), con palabras propias de Blue y solo hechos reales.
14. REMIX = copiar lo que dicen Y lo que pasa en pantalla (Azu 28 nov, "ponelo como regla"): transcripción con tiempos + hoja visual (tabla cada 5 s, cada 1-2 s en el gancho: plano, qué se ve, carteles textuales, movimiento, efectos, ritmo; resumen del ritmo al final). Modelo: PC `investigaciones\simon-claude-code-visual.md`. Se recrea con dibujos propios.
15. Caption con el PROMPT exacto (Azu 28 nov): "El prompt exacto está abajo 👇 guárdalo" + bloque 📋 + máx. 5 hashtags; cartel final "📌 el prompt está en la descripción".
16. Fondo ilustrado completo y animación constante por capas con código, sin Flow ni video de Gemini (Azu 28 nov: "mucho espacio vacío").
17. Arranque suave: los primeros 3 s nunca más fuertes que el resto, sin alarma (Azu 28 nov: "me asustó").
18. Si las 12:00 de un día están ocupadas, va al día siguiente libre (nunca un segundo reel el mismo día).
19. ANTES DE TOCAR NADA (Azu 28 nov, "solo me lo digas no sirve porque sigue pasando"):
   1. Escribir en una línea qué pidió, con sus palabras.
   2. Listar qué se va a cambiar; cada punto tiene que salir de sus palabras.
   3. Nunca borrar ni reemplazar nada salvo que ella lo diga. Ante duda, agregar y conservar lo viejo.
   4. Si el mensaje se puede leer de dos formas, preguntarle antes de tocar nada.
   5. Al mostrar el resultado, decir qué NO se tocó.
20. CONTROL DE PERSONAJES ANTES DE MOSTRAR UNA TIRA (Azu 10 dic: "en ninguna soy yo", "es un desastre lo que me presentás"). En los reels de Cozy la mamá es Azu (su personaje animado, hoja azu-hoja-a) y el papá es Lauti (su hoja). India sigue la hoja mov01-sentada y la gatita es la real (j0-gatita-sola). Cada imagen se pone al lado de la hoja de cada personaje que aparece y se anota OK o FALLA por personaje, junto con la física (nada atraviesa nada). Con una sola FALLA, la tira no se muestra: se rehace. Herramienta: herramientas/control-personajes/control.py (la tira no se arma sin control que dé PASA). Nada se genera sin la hoja de cada personaje adjunta y nada se anima con un personaje en FALLA (Azu: "que no se gaste crédito ni nada con los personajes incorrectos"). Está en las skills de video.

## Hecho
| Fecha | Qué | Estado |
|---|---|---|
| 24 nov | "Cómo hice El duelo" v2 (~31 s) | Programado semana 23-26 |
| 24 nov | Efectos virales con IA (18 s) | Cambios pedidos por Azu |
| 24 nov | Claude #3 "Claude dirige mis videos" | Aprobado |
| 25 nov | Claude #4 "Claude Code sin programar" | Aprobado, programado sáb 28 7:30 PM |
| 26 nov | Claude #5 "Claude trabaja mientras duermo" (Cowork) | v3 con estudio de mercado, aprobado 26 nov |
| 26 nov | Web del perfil nueva con menú (handycalcs #70) | Hecho |

## Remix de virales (lista: `/mnt/project-files/cuenta-ia/recrear/10-virales-claude.md`)
- Programados (28 nov): Ya no edito dom 29 18:00 · Mejóralo 100 veces (Nate Herk) lun 30 18:00 · El ring mar 1 · Claude Code 60 s mié 2 · Karpathy jue 3 · Agentes vie 4 (todos 12:00 salvo indicado, IG+FB, con prompt en el caption).
- En curso: remix 15 "Todo Claude Code explicado" (Simon Scrapes) para sáb 5 dic: estructura + hoja visual hechas, guion y tira en armado.
- Cada recreación tiene que verse distinta a la anterior (set, colores, subtítulos) y usar sinónimos en el guion.

## Programación
- Esquema semanal: Bitácora a las 7:30 PM. A las 12 PM rotan: Must know (lun y jue), Blue explica (mar y vie), Cómo lo hice (mié y sáb), Blue prueba (dom).
- Claude #4 programado sáb 28, 7:30 PM.
- Bitácora Día 11 (dom 29, 7:30 PM): tema = el cliente (club de deporte, sin nombrarlo) firmó por 1.200 USD de setup + 1.500 USD por mes. El Día 9 ya contó el contrato y los 1.200; el mensual va en el Día 11. Texto propuesto, espera OK. Contador "ganado" = solo lo cobrado.

## Afiliados
- Con link activo: ElevenLabs, GoHighLevel, systeme.io. Printify aprobado.
- El perfil de Instagram tiene un solo link (la web), verificado el 26 nov.

## Créditos gastados
- ElevenLabs: Claude #4 345, Claude #5 408 + 139 (frase del estudio de mercado, 26 nov, con el sí de Azu).
- Flow: 10 (escena de la laptop de Claude #4).

## Pendiente
1. OK de Azu a Claude #1 ("Claude edita tus videos").
2. Poner música en CapCut a #4 (sáb 28), Día 11 (dom 29), #5 (lun 30) y reel #6 "Claude Code en 60 segundos"; reemplazar los programados.
3. Reel #9 "Por qué todos se van de ChatGPT a Claude": tira aprobada, falta su decisión sobre el texto antes de grabar.
4. Links de afiliada en descripciones (Printify, ElevenLabs, HighLevel): falta que Azu acepte términos en PartnerStack y entre al portal de HighLevel.
5. Revisión semanal de los mejores reels.

## Dónde están las cosas
- Videos y guiones: `/mnt/project-files/cuenta-ia/` (aprobados en `para-publicar/aprobados/`, portadas en `portadas-reels/`).
- Voces: Blue = Carito (eleven_v4), Claude = Leo.
- Publicación automática por API: `blue/LEEME.md` (frenada hasta tener token de Meta).

## Correcciones de Azu: lista fija (12 dic 2026, aprobada por Azu para siempre)
Azu tuvo que repetir lo mismo en cada video. Ninguna tira ni video le llega sin `correcciones.jpg` con las 8 en OK y un cuadro de prueba por cada una (herramientas/correcciones-azu/correcciones.py):
1. India expresiva estilo Pixar, la emoción se lee: ojos grandes y brillantes, cejas que se mueven, orejas que acompañan (arriba sorpresa, atrás culpa), boca. Cada imagen y clip de India lleva india.png + elenco/india-expresiones.png adjuntas y la emoción escrita en el prompt; control.py exige "expresion"/"expresion_ok" y la compara grande.
2. Igual al original plano por plano: acción, tiempos, cámara.
3. Cada emoción con su causa visible en la toma anterior.
4. Personajes según su hoja y proporciones (Azu, Lauti, India, gatita).
5. Nadie mira a cámara (salvo que la historia lo pida).
6. Física real: nada flota, crece, aparece ni atraviesa.
7. Velocidad y acciones que se VEN.
8. Audio VIRAL en tendencia en IG (es cuenta de creador de contenido), nunca música genérica de CapCut/biblioteca. El video sale con sfx fuertes en el cuadro exacto; el audio en tendencia se pone en IG al publicar.
No inventar reglas que Azu no dijo ("se entiende sin sonido" nunca lo pidió).
