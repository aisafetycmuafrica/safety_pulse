# SafetyPulse — developer tasks
PLANTUML_VERSION ?= 1.2024.3
PLANTUML_JAR ?= .cache/plantuml-$(PLANTUML_VERSION).jar
PLANTUML = java -DPLANTUML_LIMIT_SIZE=16384 -jar $(PLANTUML_JAR)

.PHONY: help docs-model diagrams

help:
	@echo "make docs-model   regenerate ERD/XMI/data dictionary from docs/data-model/model.py"
	@echo "make diagrams     render all PlantUML diagrams under docs/ to PNG"

$(PLANTUML_JAR):
	mkdir -p $(dir $@)
	curl -fsSL -o $@ https://github.com/plantuml/plantuml/releases/download/v$(PLANTUML_VERSION)/plantuml-$(PLANTUML_VERSION).jar

docs-model:
	python3 docs/data-model/model.py

diagrams: $(PLANTUML_JAR) docs-model
	find docs -name '*.puml' -print0 | xargs -0 $(PLANTUML) -tpng
	$(PLANTUML) -tsvg docs/data-model/erd.puml
