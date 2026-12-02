# Design patterns used in this library

Seven patterns shape the design. Each has a short tutorial with a small program that runs with
plain Python and no installation:

```bash
python docs/patterns/examples/01_adapter.py
```

The programs are teaching examples. They use made-up readers that return fixed answers, and
they are not the library's code. They run in continuous integration, so they cannot go stale
(`REQ-QUAL-04`).

| # | Pattern | The problem it solves here | Where it is used |
|---|---|---|---|
| 1 | [Adapter](01_adapter.md) | Every table model has its own input, output and markup. The rules must not know any of them. | the readers (`REQ-READ-01`, `03`, `06`), the page sources |
| 2 | [Strategy](02_strategy.md) | The way readings become a route must be swappable and comparable, without touching the pipeline. | the route policies, replay (`REQ-POL-01`, `REQ-RPL-01`) |
| 3 | [Chain of rules](03_chain_of_rules.md) | The route rules and the grid reader's checks run in a fixed order, and a record must say which rules were asked. | inside a policy, inside the grid reader (`REQ-POL-03`, `REQ-GRID-03`) |
| 4 | [Decorator](04_decorator.md) | A guard against endless answers and a cache are needed for every model, and belong to none. | the guard and the cache around readers (`REQ-READ-07`, `09`) |
| 5 | [Registry and factory](05_registry.md) | A combination of readers is chosen in a configuration file, also for readers that other packages add. | building the pipeline (`REQ-READ-02`, `REQ-POL-08`) |
| 6 | [Value objects and a fingerprint](06_value_objects.md) | An error rate is only worth something for the exact settings it was measured with. | the data model, the settings, every record (`REQ-CORE-02`, `REQ-REC-03`) |
| 7 | [Ports and adapters](07_ports_and_adapters.md) | The rules must run without a model, a GPU, a PDF library or a cloud, and the service must run on three providers. | the core and its edges (`REQ-CORE-01`, `REQ-STO-01`, `REQ-HOST-06`) |

## How the patterns fit together

A region is read by readers that are **adapters** (1) around models, each wrapped in
**decorators** (4), built by a **factory** from names in a **registry** (5). Their readings are
**value objects** (6). A **strategy** (2), the route policy, turns them into a decision by
asking a **chain of rules** (3). The decision is written through a **port** (7) to whatever
storage the deployment supplies, and it carries the **fingerprint** (6) of the settings that
produced it.

## When a pattern is the wrong tool

Each tutorial ends with a section "When not to use it". The short version: a pattern earns its
place when there are, or will soon be, at least two things to swap. One reader needs no
registry, and one policy needs no strategy. This library has several of each from the start,
which is why the patterns are here.
