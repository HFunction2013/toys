import subprocess
import tempfile
import os

# Canonical verdict codes. Submissions store the code itself, and the ranking
# query counts exactly these values, so the two sides always agree.
AC = "AC"
WA = "WA"
CE = "CE"
TLE = "TLE"
RE = "RE"

# Message shown when a testcase passes; stored results use the code above.
AC_MESSAGE = "AC 通过"


def judge(stdin, expected, code):
    """Compile and run `code` against one testcase.

    Returns a (verdict, message) pair: `verdict` is one of the canonical codes
    above (the value that goes into Submission.result), `message` is the
    human-readable detail shown right after submitting.
    """
    cpp_name = None
    exe_name = None
    try:
        with tempfile.NamedTemporaryFile(suffix='.cpp', delete=False) as cpp_file:
            cpp_file.write(code.encode())
            cpp_name = cpp_file.name

        exe_name = cpp_name + ".exe"

        # 编译：去掉 timeout，不限制编译时间
        compile_result = subprocess.run(
            ['g++', cpp_name, '-o', exe_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        if compile_result.returncode != 0:
            err = compile_result.stderr.decode(errors='replace')
            return CE, f"编译错误 CE\n{err[:200]}"

        run_result = subprocess.run(
            [exe_name],
            input=stdin.encode(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=3
        )

        output = run_result.stdout.decode(errors='replace').strip()
        expected = expected.strip()

        if output == expected:
            return AC, AC_MESSAGE
        return WA, f"WA 错误\n你的输出：{output}\n标准答案：{expected}"

    except subprocess.TimeoutExpired:
        return TLE, "TLE 超时"
    except Exception as e:
        return RE, f"系统错误：{str(e)}"
    finally:
        # 无论 AC / CE / TLE 都要清掉临时文件，否则会在临时目录堆积
        for path in (cpp_name, exe_name):
            if path and os.path.exists(path):
                try:
                    os.unlink(path)
                except OSError:
                    pass
