# Levanta Lessoner en local: PostgreSQL (Docker), backend (mic-lessoner) y SPA (spa-lessoner).
# `make` sin argumentos lista los objetivos.

SHELL := /bin/bash

ROOT     := $(patsubst %/,%,$(dir $(abspath $(lastword $(MAKEFILE_LIST)))))
MIC      := $(ROOT)/mic-lessoner
SPA      := $(ROOT)/spa-lessoner
COMPOSE  := $(MIC)/boot/src/test/resources/compose/docker-compose.yml
JAR      := $(MIC)/boot/target/lessoner-boot-1.0-SNAPSHOT.jar
ENV_FILE := $(ROOT)/.env.local

.DEFAULT_GOAL := help
.PHONY: help setup env db db-stop build-back back front dev

help: ## Lista los objetivos
	@awk -F':.*## ' '/^[a-z-]+:.*## /{printf "  make %-11s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Clona los repos si faltan, instala dependencias, compila el backend y crea .env.local
	$(ROOT)/scripts/bootstrap.sh
	$(MAKE) $(ENV_FILE) $(JAR) $(SPA)/node_modules

env: $(ENV_FILE) ## Crea .env.local con el acceso a la app (pide la contraseña, o LESSONER_PASSWORD=...)

# Se crea una sola vez: el LESSONER_AUTH_OWNER_ID es estable y los datos futuros cuelgan de él.
# Para cambiar la contraseña, sustituye LESSONER_AUTH_PASSWORD_HASH a mano (cierra todas las sesiones).
$(ENV_FILE):
	@command -v htpasswd >/dev/null || { echo "Falta htpasswd para generar el hash bcrypt." >&2; exit 1; }
	@pw="$$LESSONER_PASSWORD"; \
	if [ -z "$$pw" ]; then read -r -s -p "Contraseña para entrar en Lessoner: " pw; echo; fi; \
	[ -n "$$pw" ] || { echo "La contraseña no puede estar vacía." >&2; exit 1; }; \
	hash=$$(htpasswd -bnBC 10 "" "$$pw" | tr -d ':\n'); \
	umask 077; \
	{ echo "LESSONER_AUTH_USERNAME='lessoner'"; \
	  printf "LESSONER_AUTH_PASSWORD_HASH='%s'\n" "$$hash"; \
	  echo "LESSONER_AUTH_OWNER_ID='$$(uuidgen | tr 'A-Z' 'a-z')'"; \
	} > $(ENV_FILE)
	@echo "Creado $(ENV_FILE). Usuario: lessoner."

db: ## PostgreSQL en Docker, en localhost:5432
	docker compose -f $(COMPOSE) up -d
	@for i in $$(seq 1 30); do \
	  docker exec lessoner_postgres pg_isready -h 127.0.0.1 -U lessoner -d lessoner -q && exit 0; sleep 1; \
	done; echo "PostgreSQL no responde." >&2; exit 1

db-stop: ## Para PostgreSQL (los datos se conservan)
	docker compose -f $(COMPOSE) stop

build-back: ## Recompila el backend (hazlo tras cambiar su código)
	cd $(MIC) && ./mvnw install -DskipTests

$(JAR):
	$(MAKE) build-back

$(SPA)/node_modules: $(SPA)/package-lock.json
	cd $(SPA) && npm ci

back: db $(ENV_FILE) $(JAR) ## Backend en http://localhost:8080 (levanta la base de datos)
	set -a; . $(ENV_FILE); set +a; \
	LESSONER_SECURE_COOKIES=false exec java -jar $(JAR)

front: $(SPA)/node_modules ## SPA en http://localhost:5173 (las llamadas a /api van al backend)
	cd $(SPA) && npm run dev

# Los requisitos van antes de paralelizar para que la petición de contraseña y `npm ci` no se mezclen con los logs.
dev: db $(ENV_FILE) $(JAR) $(SPA)/node_modules ## Base de datos, backend y SPA a la vez (Ctrl-C para los dos)
	$(MAKE) -j2 back front
