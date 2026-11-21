from functools import singledispatch
from collections import defaultdict
from itertools import product

from CAS.core import *
from CAS.interval import *


def _combine_domains(d1: dict, d2: dict) -> dict:
    pass


def compute_domain(expr: CoreExprBase) -> BaseInterval:
    pass


@singledispatch
def _domain(expr: CoreExprBase) -> list[dict]:
    # list of (dicts of domains) that are independent of each other,
    # which must therefore be itertools.producted together
    pass


@_domain.register(Num)
@_domain.register(Var)
def _(expr):
    return []


@_domain.register(Sum)
@_domain.register(Prod)
def _(expr):
    domains = expr.apply(_domain, to_iter=True)
    output = [{}]
    for d in domains:
        d[0]
    return output


nonzero = ~Interval(0, 0)


@_domain.register(Frac)
def _(frac):
    pass


@_domain.register(Exp)
def _(exp):
    pass