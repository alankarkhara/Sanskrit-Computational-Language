"""Pure exact arithmetic and bounded linear algebra for SCL RC4.

All numeric inputs are built-in int or Fraction, never bool or float. Each
numerator and denominator is limited to 512 bits. Outputs are exact, reduced
Fractions or canonical integers (and lists thereof), bounded to 12,000
bits per component to permit portable decimal serialization. Shape limits
are per invocation; no implicit conversion, external resources or machine rounding.
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd as _gcd, lcm as _lcm


class MathOpError(ValueError):
    """An out-of-domain input or unsupported size in the exact fragment."""


MAX_INPUT_BITS = 512
MAX_RESULT_BITS = 12000
MAX_EXPONENT = 32
MAX_SEQUENCE = 64
MAX_MATRIX_DIMENSION = 8


def _rational(value, label='number'):
    if type(value) not in (int, Fraction):
        raise MathOpError(f'{label} must be an exact int or Fraction')
    f = Fraction(value)
    if max(f.numerator.bit_length(), f.denominator.bit_length()) > MAX_INPUT_BITS:
        raise MathOpError(f'{label} exceeds {MAX_INPUT_BITS}-bit input limit')
    return f


def _integral(value, label='number'):
    f = _rational(value, label)
    if f.denominator != 1:
        raise MathOpError(f'{label} must be integral')
    return f.numerator


def _normalized(f):
    if max(f.numerator.bit_length(), f.denominator.bit_length()) > MAX_RESULT_BITS:
        raise MathOpError(f'result exceeds {MAX_RESULT_BITS}-bit component limit')
    return f.numerator if f.denominator == 1 else f


def _sequence(seq, limit, label):
    if type(seq) not in (list, tuple) or not 1 <= len(seq) <= limit:
        raise MathOpError(f'{label} must be a list/tuple of length 1..{limit}')
    return seq


def _vector(vector, label='vector', limit=MAX_SEQUENCE):
    return [_rational(v, label) for v in _sequence(vector, limit, label)]


def _matrix(matrix, label='matrix'):
    rows = [_vector(row, f'{label} row', MAX_MATRIX_DIMENSION)
            for row in _sequence(matrix, MAX_MATRIX_DIMENSION, label)]
    if any(len(row) != len(rows[0]) for row in rows):
        raise MathOpError(f'{label} must be rectangular')
    return rows


def add(a, b):
    return _normalized(_rational(a) + _rational(b))


def subtract(a, b):
    return _normalized(_rational(a) - _rational(b))


def multiply(a, b):
    return _normalized(_rational(a) * _rational(b))


def divide(a, b):
    x, y = _rational(a), _rational(b)
    if not y:
        raise MathOpError('division by zero')
    return _normalized(x / y)


def gcd(a, b):
    return _gcd(_integral(a), _integral(b))


def lcm(a, b):
    return _lcm(_integral(a), _integral(b))


def modulo(a, b):
    """Euclidean remainder; a = q*b + r with 0 <= r < abs(b)."""
    x, y = _integral(a), _integral(b)
    if y == 0:
        raise MathOpError('modulus by zero')
    return x % abs(y)


def power(a, b):
    """Integer powers with abs(exponent) <= 32; zero to zero returns one."""
    x, exponent = _rational(a), _integral(b, 'exponent')
    if abs(exponent) > MAX_EXPONENT:
        raise MathOpError(f'exponent must be in -{MAX_EXPONENT}..{MAX_EXPONENT}')
    if x == 0 and exponent < 0:
        raise MathOpError('zero cannot have a negative exponent')
    return _normalized(x ** exponent)


def _dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def dot(a, b):
    x, y = _vector(a, 'left vector'), _vector(b, 'right vector')
    if len(x) != len(y):
        raise MathOpError('dot product requires vectors of equal length')
    return _normalized(_dot(x, y))


def matrix_multiply(a, b):
    x, y = _matrix(a, 'left matrix'), _matrix(b, 'right matrix')
    if len(x[0]) != len(y):
        raise MathOpError('matrix multiplication dimension mismatch')
    columns = list(zip(*y))
    return [[_normalized(_dot(row, column)) for column in columns] for row in x]


def _triangle(matrix, *, pivot_cols):
    """Exact Gaussian elimination; mutate a private copy, count row swaps."""
    sign = 1
    for i in range(pivot_cols):
        pivot = next((j for j in range(i, len(matrix)) if matrix[j][i]), None)
        if pivot is None:
            return 0
        if i != pivot:
            matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
            sign = -sign
        for j in range(i + 1, len(matrix)):
            if not matrix[j][i]:
                continue
            scale = matrix[j][i] / matrix[i][i]
            matrix[j][i] = Fraction(0)
            for k in range(i + 1, len(matrix[j])):
                matrix[j][k] -= scale * matrix[i][k]
    return sign


def determinant(matrix):
    a = _matrix(matrix)
    n = len(a)
    if len(a[0]) != n:
        raise MathOpError('determinant requires a square matrix')
    sign = _triangle(a, pivot_cols=n)
    det = Fraction(sign)
    if sign:
        for i in range(n):
            det *= a[i][i]
    return _normalized(det)


def solve_linear(matrix, rhs):
    """Solve A*x=b exactly for square nonsingular A, not a least-squares fit."""
    a = _matrix(matrix)
    b = _vector(rhs, 'right-hand vector', MAX_MATRIX_DIMENSION)
    n = len(a)
    if len(a[0]) != n or len(b) != n:
        raise MathOpError('linear solve requires a square matrix and matching vector')
    for row, value in zip(a, b):
        row.append(value)
    if not _triangle(a, pivot_cols=n):
        raise MathOpError('linear solve requires a nonsingular matrix')
    x = [Fraction(0)] * n
    for i in range(n - 1, -1, -1):
        x[i] = (a[i][n] - _dot(a[i][i + 1:n], x[i + 1:])) / a[i][i]
    return [_normalized(value) for value in x]


def mean(values):
    x = _vector(values, 'sample')
    return _normalized(sum(x, Fraction(0)) / len(x))


def median(values):
    x = sorted(_vector(values, 'sample'))
    middle = len(x) // 2
    return _normalized(x[middle] if len(x) % 2 else (x[middle - 1] + x[middle]) / 2)


OPS = {operation.__name__: operation for operation in (
    add, subtract, multiply, divide, gcd, lcm, modulo, power, dot,
    matrix_multiply, determinant, solve_linear, mean, median,
)}

# Numeric comparisons use the same exact domain as arithmetic. Boolean
# equality/coercion is deliberately not part of this numeric API.
def equal(a,b):
    return _rational(a)==_rational(b)

def less_than(a,b):
    return _rational(a)<_rational(b)

def less_or_equal(a,b):
    return _rational(a)<=_rational(b)

OPS.update(equal=equal,less_than=less_than,less_or_equal=less_or_equal)
