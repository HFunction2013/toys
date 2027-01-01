from fractions import Fraction
from math import comb
import random
import sys

def format_fraction(fr):
    """格式化分数"""
    if fr.denominator == 1:
        return str(fr.numerator)
    return f"{fr.numerator}/{fr.denominator}"

def format_term(coeff, f_index):
    """格式化单个项"""
    if coeff == 0:
        return None
    f_str = f"f({f_index})"
    if coeff == 1:
        return f_str
    elif coeff == -1:
        return f"-{f_str}"
    else:
        return f"{format_fraction(coeff)}*{f_str}"

def format_expression(terms):
    """组合多个项"""
    if not terms:
        return "0"
    result = terms[0]
    for term in terms[1:]:
        if term.startswith("-"):
            result += f" - {term[1:]}"
        else:
            result += f" + {term}"
    return result

def calculate_coefficients_fast(n):
    """拉格朗日插值法计算系数"""
    coeff_exprs = [[] for _ in range(n + 1)]
    x_points = list(range(1, n + 2))
    
    for i in range(n + 1):
        basis_coeffs = [Fraction(0) for _ in range(n + 1)]
        basis_coeffs[0] = Fraction(1)
        
        denominator = Fraction(1)
        for j in range(n + 1):
            if i != j:
                new_coeffs = [Fraction(0) for _ in range(n + 1)]
                for k in range(n):
                    new_coeffs[k + 1] += basis_coeffs[k]
                    new_coeffs[k] -= basis_coeffs[k] * x_points[j]
                basis_coeffs = new_coeffs
                denominator *= (x_points[i] - x_points[j])
        
        for k in range(n + 1):
            coeff = basis_coeffs[k] / denominator
            if coeff != 0:
                coeff_exprs[k].append((coeff, i + 1))
    
    return coeff_exprs

def evaluate_expression(expr_terms, f_values):
    """用具体的f值计算表达式的数值"""
    result = Fraction(0)
    for coeff, f_idx in expr_terms:
        result += coeff * f_values[f_idx - 1]
    return result

def verify_formula(n, num_tests=200):
    """随机生成多项式验证公式正确性"""
    for test in range(num_tests):
        true_coeffs = [random.randint(-10, 10) for _ in range(n + 1)]
        
        f_values = []
        for x in range(1, n + 2):
            value = sum(true_coeffs[i] * (x ** i) for i in range(n + 1))
            f_values.append(value)
        
        coeff_exprs = calculate_coefficients_fast(n)
        computed_coeffs = []
        for i in range(n + 1):
            computed_coeffs.append(evaluate_expression(coeff_exprs[i], f_values))
        
        for i in range(n + 1):
            if computed_coeffs[i] != true_coeffs[i]:
                print(f"❌ 测试 {test + 1} 失败！")
                print(f"真实 a[{i}] = {true_coeffs[i]}")
                print(f"计算 a[{i}] = {computed_coeffs[i]}")
                return False
    
    return True

def main():
    # 解析命令行参数
    no_formal = "--no-formal" in sys.argv
    no_test = "--no-test" in sys.argv
    
    # 从命令行参数获取n（如果提供），否则手动输入
    n = None
    for arg in sys.argv[1:]:
        if arg.isdigit():
            n = int(arg)
            break
    
    if n is None:
        n = int(input("请输入n: "))
    
    # 验证公式（除非指定--no-test）
    if not no_test:
        passed = verify_formula(n)
        if passed:
            if not no_formal:
                print(f"✅ n = {n} 通过 200 次随机测试")
        else:
            print("❌ 验证失败！")
            return
    
    # 计算系数表达式
    coeff_exprs = calculate_coefficients_fast(n)
    
    # 输出结果
    if not no_formal:
        print(f"\n一元{n}次方程 P(x) = a[{n}]x^{n} + a[{n-1}]x^{n-1} + ... + a[1]x + a[0]")
        print(f"系数用f(1), f(2), ..., f({n+1})表示为：\n")
    else:
        print(f"\nP(x) = a[{n}]x^{n} + ... + a[1]x + a[0]，系数用 f(1)..f({n+1}) 表示：\n")
    
    for i in range(n + 1):
        formatted_terms = []
        for coeff, f_idx in coeff_exprs[i]:
            term = format_term(coeff, f_idx)
            if term:
                formatted_terms.append(term)
        
        expr = format_expression(formatted_terms)
        print(f"a[{i}] = {expr}")

if __name__ == "__main__":
    main()
