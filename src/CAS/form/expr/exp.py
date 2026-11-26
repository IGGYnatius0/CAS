from functools import cached_property

from .registry import FORMS
from .base import FormExpBase
from .utils import make_form

from CAS.core import zero, one, Exp


class FormExp(FormExpBase):
    def __init__(self, base, power):
        self.base = make_form(base)
        self.power = make_form(power)

    def match(self, expr, var_map):
        if expr.isnum:
            if expr == one and (b1 := self.base.match(one, var_map.copy())):
                return b1
            if (expr == zero and
                (b0 := self.base.match(zero, var_map.copy())) and
                not self.power.match(zero, var_map.copy())):
                return b0
            if self.isconst and expr != one and expr != zero:
                return FORMS.SingleConstraint(self, expr, var_map.copy())
            return False
        if not isinstance(expr, Exp):
            return self.match(Exp(expr, one), var_map.copy())
        matches = FORMS.MultiConstraint(2)
        matches[0, 0] = self.base.match(expr.base, var_map.copy())
        matches[1, 1] = self.power.match(expr.power, var_map.copy())
        if matches.check_validity():
            return matches
        return False

    @cached_property
    def isnum(self):
        return self.base.isnum and self.power.isnum

    @cached_property
    def isconst(self):
        return self.base.isconst and self.power.isconst

    @cached_property
    def get_consts(self):
        return self.base.get_consts | self.power.get_consts

    @cached_property
    def get_vars(self):
        return self.base.get_vars | self.power.get_vars

    def apply(self, func, args=(), to_iter=False):
        exp = func(self.base, *args), func(self.power, *args)
        if to_iter:
            return exp
        return FormExp(*exp)


FORMS.exp = FormExp