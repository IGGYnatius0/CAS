from functools import singledispatch

from .tokenize import *
from CAS.core import *
from CAS.core.expr.utils import make_num


__all__ = ['parse']


def _priority(token: Token) -> int:
    if token.sym == '^': return 3
    if token.sym in '*/': return 2
    if token.sym in '+-': return 1


def shunting_yard(tokens: list[Token]) -> list[Token]:
    output = []
    operators = []
    for token in tokens:
        if token.type in (number, alpha):
            output.append(token)

        elif token.type == operator:
            while len(operators) > 0:
                op = operators[-1]
                if op.type != operator or \
                    not (_priority(op) > _priority(token) or
                         (_priority(op) == _priority(token) and token.sym != '^')):
                    break
                output.append(operators.pop())
            operators.append(token)

        elif token.sym == '(':
            operators.append(token)

        elif token.sym == ')':
            while operators[-1].sym != '(':
                output.append(operators.pop())
            operators.pop()

    # Elements of a stack have to be popped so if I use extend I have to reverse first
    output.extend(operators[::-1])
    return output


@singledispatch
def _smart_minus(expr: CoreExprBase):
    pass


@_smart_minus.register(Var)
@_smart_minus.register(Sum)
@_smart_minus.register(Exp)
@_smart_minus.register(Func)
def _(expr):
    return Prod([neg_one, expr])


@_smart_minus.register(Num)
def _(num):
    return Num(-num.value)


@_smart_minus.register(Frac)
def _(frac):
    return Frac(_smart_minus(frac.numer), frac.denom)


@_smart_minus.register(Prod)
def _(prod):
    factors = []
    minused = False
    for factor in prod.factors:
        if minused:
            factors.append(factor)
        if isinstance(factor, Num) or (isinstance(factor, Frac) and factor.isnum):
            factors.append(_smart_minus(factor))
            minused = True
        else:
            factors.append(factor)
    if not minused:
        factors.insert(0, neg_one)
    return Prod(factors)


def _leaf2expr(token: Token):
    if token.type == number:
        return make_num(float(token.sym))
    if token.type == alpha:
        return Var(token.sym)


def _op2expr(op: Token, x: CoreExprBase, y: CoreExprBase):
    if op.sym == '+':
        return Sum([x, y])
    if op.sym == '-':
        return Sum([x, _smart_minus(y)])
    if op.sym == '*':
        return Prod([x, y])
    if op.sym == '/':
        return Frac(x, y)
    if op.sym == '^':
        return Exp(x, y)


def parse_rpn(tokens: list[Token]):
    stack = []
    expr = None
    for token in tokens:
        if token.type in (number, alpha):
            stack.append(_leaf2expr(token))
        elif token.type == operator:
            x = stack.pop()
            y = stack.pop()
            expr = _op2expr(token, y, x)
            stack.append(expr)
    return expr


def parse(s: str):
    tokens = tokenize(s)
    tokens = clean_tokens(tokens)
    rpn = shunting_yard(tokens)
    expr = parse_rpn(rpn)
    return expr


if __name__ == '__main__':
    tokens = clean_tokens(tokenize('2x^2+3x+6'))
    rpn = shunting_yard(tokens)
    expr = parse_rpn(rpn)
    print(expr)