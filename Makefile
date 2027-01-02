# SafetyPulse - developer tasks
# Each target delegates to client/, server/ or infra/ once that side is set up,
# and prints a note (exit 0) until then.
PLANTUML_VERSION ?= 1.2024.3
PLANTUML_JAR ?= .cache/plantuml-$(PLANTUML_VERSION).jar
PLANTUML = java -DPLANTUML_LIMIT_SIZE=16384 -jar $(PLANTUML_JAR)

HAS_SERVER  := $(wildcard server/pyproject.toml)
HAS_CLIENT  := $(wildcard client/package.json)
HAS_COMPOSE := $(wildcard infra/docker-compose.yml)

.PHONY: help dev test lint docs-model diagrams

help:
	@echo "make dev          start the full dev stack (Docker Compose)"
	@echo "make test         run server and client tests"
	@echo "make lint         lint server and client"
	@echo "make docs-model   regenerate ERD/XMI/data dictionary from docs/data-model/model.py"
	@echo "make diagrams     render all PlantUML diagrams under docs/ to PNG"

dev:
ifneq ($(HAS_COMPOSE),)
	docker compose -f infra/docker-compose.yml up --build --watch
else
	@echo "dev: infra/docker-compose.yml not set up yet (E1-2, #16)"
endif

test:
ifneq ($(HAS_SERVER),)
	cd server && uv run pytest
else
	@echo "test: server not set up yet (E2-1, #19)"
endif
ifneq ($(HAS_CLIENT),)
	cd client && npm test
else
	@echo "test: client not set up yet (E6-1, #28)"
endif

lint:
ifneq ($(HAS_SERVER),)
	cd server && uv run ruff check . && uv run ruff format --check .
else
	@echo "lint: server not set up yet (E2-1, #19)"
endif
ifneq ($(HAS_CLIENT),)
	cd client && npm run lint
else
	@echo "lint: client not set up yet (E6-1, #28)"
endif

$(PLANTUML_JAR):
	mkdir -p $(dir $@)
	curl -fsSL -o $@ https://github.com/plantuml/plantuml/releases/download/v$(PLANTUML_VERSION)/plantuml-$(PLANTUML_VERSION).jar

docs-model:
	python3 docs/data-model/model.py

diagrams: $(PLANTUML_JAR) docs-model
	find docs -name '*.puml' -print0 | xargs -0 $(PLANTUML) -tpng
	$(PLANTUML) -tsvg docs/data-model/erd.puml
