# Transiciones del reel de referencia (para aprender)

- Link: https://www.instagram.com/reel/Dgcp7JYKASC/
- Cuenta: @framesbywinnie ("Winnie | Cinematic Diary"), subido el 2026-12-02. 430 likes y 4 comentarios al 2026-12-03.
- Video: 10,17 s, 24 fps (244 cuadros), 1620x1080. Es horizontal 3:2, no vertical.
- Caption (traducido): "día 15 aprendiendo cine 🤎 / 3 formas de que tus cortes no se noten: / 01 / match cut: terminá en una forma y empezá en la misma forma / 02 / cortá en movimiento: cortá a mitad del movimiento y dejá que la acción te lleve / 03 / tapá el lente: dejá que algo llene el cuadro y después revelá / los mejores cortes son los que no notás. ¿cuál viste?" + #learningcinematic #cinematicvideo #matchcut #videoediting
- Estética: tonos cálidos y oscuros (marrón, crema), ropa de lana, poca luz. Texto chico con letra serif fina. Abajo al centro va "01 / Match cut", "02 / Cut on motion" y "03 / Cover the lens", y cada texto aparece y se va con un fundido de ~0,2 s.
- No hay transiciones de efecto (whoosh, zoom, giro, glitch). Todos son cortes secos. El truco está en filmarlos para que el corte no se note.

## Cómo lo medí
1. Detección de escena con ffmpeg (`select='gt(scene,0.06)'`). Encontró cortes en 2,333 / 4,167 / 4,875 / 6,000 / 6,958 s.
2. Para cada corte armé una hoja con 5 cuadros seguidos (2 antes, el corte y 2 después) en `hojas/`.
3. El sonido lo miré con un espectrograma de ffmpeg (no hay voz).

## Transición 1: match cut (plato → reloj)
- Hoja: `transicion-1-match-cut.jpg` (cuadros 54-58)
- Segundo: 2,333 (cuadro 56). Corte seco, de 1 cuadro.
- Qué pasa: plano cenital de un plato crema redondo que sostienen dos manos. En los últimos 2-3 cuadros las manos sueltan el plato y se abren hacia afuera. Corta a un reloj redondo naranja/rojo sobre la misma mesa de madera, con el mismo tamaño y en el mismo lugar del cuadro.
- Qué lo motiva: la FORMA. El círculo queda en el mismo lugar y del mismo tamaño, así que el ojo sigue el círculo y no ve el corte. Que las manos se vayan justo antes deja el cuadro "limpio" para el cambio.
- Sonido: justo en el corte la música pasa de unas notas sueltas a la pista completa. En el espectrograma se ve como un bloque de energía en todas las frecuencias desde 2,33 s. El corte cae en el "drop". No hay whoosh.
- Texto: el título "3 ways to make your cuts invisible" se apaga entre 2,0 y 2,2 s. "01 / Match cut" aparece después del corte.
- Cómo se hace:
  - Filmación: los dos planos con la cámara fija en el mismo lugar y el objeto redondo en el centro.
  - CapCut: sin transición. Poné el clip 2 pegado al 1 y cortá el 1 justo cuando las manos salen. En el clip 2, con Ajustar/Transformar (escala y posición), hacé que el círculo coincida con el del clip 1. Para comparar, bajale la opacidad al clip 2 un momento, después volvela a 100.
  - ffmpeg: `trim` a los cuadros exactos + `scale`/`crop` en el segundo clip para que el círculo calce, y `concat`.

## Transición 2: corte de sección en movimiento (reloj → cortina)
- Hoja: `transicion-2-cut-on-motion-reloj-cortina.jpg` (cuadros 98-102)
- Segundo: 4,167 (cuadro 100). Corte seco, de 1 cuadro.
- Qué pasa: del reloj quieto pasa a un plano oscuro de una mano que ya agarra el borde de una cortina, con luz de ventana en una franja.
- Qué lo motiva: el plano nuevo arranca con el movimiento ya empezado (la mano tirando), no quieto. Así hay acción desde el primer cuadro.
- Sonido: el corte cae sobre la pulsación de la música (golpes parejos todo el video). No hay efecto aparte.
- Texto: "01 / Match cut" se apaga antes y "02 / Cut on motion" aparece a los ~0,1 s del corte.
- CapCut: corte seco. Cortá el clip 2 para que empiece unos cuadros después de que la mano empezó a moverse.

## Transición 3: cut on motion (cortina → sillón)
- Hoja: `transicion-3-cut-on-motion-cortina-sillon.jpg` (cuadros 115-119)
- Segundo: 4,875 (cuadro 117). Corte seco, de 1 cuadro.
- Qué pasa: a mitad del tirón de la cortina (la ventana se va abriendo) corta a un brazo con suéter que se mueve sobre una manta pied-de-poule, en la misma dirección.
- Qué lo motiva: el MOVIMIENTO. Se corta a mitad del gesto y el gesto sigue en el plano siguiente con la misma dirección y velocidad, así que el ojo sigue la acción y no ve el corte.
- Sonido: sobre la pulsación de la música, sin whoosh.
- Cómo se hace:
  - Filmación: los dos movimientos van en la misma dirección (los dos hacia el mismo lado).
  - CapCut: corte seco. Cortá el clip 1 en el medio del movimiento (no al final) y empezá el clip 2 también en el medio del suyo. Mirá cuadro por cuadro que la velocidad sea parecida. Si el clip 2 es más lento, Velocidad > Normal un poco más rápido.
  - ffmpeg: `trim` en cuadros exactos (con `setpts` si hay que acelerar) y `concat`.

## Transición 4: corte de sección (sillón → zócalo)
- Hoja: `transicion-4-corte-a-zocalo.jpg` (cuadros 142-146)
- Segundo: 6,000 (cuadro 144). Corte seco.
- Qué pasa: del sillón pasa a un plano bajo y quieto de un zócalo blanco con piso de madera. Es el plano "vacío" que prepara la transición 5. "02" se apaga y "03 / Cover the lens" aparece.
- No es una transición invisible: es el cambio de capítulo, en el pulso de la música.

## Transición 5: cover the lens (tapar el lente y revelar)
- Hojas: `transicion-5-cover-the-lens.jpg` (cuadros 165-169, el corte) y `transicion-5-cover-the-lens-completa.jpg` (cuadros 150 a 210, uno cada 4, todo el movimiento)
- Segundo del corte: 6,958 (cuadro 167). Corte seco, pero la transición entera dura ~2,4 s.
- Qué pasa, paso a paso:
  1. De 6,0 a 6,4 s: zócalo quieto.
  2. De 6,5 a 6,9 s: un animal blanco y peludo (parece perro o gato) cruza pegado al lente de izquierda a derecha, fuera de foco, y llena todo el cuadro (cuadros 158-166).
  3. En 6,958 s, con el cuadro tapado, corta a negro total. Es el comienzo del plano siguiente, con algo oscuro pegado al lente.
  4. De 7,2 a 8,7 s: eso oscuro se corre en diagonal y revela una ventana con árboles, primero muy borrosa. Entre 8,3 y 8,75 s hace foco.
  5. De 8,75 a 10,1 s: ventana en foco, quieta. Fin.
- Qué lo motiva: el OBJETO QUE TAPA. Cuando el cuadro está lleno no hay nada para comparar, así que el corte no se ve. El plano nuevo arranca también tapado y se destapa (revelación), con un cambio de foco al final (rack focus).
- Sonido: el corte no tiene golpe propio. La música sigue con su pulso y en 9,7 s hay un último golpe fuerte de cierre.
- Cómo se hace:
  - Filmación: en el plano A, algo pasa muy cerca del lente (mano, mascota, manta, persona). El plano B arranca con la mano o la tela tapando el lente y la saca despacio. Con desenfoque manual al principio, se hace foco después.
  - CapCut: corte seco en el cuadro donde A está 100 % tapado. B empieza en su cuadro tapado. Si no hay un cuadro 100 % tapado, ponele a la unión una transición "Mezcla" (Mix o Dissolve) muy corta, de 2-3 cuadros. El foco borroso → nítido se puede simular con Efectos > Desenfoque, con keyframes de intensidad que bajen a 0.
  - ffmpeg: `trim` en cuadros exactos + `concat`. El rack focus simulado sería `boxblur` con intensidad que baja con el tiempo (por ejemplo, partir el clip en tramos con blur decreciente, o `gblur` con `sendcmd`).

## Música y ritmo
- Sin voz. Una pista instrumental con pulso marcado (golpes cortos y parejos, que se ven como rayas verticales en el espectrograma). Hasta 2,33 s son notas sueltas. Desde el match cut entra la pista completa. Cierra con un golpe en 9,7 s.
- 5 cortes en 10 s, uno cada ~1,2-2,4 s, todos en el pulso de la música.
- Cero efectos de transición y cero zooms de edición. Todo el movimiento viene de lo filmado: manos, cortina, mascota, cambio de foco.

## Para aplicar en nuestros reels
1. Match cut: terminar un plano en una forma (taza, plato, pantalla redonda) y empezar el otro con la misma forma en el mismo lugar.
2. Cortar a mitad de un gesto y seguir el gesto en el plano siguiente, en la misma dirección.
3. Tapar el lente con algo (mano, India pasando, manta) y arrancar el plano siguiente destapando.
4. El primer cambio grande cae en el drop de la música.
