import pytest

from CAS.core import *
from CAS.core.expr.utils import make_num


@pytest.mark.parametrize("value", [0.0, '1'])
def test_num_errors(value):
    with pytest.raises(TypeError):
        Num(value)


def test_int():
    assert Num(1).value == 1


def test_var_error():
    with pytest.raises(TypeError):
        Var(1)


def test_make_num():
    assert make_num(0.2) == Frac(1, 5)