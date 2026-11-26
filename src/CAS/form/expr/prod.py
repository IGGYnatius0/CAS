from functools import cached_property

from .registry import FORMS
from .base import FormProdBase
from .utils import make_form

from CAS.core import zero, one, Prod


class FormProd(FormProdBase):
    def __init__(self, factors):
        # TODO functionality for products/large number of factors
        self.factors = [make_form(factor) for factor in factors]
        if not self.factors:
            self.factors = [FORMS.one]

    def match(self, expr, var_map):
        if expr.isnum:
            if self.isconst:
                return FORMS.SingleConstraint(self, expr, var_map.copy())
            # TODO add path for expr == 1 (like expr == 0 for sum)
            if expr == zero:
                # TODO logic is wrong here!
                # If expr is zero, still can be matched if any of the factors match with zero
                # since a zero in FormProd will make the whole thing zero
                consts = [f for f in self.factors if f.isconst]
                if not consts:
                    return False
                return FormProd(consts).match(zero, var_map.copy())
            return False
        if isinstance(expr, Prod) and len(self.factors) != len(expr.factors):
            if len(expr.factors) > len(self.factors):
                return False
            # Padding by *1
            ones = [one] * (len(self.factors) - len(expr.factors))
            factors = expr.factors + ones
            return self.match(Prod(factors), var_map.copy())
        if not isinstance(expr, Prod):
            # Padding by *1
            ones = [one] * (len(self.factors) - 1)
            return self.match(Prod([expr] + ones), var_map.copy())
        matches = FORMS.MultiConstraint(len(self.factors))
        for i, ff in enumerate(self.factors):
            for j, ef in enumerate(expr.factors):
                match = ff.match(ef, var_map.copy())
                if match:
                    matches[i, j] = match
        if matches.check_validity():
            return matches
        return False

    @cached_property
    def isnum(self):
        for factor in self.factors:
            if not factor.isnum:
                return False
        return True

    @cached_property
    def isconst(self):
        for factor in self.factors:
            if not factor.isconst:
                return False
        return True

    @cached_property
    def get_consts(self):
        return set.union(*[factor.get_consts for factor in self.factors])

    @cached_property
    def get_vars(self):
        return set.union(*[factor.get_vars for factor in self.factors])

    def apply(self, func, args=(), to_iter=False):
        prod = [func(factor, *args) for factor in self.factors]
        if to_iter:
            return prod
        return FormProd(prod)


FORMS.prod = FormProd