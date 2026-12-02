# Tutorial 2: Strategy

**Example:** [`examples/02_strategy.py`](examples/02_strategy.py). Run it with
`python docs/patterns/examples/02_strategy.py`.

## The pattern in two sentences

A strategy is one of several interchangeable ways to do the same job, each behind the same
interface. The code that uses a strategy does not change when another one is put in.

## The problem here

How readings become a route is the heart of the library, and it is also the part most likely
to change: a rule is tightened after a test, a new combination of readers needs another rule,
a candidate rule must be compared with the tested one. If the rules were written into the
pipeline, each of these would be an edit in the middle of working code, and two versions could
not be run side by side.

## The example

The interface: readings in, a decision out.

```python
class RoutePolicy(Protocol):
    name: str

    def decide(self, primary: Cells, second: Cells | None) -> Decision: ...
```

Two strategies. One stores a reading only when a second reader confirms it; the other trusts
everything, which is what a parser without checks does:

```python
class ReferencePolicy:
    name = "reference"

    def decide(self, primary: Cells, second: Cells | None) -> Decision:
        if second is None:
            return Decision("flagged", "no_second_reading")
        if set(primary) != set(second):
            return Decision("flagged", "structure_differs")
        if primary != second:
            return Decision("flagged", "characters_differ")
        return Decision("agree")
```

Because a policy only looks at readings, it can be run again on **stored** readings. That is
replay:

```python
def replay(stored_readings, policy):
    counts = {}
    for primary, second in stored_readings:
        decision = policy.decide(primary, second)
        ...
    return counts
```

Output:

```text
reference         {'agree': 1, 'characters_differ': 1, 'structure_differs': 1, 'no_second_reading': 1}
trust-everything  {'unchecked': 4}
```

## In the library

- A policy is a named, versioned object with one pure function (`REQ-POL-01`). Pure means: no
  file, no network, no clock. The same readings always give the same decision.
- The policy `reference` holds the tested rules ([`RULES.md`](../RULES.md)). Candidate changes
  are further policies that are off by default (`REQ-POL-06`).
- `replay` runs any policy over stored readings without a model (`REQ-RPL-01`). In the
  reference run the pixel reader took 112 of 132 worker-hours. A replay of the same 89,991
  regions needs none of them.
- A policy's name and version are part of the fingerprint ([tutorial 6](06_value_objects.md)).

## The discipline that makes it work

A strategy can be swapped freely only if it has no hidden inputs. Everything a policy needs
must be in the readings or in the region's recorded facts. If a rule needs the grid that the
grid reader declined, that grid must be stored (`REQ-REC-01`). In the origin of this library
it was not, and one candidate rule could therefore not be counted without the PDFs.

## When not to use it

One fixed way of doing something needs no strategy; a function is enough. And a strategy is
the wrong place for anything slow or outward-facing. A policy that calls a model stops being
replayable, and the cheap comparison of policies is gone.
