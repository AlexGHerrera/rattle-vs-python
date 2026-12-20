"""A warehouse stock engine. `stock` is a list with the units in each slot."""

LIMIT = 1_000_000_000

RECEIVE, SHIP, TRANSFER = 0, 1, 2


def receive(stock, slot, qty):
    """Add `qty` units to a slot. Return False, changing nothing, if the move is not valid."""
    if slot >= len(stock):
        return False
    if qty == 0 or qty > LIMIT:
        return False
    if stock[slot] + qty > LIMIT:
        return False
    stock[slot] = stock[slot] + qty
    return True


def ship(stock, slot, qty):
    """Take `qty` units out of a slot. Return False, changing nothing, if the move is not valid."""
    if slot >= len(stock):
        return False
    if qty == 0 or qty > stock[slot]:
        return False
    stock[slot] = stock[slot] - qty
    return True


def transfer(stock, source, target, qty):
    """Move `qty` units between two slots. Return False, changing nothing, if the move is not valid."""
    if source == target:
        return False
    if target >= len(stock):
        return False
    if qty > LIMIT or stock[target] + qty > LIMIT:
        return False
    if not ship(stock, source, qty):
        return False
    stock[target] = stock[target] + qty
    return True


def replay(stock, moves):
    """Apply (kind, a, b, qty) moves in order. Return the units received, the units shipped and the refusals."""
    received = 0
    shipped = 0
    refused = 0
    for kind, a, b, qty in moves:
        if kind == RECEIVE:
            if receive(stock, a, qty):
                received += qty
            else:
                refused += 1
        elif kind == SHIP:
            if ship(stock, a, qty):
                shipped += qty
            else:
                refused += 1
        else:
            if not transfer(stock, a, b, qty):
                refused += 1
    return received, shipped, refused
