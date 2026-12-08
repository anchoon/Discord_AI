import json
import shutil
import subprocess
from urllib.parse import quote_plus


def fetch_shorts_candidates(query_or_url: str, limit: int = 10) -> str:
    """
    유튜브 검색어, 채널 URL, 또는 영상 URL을 받아 쇼츠 소재 후보 목록을 반환합니다.
    yt-dlp가 설치되어 있으면 실제 메타데이터를 조회하고, 없으면 안내를 반환합니다.
    """
    limit = max(1, min(int(limit or 10), 20))
    target = query_or_url.strip()
    if not target:
        return "검색어 또는 유튜브 URL을 입력해 주세요."

    if not shutil.which("yt-dlp"):
        return (
            "현재 시스템에 'yt-dlp'가 설치되어 있지 않습니다. "
            "터미널에서 `pip install yt-dlp`로 설치한 뒤 다시 시도해 주세요."
        )

    if target.startswith("http://") or target.startswith("https://"):
        search_target = target
    else:
        search_target = f"ytsearch{limit}:{target}"

    cmd = [
        "yt-dlp",
        "--dump-single-json",
        "--flat-playlist",
        "--no-warnings",
        search_target,
    ]

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=40)
        if proc.returncode != 0:
            return f"소재 수집 중 오류가 발생했습니다: {proc.stderr.strip()[:300]}"

        data = json.loads(proc.stdout)
        entries = data.get("entries") or ([data] if data.get("title") else [])
        if not entries:
            return f"'{target}'에 대한 후보 영상을 찾지 못했습니다."

        results = []
        for idx, item in enumerate(entries[:limit], start=1):
            title = item.get("title", "제목 없음")
            url = item.get("webpage_url") or item.get("url") or ""
            if url and not url.startswith("http"):
                url = f"https://www.youtube.com/watch?v={url}"
            duration = item.get("duration")
            dur_str = f"{int(duration)}초" if isinstance(duration, (int, float)) else "길이 미상"
            channel = item.get("uploader") or item.get("channel") or "채널 미상"
            results.append(f"{idx}. [{channel}] {title} ({dur_str}) - {url}")

        return "\n".join(results)

    except subprocess.TimeoutExpired:
        return "유튜브 정보 조회 시간이 초과되었습니다. 검색어 범위를 좁혀서 다시 시도해 주세요."
    except Exception as e:
        return f"후보 목록 파싱 중 오류: {e}"