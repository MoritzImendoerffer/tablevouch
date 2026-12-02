# Tutorial 6: Value objects and a fingerprint

**Example:** [`examples/06_value_objects.py`](examples/06_value_objects.py). Run it with
`python docs/patterns/examples/06_value_objects.py`.

## The pattern in two sentences

A value object has no identity of its own: two of them with equal fields are the same value,
and none can be changed after it is made. A fingerprint is a short hash of such a value, so
that "the same settings" can be checked by comparing eight characters.

## The problem here

The library's numbers are error rates, and an error rate belongs to exact settings: these
thresholds, this policy version, these two models at these revisions. A changed threshold or a
newer model revision gives other tables. If results did not say which settings made them, a
rate measured on one setup would quietly be quoted for another.

Two things are needed. Settings must not change while a run uses them. And every result must
name its settings in a form that is cheap to store and compare.

## The example

Frozen data classes cannot be edited:

```python
@dataclass(frozen=True)
class GridSettings:
    rule_min_length: float = 4.0   # points
    cluster_distance: float = 2.5  # points
```

The fingerprint is a hash of the settings in one canonical form, with keys sorted and no
optional white space, so that equal settings always give equal text:

```python
def fingerprint(settings: Settings) -> str:
    canonical = json.dumps(asdict(settings), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()[:8]
```

A change is a new value with a new fingerprint:

```python
tuned = replace(tested, grid=replace(tested.grid, rule_min_length=6.0))
```

Output:

```text
tested settings: 3e87373e TableRecord(page=7, route='agree', flag='', settings='3e87373e')
a frozen value cannot be edited in place
tuned settings:  8d74c7ba (a new value, a new fingerprint)
```

## In the library

- Every value of the data model is immutable: boxes, words, cells, regions, readings,
  decisions, records, settings (`REQ-CORE-02`).
- The fingerprint covers everything that can change a result (`REQ-REC-03`): the grid rules
  and thresholds, the policy, each reader with its model revision, its way of running and its
  guard values, the page source, the resolution of the pictures.
- Every record carries the fingerprint. A batch skips a document only when it is stored under
  the same fingerprint (`REQ-RUN-02`). The cache keys a reading by the reader's own
  fingerprint (`REQ-READ-09`).
- Reports name the fingerprint beside every number (`REQ-EVAL-07`).

## What belongs in a fingerprint, and what does not

**In:** anything that can change a stored table or its route.
**Out:** anything that cannot, such as the number of workers, the log level or the address of
the store. If these were in, harmless changes would look like new setups, and nobody could
tell which results are comparable.

The test of `REQ-REC-03` changes each input in turn and expects a new fingerprint. A second
test changes each excluded setting and expects the same one.

## When not to use it

For things that do have an identity and a life: a running job, a connection, a model held in
memory. Those are objects with state. Making them immutable leads to copying where a plain
update is what is meant.
