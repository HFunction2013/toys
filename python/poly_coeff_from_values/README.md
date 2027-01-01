# poly_coeff_from_values

Given the values `f(1), f(2), ..., f(n+1)` of a degree-`n` polynomial `P(x)`, print every
coefficient `a[k]` as an explicit linear combination of those values.

The coefficients come from Lagrange interpolation and are computed with exact rational
arithmetic (`fractions.Fraction`), so the printed formulas contain no floating-point noise.

## Usage

```bash
python3 poly_coeff_from_values.py 2
python3 poly_coeff_from_values.py 3 --no-test
python3 poly_coeff_from_values.py --no-formal 3
```

| Argument / option | Meaning |
|---|---|
| `n` | degree of the polynomial (prompted on stdin if omitted) |
| `--no-test` | skip the 200-case randomized formula check |
| `--no-formal` | print a compact header instead of the full formula banner |

No third-party dependencies; Python 3 only.

## Example

```text
$ python3 poly_coeff_from_values.py 2
✅ n = 2 通过 200 次随机测试

一元2次方程 P(x) = a[2]x^2 + a[1]x^1 + ... + a[1]x + a[0]
系数用f(1), f(2), ..., f(3)表示为：

a[0] = 3*f(1) - 3*f(2) + f(3)
a[1] = -5/2*f(1) + 4*f(2) - 3/2*f(3)
a[2] = 1/2*f(1) - f(2) + 1/2*f(3)
```
