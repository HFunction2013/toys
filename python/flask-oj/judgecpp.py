import subprocess
import tempfile
import os
import sys

def judge(stdin, expected, code):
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
            err = compile_result.stderr.decode()
            return f"编译错误 CE\n{err[:200]}"

        run_result = subprocess.run(
            [exe_name],
            input=stdin.encode(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=3
        )

        os.unlink(cpp_name)
        if os.path.exists(exe_name):
            os.unlink(exe_name)

        output = run_result.stdout.decode().strip()
        expected = expected.strip()

        if output == expected:
            return "AC 通过"
        else:
            return f"WA 错误\n你的输出：{output}\n标准答案：{expected}"

    except subprocess.TimeoutExpired:
        return "TLE 超时"
    except Exception as e:
        return f"系统错误：{str(e)}"