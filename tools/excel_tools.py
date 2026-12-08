from pathlib import Path
import pandas as pd
from config import BASE_DIR, UPLOADS_DIR


def analyze_excel(path_str: str, sheet: str | int | None = None) -> str:
    try:
        p = Path(path_str)
        target = p if p.is_absolute() else (UPLOADS_DIR / p.name if (UPLOADS_DIR / p.name).exists() else BASE_DIR / p)
        if not target.exists():
            return f"엑셀/CSV 파일을 찾을 수 없습니다: {path_str}"

        if target.suffix.lower() == ".csv":
            df = pd.read_csv(target)
        else:
            df = pd.read_excel(target, sheet_name=sheet or 0)

        summary = [
            f"파일명: {target.name}",
            f"행/열 수: {df.shape[0]}행 x {df.shape[1]}열",
            f"컬럼 목록: {', '.join(map(str, df.columns))}",
            "\n[상위 5행 미리보기]",
            df.head(5).to_string(),
        ]
        numeric_df = df.select_dtypes(include="number")
        if not numeric_df.empty:
            summary.append("\n[숫자 컬럼 기초통계]")
            summary.append(numeric_df.describe().to_string())

        return "\n".join(summary)[:4000]
    except Exception as e:
        return f"엑셀/CSV 분석 오류: {e}"