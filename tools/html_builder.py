from datetime import datetime
from pathlib import Path
import html
import re


def _slugify(text: str) -> str:
    cleaned = re.sub(r"[^\w가-힣-]+", "_", text.strip())
    return cleaned[:30] or "product"


def build_detail_html(
    product_name: str,
    target_audience: str = "일반 고객",
    highlights: str = "",
    specs: str = "",
    cta_text: str = "지금 바로 확인하기",
) -> str:
    """
    상품 정보를 바탕으로 깔끔한 반응형 HTML 상세페이지 파일을 outputs/ 폴더에 생성합니다.
    """
    if not product_name.strip():
        return "상품명이 비어 있어 상세페이지를 만들 수 없습니다."

    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"상세페이지_{_slugify(product_name)}_{timestamp}.html"
    filepath = out_dir / filename

    safe_name = html.escape(product_name.strip())
    safe_target = html.escape(target_audience.strip() or "일반 고객")
    safe_cta = html.escape(cta_text.strip() or "지금 바로 확인하기")

    highlight_items = [
        line.strip("•-* ") for line in highlights.splitlines() if line.strip("•-* ")
    ] or ["핵심 장점을 이곳에 채워 넣으세요."]

    spec_items = [
        line.strip("•-* ") for line in specs.splitlines() if line.strip("•-* ")
    ] or ["옵션 / 사이즈 / 구성품 정보를 입력하세요."]

    highlights_html = "\n".join(
        f'        <li><strong>POINT {i+1}.</strong> {html.escape(item)}</li>'
        for i, item in enumerate(highlight_items)
    )
    specs_html = "\n".join(
        f'        <tr><th>항목 {i+1}</th><td>{html.escape(item)}</td></tr>'
        for i, item in enumerate(spec_items)
    )

    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{safe_name} - 상세페이지</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: "Pretendard", "Malgun Gothic", sans-serif;
      background: #f4f5f7;
      color: #1f2328;
      line-height: 1.65;
    }}
    .wrap {{
      max-width: 860px;
      margin: 0 auto;
      background: #ffffff;
    }}
    .hero {{
      padding: 56px 32px;
      background: linear-gradient(135deg, #161b22, #2d3748);
      color: #ffffff;
      text-align: center;
    }}
    .badge {{
      display: inline-block;
      padding: 4px 12px;
      border-radius: 999px;
      background: rgba(255,255,255,0.14);
      font-size: 13px;
      margin-bottom: 14px;
    }}
    .hero h1 {{ font-size: 32px; margin-bottom: 12px; }}
    .hero p {{ color: #d0d7de; font-size: 16px; }}
    .section {{ padding: 40px 32px; border-bottom: 1px solid #eef0f2; }}
    .section h2 {{ font-size: 22px; margin-bottom: 18px; }}
    .points {{ list-style: none; display: grid; gap: 12px; }}
    .points li {{
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 10px;
      padding: 14px 16px;
    }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{
      padding: 12px 14px;
      border-bottom: 1px solid #e5e7eb;
      text-align: left;
      font-size: 15px;
    }}
    th {{ width: 28%; color: #475569; background: #f8fafc; }}
    .cta-box {{
      padding: 44px 32px;
      text-align: center;
      background: #f8fafc;
    }}
    .cta-btn {{
      display: inline-block;
      margin-top: 16px;
      padding: 14px 28px;
      border-radius: 8px;
      background: #111827;
      color: #ffffff;
      text-decoration: none;
      font-weight: 700;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <section class="hero">
      <div class="badge">추천 타겟: {safe_target}</div>
      <h1>{safe_name}</h1>
      <p>핵심 포인트와 스펙을 한눈에 확인해 보세요.</p>
    </section>

    <section class="section">
      <h2>왜 이 제품일까요?</h2>
      <ul class="points">
{highlights_html}
      </ul>
    </section>

    <section class="section">
      <h2>상세 스펙 안내</h2>
      <table>
{specs_html}
      </table>
    </section>
dkffuw
    <section class="cta-box">
      <h2>{safe_name}</h2>
      <a class="cta-btn" href="#top">{safe_cta}</a>
    </section>
  </div>
</body>
</html>
"""
    filepath.write_text(doc, encoding="utf-8")
    return f"HTML 상세페이지가 생성되었습니다: {filepath}"