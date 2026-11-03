from typing import NamedTuple

from CAS.exceptions import TokenError


__all__ = ['Token', 'tokenize', 'clean_tokens', 'number', 'alpha', 'operator', 'bracket']


# TODO underscores


class Token(NamedTuple):
    sym: str
    type: int


number = 1
alpha = 2
operator = 3
bracket = 4


def char_type(char: str) -> int:
    if char.isdecimal() or char == '.': return number
    if char.isalpha(): return alpha
    if char in ('+', '-', '*', '/', '^'): return operator
    if char in ('(', ')', '[', ']', '{', '}'): return bracket
    raise TokenError(f"Bad character: '{char}'")


def tokenize(s: str) -> list[Token]:
    tokens = []
    curr_token = s[0]
    curr_type = char_type(s[0])
    for curr_char in s[1:]:
        if curr_char == ' ':
            continue
        if char_type(curr_char) == curr_type == number:
            curr_token += curr_char
            continue
        tokens.append(Token(curr_token, curr_type))
        curr_type = char_type(curr_char)
        curr_token = curr_char

    tokens.append(Token(curr_token, curr_type))
    return tokens


def clean_tokens(tokens: list[Token]) -> list[Token]:
    for token in tokens:
        if token.sym.count('.') > 1:
            raise TokenError(f"Invalid token: '{token.sym}'")
    new_tokens = [tokens[0]]
    prev_token = tokens[0]
    for curr_token in tokens[1:]:
        if (
                prev_token.type in (number, alpha) and curr_token.type == alpha or
                prev_token.sym == ')' and curr_token.sym == '(' or
                prev_token.sym == ')' and curr_token.type in (number, alpha) or
                prev_token.type in (number, alpha) and curr_token.sym == '('
        ):
            new_tokens.append(Token('*', char_type('*')))
        if prev_token.type == alpha and curr_token.type == number:
            # Alphabet followed by number
            raise TokenError(f"Invalid token sequence: '{prev_token.sym}{curr_token.sym}'")
        if prev_token.type == curr_token.type == operator:
            # Consecutive operators
            raise TokenError(f"Invalid token sequence: '{prev_token.sym}{curr_token.sym}'")
        new_tokens.append(curr_token)
        prev_token = curr_token
    return new_tokens


if __name__ == '__main__':
    tokens = tokenize('1.5.')
    print(tokens)
    print(clean_tokens(tokens))