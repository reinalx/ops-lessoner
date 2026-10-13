# ops-lessoner

Raíz de **Lessoner**, una app personal para aprender inglés a partir de los errores. Aquí vive lo que es común a
los repos de código: la configuración de Claude Code (skills, agentes, comandos y hooks) y, más adelante, los
despliegues.

- Backlog: [Lessoner Project](https://github.com/users/reinalx/projects/4)
- Backend: [`mic-lessoner`](https://github.com/reinalx/mic-lessoner) · SPA: [`spa-lessoner`](https://github.com/reinalx/spa-lessoner)
- Cómo trabajamos: [CONTRIBUTING de mic-lessoner](https://github.com/reinalx/mic-lessoner/blob/main/CONTRIBUTING.md)

## Puesta en marcha

```bash
git clone https://github.com/reinalx/ops-lessoner.git lessoner
cd lessoner
scripts/bootstrap.sh
```

`bootstrap.sh` clona `mic-lessoner` y `spa-lessoner` dentro de esta carpeta. Git los ignora: cada uno es un repo
independiente con su rama `main`, su CI y sus PRs.

```
lessoner/                ← ops-lessoner
├── .claude/             ← skills, agentes, comandos /opsx y hook de la troncal
├── scripts/
├── mic-lessoner/        ← clonado e ignorado
└── spa-lessoner/        ← clonado e ignorado
```

## Claude Code

Abre aquí las sesiones que coordinan varios repos o lanzan agentes (`/especificar-epica`, `/arrancar-ready`):
Claude Code carga las skills y los agentes de `.claude/` solo si la sesión empieza en esta carpeta. Cada repo de
código conserva su `CLAUDE.md` y el hook que impide mergear o escribir en `main`, así que una sesión abierta
dentro de un repo sigue protegida, aunque sin las skills comunes.

**OpenLore** indexa cada repo de código por separado. Se instala en cada uno como indica su README y no se
versiona.
