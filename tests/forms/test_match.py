import pytest
from pytest import param

from CAS.form import *
from CAS.form.expr.constraints import SingleConstraint, MultiConstraint
from CAS.core import *
from CAS.interval import *


def get_constraint(constr):
    if constr is False:
        return False
    if isinstance(constr, SingleConstraint):
        return constr.form, constr.value
    return [[get_constraint(j) for j in i] for i in constr.matches]


def test_match(form, expr):
    return get_constraint(form.match(expr, {}))

# test_match starts with test so need to prevent pytest from treating it as a test
test_match.__test__ = False


class TestLeaf:
    def test_num(self):
        form = FormNum(1)
        assert test_match(form, one) == (None, None)
        assert not test_match(form, Num(2))
        assert not test_match(form, x)

    def test_var(self):
        form = FormVar('x')
        assert test_match(form, x) == (form, x)
        assert not test_match(form, one)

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
        assert test_match(form, x) == (form, x)

    @pytest.mark.parametrize(
        'form',
        [
            FormWild('x', whitelist=(y, z)),
            FormWild('x', blacklist=(x, y)),
            FormWild('x', types=(Sum, Prod)),
        ]
    )
    def test_wild_wrong(self, form):
        assert not test_match(form, x)

    @pytest.mark.parametrize('form', [FormConst('a'), FormConst('a', domain=Interval(zero, Num(5)))])
    @pytest.mark.parametrize('expr', [one, Num(2)**(Num(2)**neg_one)])
    def test_const_correct(self, form, expr):
        assert test_match(form, expr) == (form, expr)

    def test_const_wrong(self):
        form = FormConst('a', domain=Interval(zero, one))
        assert not test_match(form, x)
        assert not test_match(form, one)
        assert not test_match(form, one + one)


fsum = fa + fb


class TestSum:
    @pytest.mark.parametrize(
        'form,expr,expected',
        [
            param(fsum, one, (fsum, one), id='sum of consts; num'),
            param(fsum, one, (fsum, one), id='sum of consts; zero'),
            param(fx + fa, x,
                  [[(fx, x), False], [False, (fa, zero)]],
                  id='padding'),
            param(fx + fa, x + one,
                  [[(fx, x), False], [False, (fa, one)]],
                  id='correct case'),
            param(fa + fx + fy, x + one + zero,
                  [[False, (fa, one), (fa, zero)],
                   [(fx, x), False, False],
                   [(fy, x), False, False]],
                  id='check_validity pass')
        ]
    )
    def test(self, form, expr, expected):
        assert test_match(form, expr) == expected

    @pytest.mark.parametrize(
        'form,expr',
        [
            param(fa + fx, one, id='sum of non consts; num'),
            param(fsum, x + y + z, id='len of form terms < len of expr terms'),
            param(fx + fa, x + y, id='check_validity fail')
        ]
    )
    def test_wrong(self, form, expr):
        assert not test_match(form, expr)


fprod = fa * fb


class TestProd:
    @pytest.mark.parametrize(
        'form,expr,expected',
        [
            param(fprod, one, (fprod, one), id='prod of consts; num'),
            param(fprod, one, (fprod, one), id='prod of consts; zero'),
            param(fx * fa, x,
                  [[(fx, x), False], [False, (fa, one)]],
                  id='padding'),
            param(fx * fa, x * one,
                  [[(fx, x), False], [False, (fa, one)]],
                  id='correct case'),
            param(fa * fx * fy, x * one * zero,
                  [[False, (fa, one), (fa, zero)],
                   [(fx, x), False, False],
                   [(fy, x), False, False]],
                  id='check_validity pass')
        ]
    )
    def test(self, form, expr, expected):
        assert test_match(form, expr) == expected

    @pytest.mark.parametrize(
        'form,expr',
        [
            param(fa * fx, one, id='prod of non consts; num'),
            param(fprod, x * y * z, id='len of form factors < len of expr factors'),
            param(fx * zero, one, id='zero; nonzero'),
            param(fx * fa, x * y, id='check_validity fail')
        ]
    )
    def test_wrong(self, form, expr):
        assert not test_match(form, expr)


class TestFrac:
    @pytest.mark.parametrize(
        'form,expr,expected',
        [
            param(fzero / fx, zero, (None, None), id='numer zero'),
            param(fx / fa, x,
                  [[(fx, x), False], [False, (fa, one)]],
                  id='padding'),
            param(fa / fx, one / x,
                  [[(fa, one), False], [False, (fx, x)]],
                  id='correct case')
        ]
    )
    def test(self, form, expr, expected):
        assert test_match(form, expr) == expected

    @pytest.mark.parametrize(
        'form,expr',
        [param(fa / fx, one, id='frac; nonzero')]
    )
    def test_wrong(self, form, expr):
        assert not test_match(form, expr)


class TestExp:
    @pytest.mark.parametrize(
        'form,expr,expected',
        [
            param(fone ** fx, one, (None, None), id='base 1'),
            param(fzero ** fx, zero, (None, None), id='base 0'),
            param(fa ** fb, Num(2), (fa ** fb, Num(2)), id='const, isnum'),
            param(fx ** fa, x,
                  [[(fx, x), False], [False, (fa, one)]],
                  id='padding'),
            param(fx ** fy, x ** y,
                  [[(fx, x), False], [False, (fy, y)]],
                  id='correct case')
        ]
    )
    def test(self, form, expr, expected):
        assert test_match(form, expr) == expected

    @pytest.mark.parametrize(
        'form,expr',
        [
            (fzero ** fx, one),
            (fzero ** fzero, zero),
            (fx ** fone, Num(2))
        ]
    )
    def test_wrong(self, form, expr):
        assert not test_match(form, expr)