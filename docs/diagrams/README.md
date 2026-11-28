# Diagrams

All diagrams are [PlantUML](https://plantuml.com) source (`.puml`) with a rendered `.png` committed
next to each one. The gallery with every image is in [DIAGRAMS.md](DIAGRAMS.md).

| Folder | Contents |
|--------|----------|
| [architecture/](architecture/) | C4 system context, C4 containers, production deployment |
| [uml-use-case-diagrams/](uml-use-case-diagrams/) | Overview, member (personalisation & learning), moderation & admin |
| [uml-class-diagrams/](uml-class-diagrams/) | Domain model, ingestion connector framework, AI/search/Ask services |
| [uml-component-diagrams/](uml-component-diagrams/) | Backend modules & adapters, frontend routes/components/data layer |
| [uml-sequence-diagrams/](uml-sequence-diagrams/) | Ingestion run, search & Ask (RAG), sign-in, digest & reminders, submission → moderation |
| [planning/](planning/) | Roadmap Gantt chart: sprints, epics, milestones (generated from the schedule in `roadmap.md` §5) |
| [../data-model/](../data-model/README.md) | ERD (generated from `model.py`) |

## Rendering

You need Java 11+. Graphviz is **not** required: every class/component/use-case diagram sets
`!pragma layout smetana` (PlantUML's built-in layout engine), so the output is the same on every machine.

```bash
make diagrams          # renders every .puml under docs/ to .png (+ erd.svg)
```

`make diagrams` downloads `plantuml.jar` to `.cache/` on first run. To use your own:
`PLANTUML_JAR=/path/to/plantuml.jar make diagrams`.

In VS Code, the **PlantUML** extension (jebbs.plantuml) previews with `Alt+D`.

## Conventions

- One diagram per file; file name = `@startuml <name>`.
- Title on every diagram. Keep diagrams to one screen. Split them when they get bigger than that.
- C4 diagrams use the bundled `<C4/...>` stdlib (no network includes).
- Sequence diagrams use `autonumber` and show the failure path when it matters.
- Commit the `.png` with the `.puml` in the same PR. CI checks that the renders are up to date.
