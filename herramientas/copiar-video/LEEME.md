# Copiar un video cuadro por cuadro (versión gratis)
Herramientas de la skill `copiar-video-cuadro-por-cuadro`. Solo usan python3 + numpy + Pillow + ffmpeg (nada pago, sin OpenCV).
1. `python3 cortes.py video.mp4 --json cortes.json`: cortes al cuadro exacto + "entradas" (algo aparece en una zona).
2. `python3 cuadros.py video.mp4 --cortes cortes.json --out carpeta`: hojas de cuadros seguidos en cada corte/entrada (o `--en 2.5,7.1`).
3. `python3 comparar.py original.mp4 copia.mp4 --out carpeta`: duración, cortes que faltan/sobran/corridos (en cuadros), desfase del sonido, parecido por segundo y hoja lado a lado de los peores momentos.
Probado 3 dic 2026 con 3 reels reales (DgcV, Dfgr y el remix B vs su original).
