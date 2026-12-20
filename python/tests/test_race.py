from hypothesis import given
from hypothesis import strategies as st

from race import sort_some


@given(st.lists(st.integers(0, 50)), st.integers(1, 9))
def test_sorts_like_python_does(bars, chunk):
    expected = sorted(bars)
    for start in range(0, len(bars), chunk):
        sort_some(bars, start, min(start + chunk, len(bars)))
    assert bars == expected
