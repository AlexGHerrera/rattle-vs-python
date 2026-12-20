"""The 20 bugs, fixed before any of them was run. Each is the same mistake in both languages.

(name, what goes wrong, (Python before, after), (Rattle before, after)). `@f` limits the edit to function f.
"""

MUTANTS = [
    ("receive-slot-off-by-one", "receive", "accepts the slot just past the end",
     ("if slot >= len(stock):", "if slot > len(stock):"), ("if slot >= stock.len() {", "if slot > stock.len() {")),
    ("receive-zero", "receive", "accepts a delivery of zero units",
     ("if qty == 0 or qty > LIMIT:", "if qty > LIMIT:"), ("if qty == 0 || qty > LIMIT {", "if qty > LIMIT {")),
    ("receive-limit-strict", "receive", "refuses to fill a slot to exactly its limit",
     ("if stock[slot] + qty > LIMIT:", "if stock[slot] + qty >= LIMIT:"),
     ("if stock[slot] + qty > LIMIT {", "if stock[slot] + qty >= LIMIT {")),
    ("receive-limit-ignores-stock", "receive", "checks the limit against the delivery alone",
     ("if stock[slot] + qty > LIMIT:", "if qty > LIMIT:"), ("if stock[slot] + qty > LIMIT {", "if qty > LIMIT {")),
    ("receive-overwrites", "receive", "replaces the units instead of adding them",
     ("stock[slot] = stock[slot] + qty", "stock[slot] = qty"), ("stock[slot] = stock[slot] + qty;", "stock[slot] = qty;")),
    ("receive-loses-one", "receive", "loses one unit of each large delivery",
     ("stock[slot] = stock[slot] + qty", "stock[slot] = stock[slot] + qty - (1 if qty > 1000 else 0)"),
     ("stock[slot] = stock[slot] + qty;", "stock[slot] = stock[slot] + qty - (if qty > 1000 { 1 } else { 0 });")),
    ("ship-slot-off-by-one", "ship", "accepts the slot just past the end",
     ("if slot >= len(stock):", "if slot > len(stock):"), ("if slot >= stock.len() {", "if slot > stock.len() {")),
    ("ship-zero", "ship", "accepts an order of zero units",
     ("if qty == 0 or qty > stock[slot]:", "if qty > stock[slot]:"),
     ("if qty == 0 || qty > stock[slot] {", "if qty > stock[slot] {")),
    ("ship-keeps-last-unit", "ship", "refuses to empty a slot",
     ("if qty == 0 or qty > stock[slot]:", "if qty == 0 or qty >= stock[slot]:"),
     ("if qty == 0 || qty > stock[slot] {", "if qty == 0 || qty >= stock[slot] {")),
    ("ship-oversells-by-one", "ship", "lets the stock go one unit below zero",
     ("if qty == 0 or qty > stock[slot]:", "if qty == 0 or qty > stock[slot] + 1:"),
     ("if qty == 0 || qty > stock[slot] {", "if qty == 0 || qty > stock[slot] + 1 {")),
    ("ship-adds", "ship", "adds the units instead of taking them",
     ("stock[slot] = stock[slot] - qty", "stock[slot] = stock[slot] + qty"),
     ("stock[slot] = stock[slot] - qty;", "stock[slot] = stock[slot] + qty;")),
    ("transfer-same-slot", "transfer", "allows a transfer from a slot to itself",
     ("if source == target:", "if False:"), ("if source == target {", "if false {")),
    ("transfer-target-off-by-one", "transfer", "accepts the target just past the end",
     ("if target >= len(stock):", "if target > len(stock):"), ("if target >= stock.len() {", "if target > stock.len() {")),
    ("transfer-no-limit", "transfer", "forgets the limit of the target slot",
     ("if qty > LIMIT or stock[target] + qty > LIMIT:", "if qty > LIMIT:"),
     ("if qty > LIMIT || stock[target] + qty > LIMIT {", "if qty > LIMIT {")),
    ("transfer-limit-strict", "transfer", "refuses to fill the target to exactly its limit",
     ("if qty > LIMIT or stock[target] + qty > LIMIT:", "if qty > LIMIT or stock[target] + qty >= LIMIT:"),
     ("if qty > LIMIT || stock[target] + qty > LIMIT {", "if qty > LIMIT || stock[target] + qty >= LIMIT {")),
    ("transfer-checks-source-limit", "transfer", "checks the limit of the wrong slot",
     ("if qty > LIMIT or stock[target] + qty > LIMIT:",
      "if qty > LIMIT or (source < len(stock) and stock[source] + qty > LIMIT):"),
     ("if qty > LIMIT || stock[target] + qty > LIMIT {",
      "if qty > LIMIT || (source < stock.len() && stock[source] + qty > LIMIT) {")),
    ("transfer-duplicates", "transfer", "takes one unit too few from the source of a transfer",
     ("if not ship(stock, source, qty):", "if not ship(stock, source, qty - 1 if qty > 1 else qty):"),
     ("if !ship(stock, source, qty) {", "if !ship(stock, source, if qty > 1 { qty - 1 } else { qty }) {")),
    ("replay-counts-refused-delivery", "replay", "counts the units of refused deliveries as received",
     ("            if receive(stock, a, qty):\n                received += qty\n            else:\n                refused += 1",
      "            if not receive(stock, a, qty):\n                refused += 1\n            received += qty"),
     ("            if receive(stock, step.a, step.qty) {\n                received += step.qty;\n            } else {\n"
      "                refused += 1;\n            }",
      "            if !receive(stock, step.a, step.qty) {\n                refused += 1;\n            }\n"
      "            if step.qty <= LIMIT {\n                received += step.qty;\n            }")),
    ("replay-swaps-slots", "replay", "runs transfers backwards",
     ("transfer(stock, a, b, qty)", "transfer(stock, b, a, qty)"),
     ("transfer(stock, step.a, step.b, step.qty)", "transfer(stock, step.b, step.a, step.qty)")),
    ("replay-hides-refused-transfers", "replay", "does not count refused transfers",
     ("            if not transfer(stock, a, b, qty):\n                refused += 1",
      "            transfer(stock, a, b, qty)"),
     ("            if !transfer(stock, step.a, step.b, step.qty) {\n                refused += 1;\n            }",
      "            let _done = transfer(stock, step.a, step.b, step.qty);")),
]


def apply(source, function, edit, start):
    """Edit one function of a source file. `start` is how its definition begins."""
    before, after = edit
    begin = source.index(start % function)
    end = source.find(start.split("%")[0], begin + 1)
    end = len(source) if end < 0 else end
    body = source[begin:end]
    assert body.count(before) == 1, (function, before, body.count(before))
    return source[:begin] + body.replace(before, after) + source[end:]


def python_mutant(source, mutant):
    return apply(source, mutant[1], mutant[3], "def %s(")


def rattle_mutant(source, mutant):
    return apply(source, mutant[1], mutant[4], "pub fn %s(")
