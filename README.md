# ops-lessoner

Raíz de **Lessoner**, una app personal para aprender inglés a partir de los errores. Aquí vive lo que es común a
los repos de código: la configuración de Claude Code (skills, agentes, comandos y hooks) y, más adelante, los
despliegues.

- Backlog: [Lessoner Project](https://github.com/users/reinalx/projects/4)
- Backend: [`mic-lessoner`](https://github.com/reinalx/mic-lessoner) · SPA: [`spa-lessoner`](https://github.com/reinalx/spa-lessoner)
- Cómo trabajamos: [CONTRIBUTING de mic-lessoner](https://github.com/reinalx/mic-lessoner/blob/main/CONTRIBUTING.md)
- Cómo se despliega: [en tu propia máquina, con Docker Compose y Tailscale](docs/adr/0001-despliegue-autoalojado.md)
  (decidido, aún en construcción)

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
├── docs/adr/            ← decisiones de arquitectura
├── scripts/
├── mic-lessoner/        ← clonado e ignorado
└── spa-lessoner/        ← clonado e ignorado
```

## Levantar en local

Hace falta Java 21, Node 22, Docker y `htpasswd`.

```bash
make setup   # una vez: dependencias, compilación del backend y .env.local (pide la contraseña)
make dev     # PostgreSQL + backend (:8080) + SPA (:5173); Ctrl-C para los dos
```

`make` lista el resto de objetivos (`back`, `front`, `db`, `db-stop`, `build-back`). El jar del backend no se
recompila solo: tras cambiar su código, `make build-back`. `.env.local` guarda el usuario (`lessoner`), el hash
bcrypt de la contraseña y el `ownerId`; no se versiona, y el `ownerId` no debe cambiarse.

## Claude Code

Abre aquí las sesiones que coordinan varios repos o lanzan agentes (`/especificar-historias`, `/arrancar-ready`):
Claude Code carga las skills y los agentes de `.claude/` solo si la sesión empieza en esta carpeta. Cada repo de
código conserva su `CLAUDE.md` y el hook que impide mergear o escribir en `main`, así que una sesión abierta
dentro de un repo sigue protegida, aunque sin las skills comunes.

**OpenLore** indexa cada repo de código por separado. Se instala en cada uno como indica su README y no se
versiona.

## Licencia

[PolyForm Noncommercial 1.0.0](LICENSE.md): puedes ver, usar, modificar y compartir el código para fines no comerciales. El uso comercial no está permitido.
