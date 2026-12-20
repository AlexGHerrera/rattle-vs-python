import datetime
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "api"))
import race

NOW = datetime.datetime(2026, 12, 20, 12, tzinfo=datetime.timezone.utc)


class Cache(dict):
    def set(self, key, value, options):
        self[key] = value


def test_each_visitor_has_a_limit_of_their_own():
    cache = Cache()
    assert [race.allowed(cache, "same", "a", NOW) for _ in range(race.VISITS + 1)] == [True] * race.VISITS + [False]
    assert race.allowed(cache, "same", "b", NOW)
    assert race.allowed(cache, "same", "a", NOW + datetime.timedelta(days=1))


def test_a_day_and_a_month_have_a_limit():
    cache = Cache()
    total = 0
    for day in range(11):
        ran = sum(race.allowed(cache, "same", f"{day} {i}", NOW + datetime.timedelta(days=day)) for i in range(3000))
        assert ran <= 500
        total += ran
        if day == 0:
            assert ran > 450
    assert 1350 < total <= 1500


def test_slow_motion_takes_no_ticket():
    cache = Cache()
    assert race.allowed(cache, "slow", "a", NOW)
    assert all(key.startswith("ticket visitor") for key in cache)


def test_no_count_means_no_race(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.delenv("RUNTIME_CACHE_ENDPOINT", raising=False)
    assert not race.may_run("same", "a")
