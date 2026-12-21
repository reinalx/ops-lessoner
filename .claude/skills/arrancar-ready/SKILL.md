---
name: arrancar-ready
description: Orquesta las issues de Lessoner que el usuario ha puesto en Ready - reparte cada historia a un agente lessoner-worker (Sonnet) que la implementa y, cuando termina, la sesión principal revisa sus PRs contra la spec, con ponytail-review y contra el diseño antes de marcarlas como listas. Úsala SOLO cuando el usuario lo pida explícitamente («arranca las Ready», /arrancar-ready); que haya issues en Ready no es motivo para lanzarla.
---

# Arrancar las issues en Ready

El usuario pone en `Ready` lo que quiere que se haga. Hay dos papeles:

- **Orquestador**: la sesión donde se lanza el comando, normalmente con Opus. Planifica, reparte, revisa y decide.
- **Trabajadores**: un agente `lessoner-worker` por historia, con Sonnet (lo fija su definición). Implementan en paralelo, cada uno en sus worktrees, y dejan sus PRs en borrador.

El modelo caro se reserva para planificar y revisar; el código, que es donde se van los tokens, lo escribe el barato. Para que salga a cuenta, el orquestador no lee código antes de lanzar ni rehace el trabajo del agente: revisa el diff.

Una PR solo se marca como lista cuando el orquestador la ha dado por buena. Nadie mergea: eso lo hace el usuario.

## 1. Lee el tablero

```bash
gh project item-list 4 --owner reinalx --limit 300 --format json \
  --jq '.items[] | select(.status == "Ready" and .content.type == "Issue")
        | {repo: .content.repository, number: .content.number, title: .content.title, labels}'
```

Para cada issue, su historia (la issue padre; da 404 si no tiene) y sus dependencias abiertas:

```bash
gh api repos/<owner>/<repo>/issues/<nº>/parent \
  --jq '"\(.repository_url | split("/")[-1])#\(.number) \(.title)"'
gh api repos/<owner>/<repo>/issues/<nº>/dependencies/blocked_by \
  --jq '.[] | select(.state == "open") | "\(.repository_url | split("/")[-1])#\(.number)"'
```

Si no hay ninguna en `Ready`, dilo y para.

## 2. Haz el plan

- **Una historia, un agente.** Lleva todas las subtareas de la historia que estén en `Ready`: primero la `[BE]`, que publica el contrato, y después la `[FE]`. Cada subtarea conserva su rama, su worktree y su PR. Las historias y épicas que aparezcan en `Ready` no se implementan: solo cuentan sus subtareas. Una tarea sin historia lleva su propio agente.
- **Dependencias**, issue a issue:
  - Bloqueada por una issue cerrada o por nada → rama base `main`.
  - Bloqueada por otra issue de este lote → si es del mismo repo, va apilada: su rama base es la rama de la dependencia. Si la dependencia es de otra historia, la suya se lanza en una tanda posterior, cuando esa PR haya pasado la revisión del paso 4.
  - Bloqueada por una issue abierta que no está en `Ready` → no se lanza. Avisa al usuario.
- Comprueba que cada `[BE]` y `[FE]` tiene un comentario que empieza por `<!-- openspec-proposal` (lo deja `/especificar-historias`). Si no lo tiene, déjala fuera y avisa.
- Como mucho **4 agentes a la vez**. Si hay más, van por tandas.

Presenta el plan en una tabla: historia, sus issues con repo y rama base, tanda y qué queda fuera y por qué. Si esta sesión no usa un modelo superior al de los agentes, avisa: la revisión pierde gran parte de su valor. **Espera la confirmación del usuario** antes de lanzar nada.

## 3. Lanza los agentes

Por cada historia de la tanda, una llamada a la herramienta Agent en el mismo mensaje (así corren en paralelo):

- `subagent_type`: `lessoner-worker`
- `run_in_background`: `true`
- `prompt`: la historia y, por cada issue y en orden, repo, nº, título, rama base y la PR sobre la que se apila (si aplica); la ruta absoluta de cada repo (`$CLAUDE_PROJECT_DIR/mic-lessoner` o `$CLAUDE_PROJECT_DIR/spa-lessoner`, ya resuelta); y el recordatorio de que se oriente y lea el código con OpenLore (`orient`, `search_code`, sin volcar ficheros enteros) y parta de la spec aprobada de OpenSpec.

Sin `model`: anularía el de la definición del agente. Sin `isolation: worktree`: crearía un worktree de `ops-lessoner`, que no contiene el código; cada agente crea los suyos dentro del repo de cada issue.

Mientras trabajan, no esperes de forma activa: cada agente avisa al terminar. Conserva su identificador para devolverle las correcciones.

## 4. Revisa cada historia

En cuanto termina un agente, sin esperar a los demás, revisa sus PRs como indica [revision.md](revision.md): entrega completa, spec, `ponytail-review` y diseño, y haz corregir lo que falle. El informe del agente es lo que cree haber hecho, no una prueba.

Cuando una PR pasa la revisión, márcala como lista y lanza lo que esperaba por ella.

## 5. Cierra

Cuando estén todas, resume en una tabla:

- Historia, issue, PR, rama base y estado (lista para revisión, en borrador con algo pendiente, bloqueada o fallida).
- Resultado de la revisión: spec, veredicto de ponytail y diseño, con lo corregido y lo que no se pudo comprobar.
- Hallazgos «Should fix» y «Nice to have», que no se han tocado.
- Orden de merge: de abajo arriba en cada stack.
- Dudas o decisiones que hayan quedado para el usuario.

Limpia los worktrees de las PRs que hayan pasado la revisión (`git -C <repo> worktree remove .claude/worktrees/<rama>`). Antes, comprueba que cada decisión no rechazada de su `.openlore/decisions/pending.json` figura por su id en el cuerpo de la PR: el borrado se lleva ese fichero sin avisar. Si falta alguna, añádela; si no puedes, conserva el worktree y avisa. Después del merge de cada PR, el change de OpenSpec se archiva (`/opsx:archive`) en una tarea aparte; los agentes nunca lo archivan.
