from functools import cached_property

from .registry import EXPRS
from .base import CoreVarBase

from CAS.exceptions import BadMethodError


class Var(CoreVarBase):
    def __init__(self, symbol: str):
        if not isinstance(symbol, str):
            raise TypeError("Symbol must be a string")
        self.sym = symbol

    @cached_property
    def get_vars(self):
        return {self}

    @cached_property
    def isnum(self):
        return False

    def copy(self):
        return self # Can do this because strings are immutable

    def apply(self, func, args=(), to_iter=False):
        raise BadMethodError("Cannot use .apply method on Var")


EXPRS.var = Var