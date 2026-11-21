import pytest

from CAS.form import *
from CAS.core import *
from CAS.interval import *


class TestLeaf:
    def test_num(self):
        form = FormNum(1)
        assert match(form, one) == ({}, {})
        assert not match(form, Num(2))
        assert not match(form, x)

    def test_var(self):
        form = FormVar('x')
        assert match(form, x) == ({}, {form: x})
        assert not match(form, one)

    @pytest.mark.parametrize(
        'form',
        [
            FormWild('x'),
            FormWild('x', whitelist=(x, y)),
            FormWild('x', blacklist=(y, z)),
            FormWild('x', types=(Var, Num)),
        ]
    )
    def test_wild_correct(self, form):
        assert match(form, x) == ({}, {form: x})

    @pytest.mark.parametrize(
        'form',
        [
            FormWild('x', whitelist=(y, z)),
            FormWild('x', blacklist=(x, y)),
            FormWild('x', types=(Sum, Prod)),
        ]
    )
    def test_wild_wrong(self, form):
        assert not match(form, x)

    @pytest.mark.parametrize('form', [FormConst('a'), FormConst('a', domain=Interval(zero, Num(5)))])
    @pytest.mark.parametrize('expr', [one, Num(2)**(Num(2)**neg_one)])
    def test_const_correct(self, form, expr):
        assert match(form, expr) == ({form: expr}, {})

    def test_const_wrong(self):
        form = FormConst('a', domain=Interval(zero, one))
        assert not match(form, x)
        assert not match(form, one)
        assert not match(form, one + one)


class TestSum:
    pass
