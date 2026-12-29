"""Descriptive, paired reporting on previously computed aggregate scores only."""
from math import isfinite
from statistics import mean, stdev

from ..experiment_authorization import require


def summary(values):
    values = tuple(values)
    valid = [x for x in values if x is not None]
    require(all(type(x) in (float, int) and isfinite(x) for x in valid))
    return dict(values=values, defined=len(valid), mean=mean(valid) if valid else None,
                sd=stdev(valid) if len(valid)>1 else None, minimum=min(valid, default=None),
                maximum=max(valid, default=None))


def difference(a, b):
    return None if a is None or b is None else a-b


def paired(rows):
    """Map seed to (central, three local scores, three ordered global rounds)."""
    require(rows and all(type(s) is int and s in (42,123,2026) for s in rows))
    reports = {}
    for seed, (pool, sites, rounds) in sorted(rows.items()):
        require(len(sites) == len(rounds) == 3)
        local = mean(sites) if None not in sites else None
        a, b, c = rounds
        reports[seed] = dict(pool=pool, local=local, first=a, second=b, final=c,
                             versus_pool=difference(c,pool), versus_local=difference(c,local),
                             change21=difference(b,a), change32=difference(c,b),
                             change31=difference(c,a))
    return dict(seeds=list(reports), statistics={
        key: summary(row[key] for row in reports.values()) for key in reports[min(reports)]})
