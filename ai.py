# 분리스캔 AI 부분: Gemini Vision(사진 분석) + Gemini 텍스트(분리스걸 챗봇) + 헷갈림 규칙 사전(rules.json)
# .env 에 GEMINI_API_KEY 가 없거나 모든 모델이 실패하면 데모 응답으로 동작해요.
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
if not API_KEY:
    try:
        import streamlit as st
        API_KEY = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        pass
# 붐비면(503 등) 다음 모델로 자동 전환. .env 의 GEMINI_MODEL 이 있으면 맨 앞에.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "").strip()
if not GEMINI_MODEL:
    try:
        import streamlit as st
        GEMINI_MODEL = str(st.secrets.get("GEMINI_MODEL", "")).strip()
    except Exception:
        pass
MODELS = list(dict.fromkeys(m for m in [GEMINI_MODEL or None, "gemini-3.8-flash",
                                         "gemini-3.6-flash", "gemini-3.5-flash-lite"] if m))

RULES = json.loads((HERE / "rules.json").read_text(encoding="utf-8"))
BY_ID = {r["id"]: r for r in RULES}
CATALOG = "\n".join(f'- {r["id"]}: {r["name"]} (예: {", ".join(r["aliases"])})' for r in RULES)

_client = None


def ai_ready():
    return bool(API_KEY)


def _get_client():
    global _client
    if _client is None:
        from google import genai
        from google.genai import types
        _client = genai.Client(api_key=API_KEY, http_options=types.HttpOptions(
            timeout=20_000,  # 20초 넘으면 다음 모델로
            retry_options=types.HttpRetryOptions(attempts=1)))  # 자동 재시도 끄기
    return _client


FAST_MODELS = list(dict.fromkeys([m for m in [os.getenv("GEMINI_MODEL")] if m] + ["gemini-3.5-flash-lite"] + MODELS))


def _generate(contents, config, fast=False):
    """모델 목록을 차례로 시도. (응답 텍스트, 사용한 모델) 반환. fast=True 면 가벼운 모델부터(라이브용)"""
    last = None
    for model in (FAST_MODELS if fast else MODELS):
        try:
            res = _get_client().models.generate_content(model=model, contents=contents, config=config)
            answer = res.text or ""
            if config.get("tools"):
                candidates = getattr(res, "candidates", None) or []
                metadata = getattr(candidates[0], "grounding_metadata", None) if candidates else None
                chunks = getattr(metadata, "grounding_chunks", None) or []
                sources = []
                for chunk in chunks:
                    web = getattr(chunk, "web", None)
                    uri = getattr(web, "uri", None)
                    if uri and uri not in [url for _, url in sources]:
                        sources.append((getattr(web, "title", None) or uri, uri))
                if sources:
                    answer += "\n\n\uCD9C\uCC98:\n" + "\n".join(
                        f"- [{title}]({url})" for title, url in sources[:4]
                    )
            return answer, model
        except Exception as e:  # 붐빔·시간초과·모델 없음 → 다음 모델
            print(f"[분리스캔] {model} 실패 → 다음 모델:", str(e)[:120])
            last = e
    raise last


# ───────────────────────── 사진 분석 ─────────────────────────
SCHEMA = {
    "type": "object",
    "properties": {
        "item_id": {"type": "string", "enum": list(BY_ID) + ["unknown"]},
        "item_name": {"type": "string", "description": "사진 속 물건 이름(한국어, 짧게)"},
        "state": {"type": "string", "description": "오염·코팅·파손 등 상태(한국어, 짧은 구절)"},
        "contamination": {"type": "string", "enum": ["깨끗함", "착색만", "잔여물 있음", "판단 어려움"]},
        "contamination_score": {"type": "integer", "enum": [0, 50, 100],
                                "description": "0=깨끗, 50=조금 묻음(헹구면 지워질 수준), 100=심하게 묻음"},
        "confidence": {"type": "number", "description": "0~1"},
        "verdict_if_unknown": {"type": "string",
                               "description": "item_id가 unknown일 때만: 한국 분리배출 기준 배출법 한 문장"},
    },
    "required": ["item_id", "item_name", "state", "contamination", "contamination_score", "confidence"],
}

PROMPT = f"""너는 한국 분리배출 도우미야. 사진 속 쓰레기를 보고
1) 무슨 물건인지, 2) 음식물·기름 오염, 코팅, 파손 같은 상태를 판단해.
contamination은 이렇게 골라:
- 깨끗함: 음식물·기름·색 자국이 없음
- 착색만: 이미 씻은 듯 표면은 깨끗한데 양념 색(빨강·노랑)만 플라스틱에 배어 있음
- 잔여물 있음: 음식 찌꺼기, 양념 덩어리, 기름 광택·기름막이 보임
- 판단 어려움: 사진만으로 착색인지 잔여물인지 구분이 안 됨
아래 목록 중 가장 맞는 item_id를 골라. 목록에 없거나 확실하지 않으면 "unknown"으로 하고 verdict_if_unknown을 채워.
{CATALOG}"""

DEMO_ANALYSIS = {
    "item_id": "delivery_plastic", "item_name": "배달 플라스틱 용기", "state": "빨간 양념 묻음",
    "contamination": "잔여물 있음", "contamination_score": 50, "confidence": 0.9,
}


def analyze_image(img_bytes, mime="image/jpeg", fast=False):
    """사진 → 분석 결과 dict. demo=True 면 데모 응답(키 없음/실패)."""
    if not ai_ready():
        print("[분리스캔] 데모 분석", "(라이브)" if fast else "")
        return {**DEMO_ANALYSIS, "demo": True, "why": "GEMINI_API_KEY 없음"}
    from google.genai import types
    try:
        text, model = _generate(
            [types.Part.from_bytes(data=img_bytes, mime_type=mime), PROMPT],
            {"response_mime_type": "application/json", "response_json_schema": SCHEMA,
             "thinking_config": {"thinking_level": "low"}}, fast=fast)
        g = json.loads(text)
        g["model"] = model
        return g
    except Exception as e:
        return {**DEMO_ANALYSIS, "demo": True, "why": f"Gemini 오류: {str(e)[:80]}"}


def resolve_rule(g):
    """분석 결과 + 규칙 사전 → 판정. 반환: verdict, question, if_yes, if_no, source, note"""
    rule = BY_ID.get(g.get("item_id"))
    if not rule:
        return {"verdict": g.get("verdict_if_unknown") or "규칙 사전에 없는 물건이에요. 제보해 주시면 추가할게요!",
                "source": "AI 판단(규칙 사전 밖)"}
    out = {"source": rule.get("source", "")}
    if "states" in rule:  # 오염 상태에 따라 안내가 갈리는 품목
        st_rule = rule["states"].get(g.get("contamination")) or rule["states"]["판단 어려움"]
        rule = {**rule, **st_rule}
        out["note"] = rule.get("note")
    if "question" in rule:
        out.update(verdict="아래 질문에 답하면 알려드릴게요",
                   question=rule["question"], if_yes=rule["if_yes"], if_no=rule["if_no"])
    else:
        out["verdict"] = rule.get("answer", "")
    return out


# ───────────────────────── 분리스걸 챗봇 ─────────────────────────
RULE_TEXT = "\n".join(
    f'- {r["name"]}: ' + (r.get("answer") or " / ".join(
        f'{k}: {v.get("answer") or (v.get("question", "") + " 예→" + v.get("if_yes", "") + " 아니요→" + v.get("if_no", ""))}'
        for k, v in r.get("states", {}).items()) or
        f'{r.get("question", "")} 예→{r.get("if_yes", "")} 아니요→{r.get("if_no", "")}')
    for r in RULES)

SYSTEM = f"""You are a friendly Korean household recycling assistant. Answer in Korean in 2-4 concise sentences, with at most one emoji.
Follow the [Recycling rules] below when they cover the item. For other items, give general guidance and mention when local rules can differ.
For questions about collection days, disposal dates, or set-out times, use Google Search grounded results and the location supplied by the user. Never assume the user is in Gwanak-gu or any other default area.
If the user has not given enough location detail, ask for the city/county/district and neighborhood or exact collection location instead of guessing a schedule.
Prefer official local government or waste collection sources. Include the source name and link when available, and do not present an unverified schedule as certain.
[Recycling rules]
{RULE_TEXT}"""

DEMO_ANSWERS = [
    (["영수증", "감열지"], "영수증은 일반쓰레기(종량제)로 버리셔야 해요! 감열지 특수 코팅 때문에 재활용이 되지 않아요. 🧾"),
    (["치킨"], "치킨 상자는 깨끗한 부분만 종이류로 배출하고, 양념이나 기름이 묻은 부분은 종량제 봉투에 버려야 해요! 🍗\n\n💡 팁: 박스에 비닐 코팅이나 기름이 심하게 스며들었다면 통째로 일반쓰레기(종량제)로 버려주세요."),
    (["택배", "송장", "박스"], "택배 박스는 송장 스티커와 테이프를 떼고 납작하게 펴서 종이류로 배출해요. 📦\n\n💡 팁: 송장은 개인정보가 있으니 떼어서 종량제 봉투에 버려주세요."),
    (["참치", "캔"], "참치캔은 남은 기름을 키친타월로 닦고 물로 헹군 뒤 캔류로 배출해요. 🥫\n\n💡 팁: 날카로운 뚜껑은 안쪽으로 눌러 넣으면 안전해요."),
    (["페트", "생수"], "투명 페트병은 내용물을 비우고 라벨을 떼서 찌그러뜨린 뒤 뚜껑을 닫아 투명 페트병 전용 칸에 버려요. 🍼"),
]


def _is_schedule_question(history, question):
    recent_text = " ".join(m.get("text", "") for m in history[-4:]) + " " + (question or "")
    schedule_terms = ("\uC694\uC77C", "\uBC30\uCD9C\uC77C", "\uC218\uAC70\uC77C", "\uBC30\uCD9C \uC2DC\uAC04", "\uBC84\uB9AC\uB294 \uB0A0", "\uB0B4\uB193\uB294 \uB0A0")
    action_terms = ("\uBC84\uB9AC", "\uBC30\uCD9C", "\uC218\uAC70", "\uB0B4\uB193", "\uC4F0\uB808\uAE30", "\uD3D0\uAE30\uBB3C")
    return any(term in recent_text for term in schedule_terms) or (
        "\uC5B8\uC81C" in recent_text and any(term in recent_text for term in action_terms)
    )

def chat_reply(history, question, img_bytes=None, mime="image/jpeg"):
    """history: [{'role':'user'|'bot','text':...}] (질문 전까지). 반환 (답변, demo여부)"""
    schedule_question = _is_schedule_question(history, question)
    if not ai_ready():
        if schedule_question:
            return ("\uBC30\uCD9C \uC694\uC77C\uC740 \uC9C0\uC5ED\uB9C8\uB2E4 \uB2EC\uB77C\uC694. \uC815\uD655\uD788 \uD655\uC778\uD558\uB824\uBA74 \uC2DC\u00B7\uAD70\u00B7\uAD6C\uC640 \uB3D9 \uB610\uB294 \uBC30\uCD9C \uC7A5\uC18C\uB97C \uC54C\uB824\uC8FC\uC138\uC694. \uD604\uC7AC API \uC5F0\uACB0\uC774 \uC5C6\uC5B4 \uC2E4\uC2DC\uAC04 \uC870\uD68C\uB294 \uD560 \uC218 \uC5C6\uC5B4\uC694.", True)
        for keys, ans in DEMO_ANSWERS:
            if any(k in question for k in keys):
                return ans, True
        return ("지금은 데모 모드라 정해진 질문만 답할 수 있어요. .env에 GEMINI_API_KEY를 넣으면 "
                "무엇이든 물어볼 수 있어요! 🌿"), True
    from google.genai import types
    contents = []
    for m in history[-10:]:
        contents.append(types.Content(role="user" if m["role"] == "user" else "model",
                                      parts=[types.Part.from_text(text=m["text"])]))
    parts = [types.Part.from_text(text=question or "이 사진 속 물건은 어떻게 버려요?")]
    if img_bytes:
        parts.insert(0, types.Part.from_bytes(data=img_bytes, mime_type=mime))
    contents.append(types.Content(role="user", parts=parts))
    try:
        config = {"system_instruction": SYSTEM,
                  "thinking_config": {"thinking_level": "low"}}
        if schedule_question:
            config["tools"] = [types.Tool(google_search=types.GoogleSearch())]
        text, _ = _generate(contents, config)
        return text.strip(), False
    except Exception as e:
        return f"앗, 지금 AI 연결이 불안정해요. 잠시 뒤 다시 물어봐 주세요! ({str(e)[:60]})", True
