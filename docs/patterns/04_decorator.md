# Tutorial 4: Decorator

**Example:** [`examples/04_decorator.py`](examples/04_decorator.py). Run it with
`python docs/patterns/examples/04_decorator.py`.

This is the design pattern, an object that wraps another object. Python's `@decorator` syntax
is a different thing with the same name.

## The pattern in two sentences

A decorator wraps an object and has the same interface as the object it wraps. It adds
something before or after each call, and the wrapped object does not know.

## The problem here

Two needs apply to every model reader and belong to none of them:

- **A guard.** A generative model sometimes repeats a row until it reaches its token limit. In
  the origin's first batch, 23 answers ran to the limit of 8,192 tokens. A table cannot hold
  much more text than its box shows, so an answer far beyond that is a loop.
- **A cache.** A reading costs seconds of GPU time. Comparing five combinations must not read
  a region five times.

Written into each adapter, both would be copied once per model, with small differences that
nobody intends.

## The example

A guard that works for any reader whose answer has a length:

```python
class Guarded:
    def __init__(self, inner: TableReader, factor: float = 1.1, slack: int = 20) -> None:
        self.inner, self.factor, self.slack = inner, factor, slack
        self.name = inner.name

    def read(self, region: dict) -> Reading:
        reading = self.inner.read(region)
        bound = int(self.factor * region["chars_in_box"]) + self.slack
        if len(reading.text) <= bound:
            return reading
        ...  # cut the repeated tail to one copy
        return replace(reading, status="cut", text="".join(lines))
```

Decorators stack, because each has the interface of what it wraps:

```python
reader: TableReader = Cached(Guarded(LoopingModel()), store={})
```

Output:

```text
p1-t1: status read, 21 characters
p2-t1: status cut, 21 characters
p2-t1: status cut, 21 characters
the model ran 2 times for 3 requests
```

## In the library

- `Guarded` implements section 4 of [`RULES.md`](../RULES.md). Its factor is measured per
  model, because it depends on the model's tokens per character (`REQ-READ-07`, `08`).
- In the library the bound is also the number of tokens the model may generate, so the guard
  saves the GPU time of a loop and does not only tidy up after it. The example cuts after
  the fact to stay short.
- `Cached` keys a reading by the document's hash, the page, the box and the reader's own
  fingerprint (`REQ-READ-09`).
- A cut answer is not thrown away. It gets the status `cut`, and the route policy flags the
  region with the reason `answer_cut`.

## The order matters

`Cached(Guarded(model))` stores the guarded answer. `Guarded(Cached(model))` stores the raw
answer and guards it on every read. The library uses the first order and makes the guard's
values part of the reader's fingerprint, so a changed guard does not find old cache entries.

## When not to use it

When the extra behaviour needs to know the wrapped object's insides. A guard that had to read
a model's token ids would belong in that model's adapter. And three or more layers make a
call hard to follow; at that point a small pipeline of named steps reads better than nested
wrappers.
