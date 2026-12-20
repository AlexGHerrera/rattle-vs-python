"""Ordinary example tests, as a careful developer would write them."""

from stock import LIMIT, RECEIVE, SHIP, TRANSFER, receive, replay, ship, transfer


def test_receive_adds_units():
    stock = [5, 0]
    assert receive(stock, 0, 3)
    assert stock == [8, 0]


def test_receive_refuses_an_unknown_slot():
    stock = [5, 0]
    assert not receive(stock, 2, 3)
    assert stock == [5, 0]


def test_receive_refuses_zero_units():
    stock = [5]
    assert not receive(stock, 0, 0)
    assert stock == [5]


def test_receive_refuses_to_overfill():
    stock = [LIMIT - 1]
    assert not receive(stock, 0, 5)
    assert stock == [LIMIT - 1]


def test_ship_takes_units():
    stock = [5, 7]
    assert ship(stock, 1, 3)
    assert stock == [5, 4]


def test_ship_refuses_more_than_there_is():
    stock = [5]
    assert not ship(stock, 0, 6)
    assert stock == [5]


def test_ship_refuses_an_unknown_slot():
    assert not ship([5], 1, 1)


def test_transfer_moves_units():
    stock = [5, 1, 9]
    assert transfer(stock, 0, 1, 2)
    assert stock == [3, 3, 9]


def test_transfer_refuses_without_stock():
    stock = [1, 1]
    assert not transfer(stock, 0, 1, 2)
    assert stock == [1, 1]


def test_transfer_refuses_an_unknown_target():
    stock = [5, 1]
    assert not transfer(stock, 0, 2, 2)
    assert stock == [5, 1]


def test_replay_a_working_day():
    stock = [0, 0, 0]
    moves = [
        (RECEIVE, 0, 0, 10),
        (TRANSFER, 0, 1, 4),
        (SHIP, 1, 0, 3),
        (SHIP, 2, 0, 1),
    ]
    assert replay(stock, moves) == (10, 3, 1)
    assert stock == [6, 1, 0]
