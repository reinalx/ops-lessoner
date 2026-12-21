# Lessoner — operaciones (`ops-lessoner`)

Lessoner es una app personal para aprender inglés a partir de los errores. Este repo es la raíz del producto:
contiene la configuración común de Claude Code (skills, agentes, comandos y hooks) y, más adelante, lo transversal
como los despliegues. El código vive en dos repos independientes, clonados dentro e ignorados por git:

| Carpeta | Repo | Contenido |
|---|---|---|
| `mic-lessoner/` | `reinalx/mic-lessoner` | Backend, épicas, historias, diseño e issues `[BE]`, `[Diseño]` e `[Infra]`. |
| `spa-lessoner/` | `reinalx/spa-lessoner` | SPA e issues `[FE]`. |

Si falta alguno, `scripts/bootstrap.sh` los clona.

## Reglas para Claude

- Las reglas de cada repo están en su `CLAUDE.md` y su `CONTRIBUTING.md`, y mandan cuando trabajas en él. El flujo
  común (backlog, estados del tablero, ramas, PRs apiladas) está en el `CONTRIBUTING.md` de `mic-lessoner`.
- **Nunca mergees una PR ni escribas en `main`**, en ningún repo. El hook `.claude/hooks/guard-trunk.py` lo
  bloquea, también con `git -C <repo>` y `cd <repo> && …`; no intentes esquivarlo.
- **Cada cambio va en el repo al que pertenece**: rama, commits y PR en ese repo, nunca en `ops-lessoner`. Usa
  `git -C <repo>` o `cd <repo>`, y comprueba antes de cada commit en qué repo estás.
- **Issues padre en el tablero**: una historia o épica sigue a sus sub-issues (todas `Ready` → `Ready`, alguna empezada → `In progress`, todas en revisión → `In review`,
  todas `Done` → `Done`) y la
  mueve el workflow *Project status* (ver «Estado de las issues padre» en el `CONTRIBUTING.md` de `mic-lessoner`).
  El `[Diseño]` no es sub-issue de su historia, sino una issue aparte (label `design`) que bloquea la historia y
  sus `[BE]` y `[FE]` (*blocked by*): así no cuenta en el estado de la historia.
  No las muevas a mano. Si mueves una issue a mano porque el usuario te lo pide (p. ej. a `Ready`), lanza después
  `gh workflow run project-status.yml -R reinalx/<repo> -f issue=<nº>` para que su padre la siga.
- Los cambios de `ops-lessoner` siguen el mismo flujo: rama `<tipo>/<nº>-<slug>` y PR. La issue vive en
  `mic-lessoner` y se enlaza como `reinalx/mic-lessoner#<nº>`.

## Trabajo en paralelo

Las sesiones que orquestan agentes se abren en esta carpeta: Claude Code solo carga las skills y los agentes de
`.claude/` si la sesión empieza aquí, no dentro de un repo de código.

Dos pasos, cada uno solo cuando el usuario lo pida explícitamente:

1. `/especificar-historias <nº> [<nº>…]`: con las historias de usuario que indique el usuario, entrevista funcional
   historia a historia (él explica qué quiere, Claude propone y pregunta hasta acordarlo) y diseño incremental en
   Claude Design, pantalla a pantalla y partiendo de los diseños anteriores; con cada historia acordada y diseñada,
   un agente `lessoner-spec-writer` propone con OpenSpec sus subtareas y publica cada propuesta en su issue. Al
   final, Claude pasa a `Ready` las subtareas que el usuario apruebe en la sesión.
2. `/arrancar-ready`: la sesión que lo lanza (normalmente Opus) orquesta y reparte cada historia con subtareas en
   `Ready` a un agente `lessoner-worker` (Sonnet), que crea un worktree por subtarea en
   `<repo>/.claude/worktrees/<rama>`, se orienta con OpenLore y parte de la propuesta aprobada. Cuando termina, el
   orquestador revisa sus PRs contra la spec, con `ponytail-review` y contra el diseño, hace corregir lo que falle y
   solo entonces las marca como listas.

Que haya issues en `To refinement` o en `Ready` no es motivo para lanzarlas.

## OpenSpec y OpenLore

- Las skills y comandos de OpenSpec (`/opsx:*`) están aquí una sola vez, pero cada repo tiene su `openspec/`: ejecuta
  `openspec` desde dentro del repo o del worktree. `openspec update` regenera sus skills en el repo donde se
  ejecute; si lo haces, actualiza las de aquí y no las versiones en los repos de código.
- OpenLore indexa cada repo por separado: `openlore orient --json "<tarea>"` desde la copia principal del repo.
- **Para leer o localizar código usa OpenLore** (`orient`, `search_code`) y abre solo los fragmentos que indique: nada
  de volcar ficheros enteros con `git show` o `git grep` masivos, que gasta tokens sin necesidad. Si el índice está
  vacío u obsoleto, dilo y propón `openlore analyze`.
