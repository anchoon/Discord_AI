import requests
from config import EXCHANGE_API_KEY


def get_exchange(currency: str = "USD") -> str:
    code = currency.upper().strip()
    try:
        # 무료 공개 환율 API fallback (API 키 미설정 시에도 기본 조회 가능)
        url = f"https://open.er-api.com/v6/latest/{code}"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        krw_rate = data.get("rates", {}).get("KRW")
        if krw_rate is not None:
            return f"{code} -> KRW 환율: {krw_rate:,.2f}원 (기준일: {data.get('time_last_update_utc', '최신')})"
        return f"{code} 통화의 KRW 환율 정보를 찾지 못했습니다."
    except Exception as e:
        return f"환율 조회 오류 (키 설정 여부 확인 필요: {bool(EXCHANGE_API_KEY)}): {e}"