"""Property tests: random days in the warehouse, checked against the two rules and what each move should do."""

from hypothesis import given, settings
from hypothesis import strategies as st

from stock import LIMIT, receive, replay, ship, transfer

units = st.one_of(st.integers(0, 20), st.integers(0, LIMIT + 5), st.integers(LIMIT - 5, LIMIT + 5))
cells = st.one_of(st.integers(0, 20), st.integers(0, LIMIT), st.integers(LIMIT - 5, LIMIT))
warehouses = st.lists(cells, min_size=1, max_size=5)
slots = st.integers(0, 6)
moves = st.lists(st.tuples(st.integers(0, 2), slots, slots, units), max_size=12)


@settings(max_examples=1000, deadline=None)
@given(warehouses, slots, units)
def test_receive(stock, slot, qty):
    valid = slot < len(stock) and 0 < qty and stock[slot] + qty <= LIMIT
    expected = list(stock)
    if valid:
        expected[slot] += qty
    assert receive(stock, slot, qty) == valid
    assert stock == expected


@settings(max_examples=1000, deadline=None)
@given(warehouses, slots, units)
def test_ship(stock, slot, qty):
    valid = slot < len(stock) and 0 < qty <= stock[slot]
    expected = list(stock)
    if valid:
        expected[slot] -= qty
    assert ship(stock, slot, qty) == valid
    assert stock == expected


@settings(max_examples=1000, deadline=None)
@given(warehouses, slots, slots, units)
def test_transfer(stock, source, target, qty):
    inside = source < len(stock) and target < len(stock)
    valid = inside and source != target and 0 < qty <= stock[source] and stock[target] + qty <= LIMIT
    expected = list(stock)
    if valid:
        expected[source] -= qty
        expected[target] += qty
    assert transfer(stock, source, target, qty) == valid
    assert stock == expected


@settings(max_examples=1000, deadline=None)
@given(warehouses, moves)
def test_replay_keeps_the_rules(stock, day):
    before = sum(stock)
    received, shipped, refused = replay(stock, day)
    assert sum(stock) + shipped == before + received
    assert all(0 <= cell <= LIMIT for cell in stock)
    assert 0 <= refused <= len(day)
