import requests
from bs4 import BeautifulSoup


def fetch_web(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        return "올바른 http/https URL을 입력해주세요."
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        lines = [line.strip() for line in soup.get_text("\n").splitlines() if line.strip()]
        return "\n".join(lines)[:3500]
    except Exception as e:
        return f"웹 수집 오류: {e}"