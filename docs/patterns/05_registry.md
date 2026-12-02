# Tutorial 5: Registry and factory

**Example:** [`examples/05_registry.py`](examples/05_registry.py). Run it with
`python docs/patterns/examples/05_registry.py`.

## The patterns in two sentences

A registry is a table from names to the things that can be built. A factory is the one
function that takes a name and options and returns the built thing.

## The problem here

Which readers run is a choice of the user, written in a configuration file:

```yaml
readers:
  - reader: grid
  - reader: tableformer
  - reader: openai-vlm
    options: {endpoint: "http://models:8000/v1", model: "some-vlm"}
policy: reference
```

The pipeline must turn the word `openai-vlm` into an object. If it did so with a list of
`if name == ...` lines, every new reader would be an edit to the pipeline, and a reader in
another package could not be used at all.

## The example

The registry is a dictionary, filled by a decorator at import time:

```python
_READERS: dict[str, Callable[..., Any]] = {}

def register(name: str):
    def add(factory):
        if name in _READERS:
            raise ValueError(f"a reader named {name!r} is registered already")
        _READERS[name] = factory
        return factory
    return add

@register("grid")
class GridReader: ...
```

The factory looks the name up and names the alternatives when it fails:

```python
def build(name: str, **options):
    try:
        factory = _READERS[name]
    except KeyError:
        raise ValueError(f"unknown reader {name!r}; registered: {sorted(_READERS)}") from None
    return factory(**options)
```

Output:

```text
GridReader {'min_rule_length': 4.0}
VisionModelReader {'endpoint': 'http://localhost:8000/v1', 'model': 'some-vlm'}
error: unknown reader 'tableformer'; registered: ['grid', 'vision-model']
```

## In the library

- Readers, policies, page sources and stores each have a registry (`REQ-READ-02`).
- A package outside this repository adds a reader by declaring an entry point in the group
  `tablevouch.readers`. The registry loads entry points on first use. This is how a reader
  under a copyleft licence can exist without being part of the default installation
  (`REQ-QUAL-01`).
- A combination is one configuration file (`REQ-POL-08`). The names and options in it, with
  each reader's version and model revision, go into the fingerprint
  ([tutorial 6](06_value_objects.md)).

## Three details that save trouble later

1. **A name is registered once.** A second registration under the same name is an error, not
   a silent replacement.
2. **An unknown name lists the known ones.** The most common mistake is a typing error in a
   configuration file.
3. **Building is separate from loading.** `build` creates the reader object; the model's
   weights load on the first `read`, or on an explicit `load()` that the service calls before
   it reports ready. A registry that loads four models at import time makes every command
   slow, also `--help`.

## When not to use it

With one implementation and no plan for a second, a registry is a detour: call the class.
And a registry must not become a place where behaviour hides. It maps names to classes and
does nothing else.
