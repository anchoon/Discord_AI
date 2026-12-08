from pathlib import Path
from config import BASE_DIR, KNOWLEDGE_DIR, OUTPUTS_DIR, UPLOADS_DIR


def _resolve_safe_path(path_str: str) -> Path:
    p = Path(path_str)
    if p.is_absolute():
        candidate = p.resolve()
    else:
        # uploads, outputs, data/knowledge 기준 우선 탐색 후 BASE_DIR 기준 확인
        for base in (UPLOADS_DIR, OUTPUTS_DIR, KNOWLEDGE_DIR, BASE_DIR):
            test_path = (base / p).resolve()
            if test_path.exists():
                candidate = test_path
                break
        else:
            candidate = (BASE_DIR / p).resolve()

    if BASE_DIR.resolve() not in candidate.parents and candidate != BASE_DIR.resolve():
        raise ValueError("프로젝트 외부 경로에는 접근할 수 없습니다.")
    return candidate


def read_file(path_str: str) -> str:
    try:
        target = _resolve_safe_path(path_str)
        if not target.exists() or not target.is_file():
            return f"파일을 찾을 수 없습니다: {path_str}"
        content = target.read_text(encoding="utf-8", errors="replace")
        return content[:4000]
    except Exception as e:
        return f"파일 읽기 오류: {e}"


def write_file(filename: str, content: str) -> str:
    try:
        safe_name = Path(filename).name or "output.txt"
        out_path = (OUTPUTS_DIR / safe_name).resolve()
        out_path.write_text(content, encoding="utf-8")
        return f"파일 저장 완료: outputs/{safe_name}"
    except Exception as e:
        return f"파일 저장 오류: {e}"