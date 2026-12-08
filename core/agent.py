import json
import re
from core.memory import ConversationMemory
from core.ollama_client import OllamaClient
from core.prompt import SYSTEM_PROMPT
from tools.exchange_tools import get_exchange
from tools.excel_tools import analyze_excel
from tools.file_tools import read_file, write_file
from tools.html_builder import build_detail_html
from tools.python_tools import run_python
from tools.shorts_tools import fetch_shorts_candidates
from tools.weather_tools import get_weather
from tools.web_tools import fetch_web


class AIAgent:
    def __init__(self):
        self.llm = OllamaClient()
        self.memory = ConversationMemory()
        self.tools = {
            "read_file": lambda args: read_file(args.get("path", "")),
            "write_file": lambda args: write_file(args.get("filename", "result.txt"), args.get("content", "")),
            "analyze_excel": lambda args: analyze_excel(args.get("path", ""), args.get("sheet")),
            "run_python": lambda args: run_python(args.get("code", "")),
            "fetch_web": lambda args: fetch_web(args.get("url", "")),
            "get_exchange": lambda args: get_exchange(args.get("currency", "USD")),
            "get_weather": lambda args: get_weather(args.get("city", "Busan")),
            "fetch_shorts_candidates": lambda args: fetch_shorts_candidates(
                args.get("query_or_url", args.get("query", "")),
                args.get("limit", 10),
            ),
            "build_detail_html": lambda args: build_detail_html(
                args.get("product_name", ""),
                args.get("target_audience", "일반 고객"),
                args.get("highlights", ""),
                args.get("specs", ""),
                args.get("cta_text", "지금 바로 확인하기"),
            ),
        }

    def _extract_tool_call(self, text: str) -> dict | None:
        cleaned = text.strip()
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE).strip()

        # 정식 {"tool": ..., "args": ...} 파싱
        try:
            obj = json.loads(cleaned)
            if isinstance(obj, dict) and "tool" in obj:
                return obj
        except json.JSONDecodeError:
            pass

        match = re.search(r"\{[\s\S]*\"tool\"[\s\S]*\}", cleaned)
        if match:
            try:
                obj = json.loads(match.group(0))
                if isinstance(obj, dict) and "tool" in obj:
                    return obj
            except json.JSONDecodeError:
                return None
        return None

    def _strip_leaked_json(self, text: str) -> str:
        # 모델이 실수로 남긴 {"fetch_web": ...} 같은 JSON 조각 제거
        return re.sub(r"\{[^{}]*(?:\{[^{}]*\}[^{}]*)?\}", "", text).strip()

    def handle_message(self, channel_id: int, user_message: str) -> str:
        self.memory.append(channel_id, "user", user_message)
        history = self.memory.load(channel_id)
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

        reply = self.llm.chat(messages)
        tool_call = self._extract_tool_call(reply)

        if tool_call:
            tool_name = tool_call.get("tool", "")
            tool_args = tool_call.get("args") or {}
            tool_func = self.tools.get(tool_name)

            if tool_func:
                tool_result = tool_func(tool_args)
            else:
                tool_result = f"알 수 없는 도구입니다: {tool_name}"

            messages.append({"role": "assistant", "content": reply})
            messages.append(
                {
                    "role": "user",
                    "content": f"[도구 '{tool_name}' 실행 결과]\n{tool_result}\n\n위 결과를 바탕으로 사용자에게 최종 답변을 작성하세요.",
                }
            )
            final_reply = self._strip_leaked_json(self.llm.chat(messages))
            self.memory.append(channel_id, "assistant", final_reply)
            return final_reply

        cleaned_reply = self._strip_leaked_json(reply)
        self.memory.append(channel_id, "assistant", cleaned_reply)
        return cleaned_reply