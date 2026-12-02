# Tutorial 3: Chain of rules

**Example:** [`examples/03_chain_of_rules.py`](examples/03_chain_of_rules.py). Run it with
`python docs/patterns/examples/03_chain_of_rules.py`.

The pattern's textbook name is *chain of responsibility*.

## The pattern in two sentences

A request is passed along a fixed line of handlers, and each one either answers it or passes
it on. The first answer ends the walk.

## The problem here

A region takes "the first route that fits". The order matters: a fully ruled table must go to
the grid reader before any model is asked, and an answer that was cut short must be flagged
before it is compared with anything, because a cut answer can hide every other fault.

Written as one long `if`/`elif` function, the order is hard to see, a new rule is an edit in
the middle, and afterwards nobody can tell which checks a given table went through. For a
library whose product is trust, that last point decides.

## The example

A rule is a function that answers or passes:

```python
Rule = Callable[[Evidence], Decision | None]

def grid_rule(e: Evidence) -> Decision | None:
    return Decision("grid") if e.grid_cells is not None else None
```

The chain is a tuple, so the order is data that can be read, printed and tested:

```python
CHAIN = (text_rule, grid_rule, cut_rule, second_reading_rule, agreement_rule, fallback_rule)

def decide(evidence, chain=CHAIN):
    checked = []
    for rule in chain:
        checked.append(rule.__name__)
        decision = rule(evidence)
        if decision is not None:
            return Decision(decision.route, decision.flag, tuple(checked))
    raise RuntimeError("a chain must end with a rule that always answers")
```

Output:

```text
a framed note        -> text                        after 1 rules
a fully ruled table  -> grid                        after 2 rules
two models agree     -> agree                       after 5 rules
the models differ    -> flagged  structure_differs  after 5 rules
no second reading    -> flagged  no_second_reading  after 4 rules
```

## In the library

- A route policy is a chain of named rules, and each decision lists the rules that were
  checked (`REQ-POL-03`).
- The grid reader's nine reasons for declining are a chain as well. Its reading records every
  reason that applies and every rule it checked (`REQ-GRID-03`). The route `text` depends on
  this record: a framed note counts as text only when the later rules ran and passed on it.
- A candidate policy is usually the reference chain with one rule inserted or replaced. The
  difference between two policies is then one line.

## Two rules for writing rules

1. **A rule that cannot run counts as failed.** If the marks of a dotted line cannot be read,
   the grid reader declines with `marks unreadable`. It does not skip the check
   (`REQ-GRID-05`). A skipped check looks exactly like a passed one in the record.
2. **The chain ends with a rule that always answers**, and that answer is a flag.

## When not to use it

When the checks do not form a line. If the answer needs the results of several checks weighed
against each other, that is scoring, and a chain will hide the weighing inside one oversized
rule. Version 1 has no such rule; voting among three readers would be the first.
