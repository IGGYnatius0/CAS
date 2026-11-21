from CAS.core import *
from .zero_prod import solve as zero_solve
from .polynomial import solve as poly_solve
from .rational import solve as rational_solve
from .algebraic import solve as alg_solve

from CAS.parser import parse


solvers = (
    zero_solve,
    poly_solve,
    rational_solve,
    alg_solve,
)


def solve(expr): # TODO use SolveGroup?
    expr = simplify(expr)
    for solver in solvers:
        result = solver(expr, solve)
        if result:
            return [simplify(r) for r in result]
    return []


if __name__ == '__main__':
    expr = parse('((x-4)^2(x+2))/(x-4)')
    print(expr)
    solns = solve(expr)
    for soln in solns:
        print(soln)
        print(evaluate(soln))
        print()