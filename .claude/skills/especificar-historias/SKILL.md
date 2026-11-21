---
name: especificar-historias
description: Refina las historias de usuario de Lessoner que indique el usuario antes de pasarlas a Ready - las recorre una a una con una entrevista funcional al usuario (él explica qué quiere, Claude propone y pregunta hasta acordarlo), después diseña con él pantalla a pantalla en Claude Design partiendo de los diseños anteriores y, con cada historia acordada y diseñada, lanza un agente lessoner-spec-writer que propone con OpenSpec sus subtareas [BE] y [FE] y las publica en las issues; al final deja en Ready las que el usuario apruebe. Úsala solo cuando el usuario lo pida («especifica las historias #9 y #13», /especificar-historias 9 13).
---

# Especificar historias de usuario

Paso previo a `/arrancar-ready`. El usuario indica las historias que quiere especificar, y cada una pasa por tres
fases:

1. **Entrevista funcional**, en esta sesión y con el usuario: él explica qué quiere, tú propones y preguntas hasta
   que la propuesta funcional está acordada.
2. **Diseño incremental**, también con el usuario: propuesta de pantallas y, después, una pantalla cada vez en Claude
   Design, partiendo de los diseños anteriores, hasta que la aprueba. El código depende del diseño, así que va antes.
3. **Especificación técnica**, en segundo plano: un agente `lessoner-spec-writer` convierte la propuesta acordada y
   el diseño en propuestas de OpenSpec para las subtareas `[BE]` y `[FE]` y las publica en sus issues. Mientras
   trabaja, tú sigues con la historia siguiente.

Las fases 1 y 2 se hacen **una historia cada vez**.

Aquí no se escribe código. Al terminar, el usuario revisa las propuestas técnicas y tú dejas en `Ready` solo las
subtareas que él apruebe expresamente en la sesión.

## 1. Lee las historias

Los argumentos son los números de las historias en `reinalx/mic-lessoner`. Si no hay ninguno, pregunta cuáles.
Comprueba que cada una está abierta y lleva el label `user-story`; si alguna no lo cumple (p. ej. es una épica o una
subtarea), díselo al usuario y déjala fuera.

```bash
gh api repos/reinalx/mic-lessoner/issues/<historia> --jq '{number, title, state, labels: [.labels[].name], body}'
```

Para cada historia: su épica (`gh api graphql` → `issue.parent`), sus subtareas `[BE]` y `[FE]`
(`.../issues/<historia>/sub_issues`), sus dependencias *blocked by* (entre ellas su `[Diseño]`, el que lleva el label
`design`: no es sub-issue), el `Status` de cada una en el Project y si ya tiene propuesta funcional o técnica:

```bash
gh api repos/reinalx/mic-lessoner/issues/<historia>/dependencies/blocked_by \
  --jq '.[] | {number, title, state, design: ([.labels[].name] | index("design") != null)}'
gh project item-list 4 --owner reinalx --limit 300 --format json \
  --jq '.items[] | select(.content.type == "Issue") | {repo: .content.repository, number: .content.number, status}'
gh api repos/<owner>/<repo>/issues/<nº>/comments \
  --jq '[.[] | select(.body | startswith("<!-- functional-brief") or startswith("<!-- openspec-proposal"))] | map(.body[0:40])'
```

## 2. Haz el plan

- Entran las historias indicadas con su `[Diseño]` abierto o con subtareas `[BE]` o `[FE]` en `To refinement`. Las que ya tienen propuesta solo se rehacen
  si el usuario ha comentado cambios después de ella.
- **Orden**: primero las historias de las que dependen otras de la lista (*blocked by*), para que la entrevista y la
  propuesta de la dependiente puedan apoyarse en lo ya acordado. Si una historia depende de otra que no está en la
  lista ni especificada, avisa al usuario: puede añadirla o seguir sabiendo que esa parte quedará por concretar.
- Como mucho **4 agentes `lessoner-spec-writer` a la vez**.

Presenta el plan en una tabla: orden, historia, subtareas que se especificarán y lo que queda fuera y por qué.
**Espera la confirmación del usuario.**

## 3. Entrevista funcional, historia a historia

Habla siempre en **lenguaje funcional**: qué ve el usuario, qué puede hacer, qué pasa en cada caso. Nada de
endpoints, tablas, componentes ni librerías; si una decisión técnica tiene consecuencias visibles, pregúntala por
sus consecuencias («¿Se puede usar sin conexión durante la clase?»), no por la tecnología.

### 3.1 Mira el diseño, presenta la historia y pregunta qué quiere

**Antes de presentar la historia, mira siempre el diseño** en el canvas «Lessoner · Sistema visual» (ver
[`diseno.md`](diseno.md)): las mesas de trabajo de la historia si ya tiene página y, si no, las de historias
anteriores que ya dibujan esa pantalla o una parecida, más las piezas de `Componentes.dc.html` que le afecten. Lee
solo esas mesas, no el canvas entero. Lo que el diseño ya resuelve (qué se ve, textos, estados, acciones) es la base
de la propuesta: no lo preguntes como si estuviera abierto.

Resume en pocas líneas la historia (*Como / quiero / para*), sus criterios de aceptación, **lo que el diseño ya
muestra**, con enlaces a esas mesas de trabajo, y lo ya acordado en historias anteriores que le afecte. Después pide
al usuario, con una pregunta abierta en texto, que explique con sus palabras qué quiere que haga: cómo lo usaría en
clase, qué espera ver, qué no debe pasar. Centra la pregunta en lo que el diseño no resuelve. **Espera su respuesta**
antes de proponer nada.

### 3.2 Propón y pregunta

Con su explicación, presenta una **propuesta funcional** breve:

- **Qué hace**: el recorrido del usuario, paso a paso.
- **Reglas**: validaciones, límites, valores por defecto, orden, quién ve qué.
- **Casos límite**: vacío, error, repetición, sin conexión, deshacer.
- **Fuera de alcance**: lo que no hará esta historia.

Acompáñala de **preguntas funcionales** sobre lo que no está claro o tiene alternativas razonables. Usa
`AskUserQuestion` para las cerradas (como mucho 4 por ronda, con opciones concretas y la recomendada primera,
marcada «(Recomendado)») y texto para las abiertas. Pregunta lo que cambie el comportamiento; lo que tenga una
respuesta obvia, decídelo tú y dilo en la propuesta.

### 3.3 Itera hasta acordarla

Incorpora las respuestas, vuelve a presentar solo lo que cambia y pregunta lo que quede abierto. Repite hasta que el
usuario la dé por buena. Si quiere saltarse la historia o dejarla para después, anótalo y pasa a la siguiente.

### 3.4 Publica lo acordado

Publica la propuesta funcional como comentario en la historia
(`gh issue comment <nº> -R reinalx/mic-lessoner --body-file <fichero>`), con este formato exacto:

```markdown
<!-- functional-brief: <nº> -->
## Propuesta funcional acordada

**Qué hace:** …

**Reglas:** …

**Casos límite:** …

**Fuera de alcance:** …

<details><summary>Decisiones de la entrevista</summary>

- Pregunta → respuesta del usuario.

</details>
```

Si lo acordado añade o cambia criterios de aceptación, enseña al usuario el texto nuevo de los criterios y, solo si
lo aprueba, edita el cuerpo de la historia (`gh api -X PATCH repos/reinalx/mic-lessoner/issues/<nº> -F
body=@<fichero>`). La historia sigue siendo solo funcional (ver CONTRIBUTING).

## 4. Diseño incremental

Con la propuesta funcional publicada, si la historia está bloqueada por un `[Diseño]` abierto, lee
[`diseno.md`](diseno.md) y síguelo: propuesta de pantallas en texto, luego una pantalla cada vez (móvil primero) con
preguntas de diseño, y al final publicar el enlace y las decisiones. Si no tiene `[Diseño]`, pasa al punto 5.

## 5. Lanza su especificación técnica y sigue

Lanza el agente de esta historia con la herramienta Agent y pasa a la siguiente entrevista sin esperarlo:

- `subagent_type`: `lessoner-spec-writer`
- `run_in_background`: `true`
- `prompt`: nº y título de la historia, nº de su épica (si tiene), las subtareas a especificar con su repo, el enlace al
  comentario `functional-brief`, el enlace al diseño con su página y sus mesas de trabajo (si lo hay) y, si es una
  revisión, qué cambios pidió el usuario.

Si ya hay 4 en marcha, espera a que termine uno antes de lanzar el siguiente; mientras, sigue entrevistando.

## 6. Atiende lo que devuelven los agentes

Cada agente avisa al terminar. Si devuelve **dudas funcionales** (algo que la propuesta acordada no resuelve y
cambia el comportamiento), pregúntaselas al usuario en cuanto acabe la entrevista o la pantalla en curso, actualiza el comentario
`functional-brief` con una versión nueva (la última es la vigente) y relanza el agente de esa historia.

## 7. Aprobación y `Ready`

Cuando hayan terminado todos los agentes, resume en una tabla: historia, enlace a su propuesta funcional, enlace a su
diseño, subtareas con el enlace a su propuesta de OpenSpec y lo que haya quedado pendiente y por qué.

Pide la aprobación con `AskUserQuestion` (`multiSelect`), una opción por historia con propuestas técnicas
completas: «¿Qué historias apruebas para pasar a Ready?». Lo que no apruebe se queda en `To refinement`: si quiere
cambios, que los comente en la issue y vuelve a lanzar esta skill con esa historia.

Para cada historia aprobada, mueve sus subtareas `[BE]` y `[FE]` a `Ready` (el `[Diseño]` ya quedó cerrado al aprobar
el diseño):

```bash
STATUS=$(gh project field-list 4 --owner reinalx --format json \
  --jq '.fields[] | select(.name == "Status") | "\(.id) \(.options[] | select(.name == "Ready") | .id)"')
ITEM=$(gh project item-list 4 --owner reinalx --limit 300 --format json \
  --jq '.items[] | select(.content.repository == "reinalx/<repo>" and .content.number == <nº>) | .id')
gh project item-edit --project-id PVT_kwHOCadRs84BmmZ1 --id "$ITEM" \
  --field-id "${STATUS% *}" --single-select-option-id "${STATUS#* }"
gh workflow run project-status.yml -R reinalx/<repo> -f issue=<nº>
```

El `workflow run` hace que la historia siga a sus subtareas en el tablero; no la muevas a mano. El `[Diseño]` no
cuenta: no es sub-issue de la historia.

Termina recordando el siguiente paso: pedir `/arrancar-ready` cuando quiera que se implementen.
