import contextlib
import io


def run_python(code: str) -> str:
    blocked = ["import os", "import sys", "subprocess", "shutil", "open(", "eval(", "exec(", "__import__"]
    if any(b in code for b in blocked):
        return "보안상 제한된 코드가 포함되어 실행할 수 없습니다."

    stdout_buf = io.StringIO()
    local_ns: dict = {}
    try:
        with contextlib.redirect_stdout(stdout_buf):
            exec(code, {"__builtins__": {"print": print, "len": len, "range": range, "sum": sum, "min": min, "max": max, "round": round, "abs": abs, "sorted": sorted, "enumerate": enumerate, "zip": zip, "dict": dict, "list": list, "set": set, "tuple": tuple}}, local_ns)
        output = stdout_buf.getvalue().strip()
        return output[:3000] if output else "실행 완료 (출력 없음)"
    except Exception as e:
        return f"Python 실행 오류: {e}"