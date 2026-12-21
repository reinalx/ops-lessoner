# Revisión del orquestador

Se hace por historia, con las PRs que ha dejado su `lessoner-worker` en borrador, y en este orden: si algo no está
entregado o no cumple la spec, no tiene sentido mirar lo demás todavía. Trabaja sobre el diff de cada PR contra **su
rama base** (`gh pr diff <n> -R <owner>/<repo>`) y abre solo el código que haga falta para entenderlo.

## 1. Entrega completa

- La PR tiene código y no solo el commit de inicio o la propuesta: `gh pr view <n> -R <owner>/<repo> --json files`.
- Su worktree no tiene cambios sin commitear ni commits sin subir: `git -C <worktree> status -sb`. El gate de OpenLore
  ya dejó una vez el código fuera de PRs que parecían terminadas.
- La CI de la PR está en verde (`gh pr checks <n> -R <owner>/<repo>`). Si aún corre, sigue con lo demás y míralo al
  final.

## 2. Contra la spec

La referencia es la propuesta **aprobada**: el último comentario `<!-- openspec-proposal: … -->` de la issue, no lo que
diga la PR. En una tarea suelta sin propuesta, es el cuerpo de la issue: comprueba su alcance punto por punto. En las
demás, comprueba:

- Que `openspec/changes/<nº>-<slug>/` coincide con ese comentario, salvo las casillas marcadas de `tasks.md`.
- Cada requisito y cada escenario de sus specs, uno a uno: dónde se cumple en el código y qué test lo cubre.
- Cada tarea de `tasks.md` marcada como hecha: que lo está.
- Los criterios de aceptación de la historia que tocan a esa subtarea.
- Que la `[FE]` usa el contrato que publica la `[BE]`: `openapi.yml` sincronizado y sin editar a mano.
- Que no hay nada fuera del alcance aprobado.

Lo que falte, sobre o difiera se corrige.

## 3. ponytail-review

Ejecuta la skill `ponytail-review` sobre el diff de cada PR contra su rama base. Los «Must fix» se corrigen; los
«Should fix» y «Nice to have» solo se informan. Las normas del proyecto mandan sobre las de Ponytail (por ejemplo, las
de comentarios en el código).

## 4. Contra el diseño (PRs `[FE]`)

La SPA cumple el diseño aprobado al 100 %: cualquier diferencia visible se corrige, por pequeña que sea. Se compara la
pantalla real con la mesa, las dos **dibujadas**; leer el código no basta.

1. **Las mesas**: el `[Diseño]` que bloquea la issue enlaza su página del canvas y lista sus mesas, y su comentario
   `<!-- design: <nº> -->` recoge las decisiones. Dibújalas en local como explica «Mirar las mesas» de
   [diseno.md](../especificar-historias/diseno.md), con `--imagen`.
2. **La pantalla real**, desde el worktree de la `[FE]` y con un entorno propio. Las migraciones de una rama sin mergear
   romperían la base de datos local del usuario, así que nunca se usan su base de datos `lessoner`, su `.env.local` ni
   los puertos 8080 y 5173:
   - Base de datos: `make db` y `docker exec lessoner_postgres createdb -U lessoner lessoner_review_<nº historia>`.
   - Backend: el jar del worktree de la `[BE]` (`boot/target/`) o, si la historia no tiene, uno compilado de
     `origin/main` en un worktree temporal (`./mvnw verify -DskipTests`): el de la copia principal puede ser antiguo. Se
     arranca con `SERVER_PORT=<puerto libre>`,
     `DB_URL='jdbc:postgresql://localhost:5432/lessoner_review_<nº historia>?currentSchema=lessoner'`,
     `LESSONER_SECURE_COOKIES=false` y `LESSONER_AUTH_USERNAME`, `LESSONER_AUTH_PASSWORD_HASH` y
     `LESSONER_AUTH_OWNER_ID` de prueba, generados para esta revisión como hace el `Makefile`.
   - SPA: `API_PROXY_TARGET=http://localhost:<puerto> npm run dev -- --port <puerto libre> --strictPort`.
3. **Mesa a mesa y estado a estado** (carga, vacío, error, éxito, hojas, avisos), en el navegador a 390 × 844 y, donde
   haya mesa de escritorio, a 1280 px. No uses el simulador de iOS. Pon en la app los mismos datos que enseña la mesa y
   compara: textos literales, orden y presencia de cada elemento, tipografía, color, espaciado, radios, iconos y
   movimiento. En lo que no se distinga a simple vista, compara los estilos calculados con los valores de la mesa.
4. Anota los estados de la app que no tienen mesa: se informan, no se dan por buenos ni se rediseñan.
5. Al acabar la revisión de la historia, para lo que has arrancado y borra el worktree temporal y la base de
   datos `lessoner_review_<nº historia>` (y solo esa).

Si una mesa o un estado no se ha podido comparar, la PR no cumple este punto: dilo.

## 5. Corregir

Junta los hallazgos en **una sola lista** por historia, cada uno con su PR, `fichero:línea`, qué se espera (escenario,
mesa o caso que falla) y qué hay ahora. Después:

- **Lo normal**: devuélvesela al mismo agente con `SendMessage`. Ya conoce el código y usa el modelo barato.
- **Un retoque de pocas líneas**: hazlo tú en su worktree, con las verificaciones del repo en verde, commit y push a la
  misma PR. Nunca a la vez que el agente.
- **Si tras dos rondas sigue sin quedar**, termínalo tú en su worktree.
- **Si la spec y el diseño se contradicen**, o la corrección cambia el comportamiento aprobado, no elijas: la PR se
  queda en borrador y se lo preguntas al usuario.

Vuelve a comprobar cada hallazgo corregido y lo que la corrección haya podido tocar, no la revisión entera. Si cambia
una PR con otras apiladas encima, rebásalas sobre ella (`git rebase`) y súbelas con `git push --force-with-lease`.

## 6. Dar por buena la PR

Con todos los puntos cumplidos y la CI en verde, añade al cuerpo de la PR, antes de la línea final de Claude Code, una
sección `## Revisión`: spec, veredicto de ponytail, diseño, lo corregido y lo que no se pudo comprobar. Se edita con
`gh api -X PATCH repos/<owner>/<repo>/pulls/<n> -F body=@<fichero>`. Después, `gh pr ready <n> -R <owner>/<repo>`: el
tablero pasa la issue a `In review` solo.

Si algo no se cumple o no se ha podido comprobar, la PR se queda en borrador y va al resumen con el motivo.
