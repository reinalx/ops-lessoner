# Fase de diseño de una historia

Se hace con la propuesta funcional ya acordada y antes de lanzar el `lessoner-spec-writer`: el código depende del
diseño. Solo para historias bloqueadas por un `[Diseño]` abierto (issue con el label `design`, enlazada con
*blocked by*, no como sub-issue); si no tiene, sáltala.

El objetivo es avanzar **de forma incremental y gastando pocos tokens**: una pantalla cada vez, partiendo de lo que ya
existe, y sin rehacer lo aprobado.

## Dónde vive el diseño

Todo va en el canvas de Claude Design **«Lessoner · Sistema visual»**
(<https://claude.ai/artifact/CVzRGUQR8CjVmzo24NzwjD>), nunca en uno nuevo:

- Página sin `page` (la primera, «Sistema visual»): fundamentos, `Componentes.dc.html`, `MovilInicio`, `MovilHoja`,
  `Escritorio` e `Icono`. Es la referencia; no se toca salvo que el usuario apruebe añadir un componente reutilizable.
- **Una página por historia** (`pages`: `{"id": "h<nº>", "name": "#<nº> <título corto>"}`), con sus mesas de
  trabajo `H<nº>-<pantalla>-movil.dc.html` y `H<nº>-<pantalla>-escritorio.dc.html`. Si `pages` está vacío, añade antes
  `{"id": "sistema", "name": "Sistema visual"}` como primera página.

Para editar el canvas, sigue las instrucciones de su tipo que devuelve el `read` del Artifact (léelas una vez por
sesión, junto con `artifact-type/reference/format.md`). Sin verificar ni volver a leer lo publicado.

## 1. Propuesta de diseño, en texto

Antes de dibujar nada, a partir de la propuesta funcional:

- **Pantallas y estados**: la lista de pantallas o piezas (hoja inferior, diálogo, aviso) en el orden del recorrido,
  con los estados que apliquen (carga, vacío, error, éxito).
- **Qué se reutiliza** de los componentes base y de historias anteriores, y **qué es nuevo**.
- **Escritorio**: en qué pantallas cambia la disposición respecto al móvil; las demás no necesitan mesa de escritorio.

Pide confirmación de la lista y del orden con `AskUserQuestion` o en texto. Es barato corregir aquí.

## 2. Una pantalla cada vez

Para cada pantalla de la lista, en orden:

1. **Lee solo lo necesario**: `project/Componentes.dc.html` (una vez por sesión) y la mesa de trabajo más parecida
   (de la página base o de una historia anterior). No leas el canvas entero.
2. **Dibuja la versión móvil** (390 × 844) reutilizando los componentes y el marcado de esas referencias: colores,
   tipografías, espaciados y radios del sistema, nada inventado. Los estados se dibujan solo donde cambian algo
   visible, como variantes pequeñas junto a la pantalla, no como pantallas completas repetidas.
3. **Publica solo esa mesa de trabajo** (y el índice si la añades) y enseña el enlace con dos o tres líneas de lo que
   has decidido.
4. **Pregunta lo que cambia la experiencia**: colocación de la acción principal, qué se ve primero, cómo se confirma
   o se deshace algo, textos clave. Con `AskUserQuestion` (como mucho 4 por ronda, la recomendada primera) para lo
   cerrado; el usuario también puede comentar sobre el canvas.
5. **Itera sobre esa mesa de trabajo** cambiando solo lo pedido, hasta que la apruebe. Después, la siguiente.

Al terminar el móvil, dibuja las mesas de escritorio (1280 px, `expand: "fill"`) de las pantallas en las que cambia
la disposición, partiendo de `Escritorio.dc.html`, con el mismo ciclo.

Si una pantalla introduce un componente que se va a repetir en otras historias, propón al usuario añadirlo a
`Componentes.dc.html`; solo con su aprobación.

## 3. Publica lo aprobado

1. En el `[Diseño]`: sustituye «_Enlace de Claude Design pendiente._» por el enlace al canvas, la página
   `#<nº>` y la lista de mesas de trabajo, y marca los puntos de su definición de hecho que se cumplen
   (`gh api -X PATCH repos/reinalx/mic-lessoner/issues/<nº> -F body=@<fichero>`).
2. Añade un comentario en el `[Diseño]` que empiece por `<!-- design: <nº> -->` con las decisiones de diseño de la
   iteración (pregunta → respuesta), igual que en la propuesta funcional.
3. Añade el enlace al diseño en la historia, sin tocar su parte funcional.
4. Cierra el `[Diseño]` (`gh issue close <nº> -R reinalx/mic-lessoner`): pasa solo a `Done` y desbloquea la historia
   y sus subtareas. Como no es sub-issue de la historia, no cambia su estado.
