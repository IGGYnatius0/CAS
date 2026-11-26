from functools import cached_property

from .registry import FORMS
from .base import FormFracBase
from .utils import make_form

from CAS.core import zero, one, Frac


class FormFrac(FormFracBase):
    def __init__(self, numer, denom):
        self.numer = make_form(numer)
        self.denom = make_form(denom)

    def match(self, expr, var_map):
        if expr.isnum:
            if expr == zero:
                return self.numer.match(zero, var_map.copy())
            if self.isconst:
                return self.match(Frac(expr, one), var_map.copy())
            return False
        if not isinstance(expr, Frac):
            return self.match(Frac(expr, one), var_map.copy())
        matches = FORMS.MultiConstraint(2)
        matches[0, 0] = self.numer.match(expr.numer, var_map.copy())
        matches[1, 1] = self.denom.match(expr.denom, var_map.copy())
        if matches.check_validity():
            return matches
        return False

    @cached_property
    def isnum(self):
        return self.numer.isnum and self.denom.isnum

    @cached_property
    def isconst(self):
        return self.numer.isconst and self.denom.isconst

    @cached_property
    def get_consts(self):
        return self.numer.get_consts | self.denom.get_consts

    @cached_property
    def get_vars(self):
        return self.numer.get_vars | self.denom.get_vars

    def apply(self, func, args=(), to_iter=False):
        frac = func(self.numer, *args), func(self.denom, *args)
        if to_iter:
            return frac
        return FormFrac(*frac)


FORMS.frac = FormFrac