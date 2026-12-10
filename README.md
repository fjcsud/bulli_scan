# 분리스캔 (v9)

헷갈리는 쓰레기를 사진으로 찍으면 **품목·상태(오염도)·버리는 법**을 알려주고, 마스코트 **분리스걸**에게 채팅으로 물어볼 수 있는 Streamlit 앱이에요. 시안 배치(카메라 왼쪽·분석 오른쪽)를 **휴대폰에서도 그대로** 유지해요. 폰에서는 줄바꿈 없이 글자·여백만 작아지고, 말풍선(2줄)·인사·한줄 상식은 화면 폭에 맞춰 줄바꿈 없이 줄어들어요.

## 화면 (2개) — 폰에서는 스크롤 없이 한 화면(100dvh)에 꽉 차요
1. **메인**: 인사+분리스걸, 말풍선, 한줄 상식(날마다 바뀜), 라이브/사진 토글, 분석 내용 카드(품목·상태·판정), 되묻기 예/아니요, 제보하기
   - **라이브**: 카메라 화면이 계속 켜져 있고, 몇 초마다 자동으로 한 장씩 분석해서 화면 아래 이름표(품목·확신도)와 분석 카드가 바뀌어요. 분석이 끝나야 다음 장을 보내서 밀리지 않아요.
   - **사진**: 사진을 올리거나 폰에서 바로 찍으면 분석
2. **챗봇 창**: 메인의 분리스걸(캐릭터)을 누르면 열림. 대화 말풍선, 추천 질문 문장 3개(관악구 신림동 배출 요일 등), 사진 첨부(+)·입력·전송, ⋮ 메뉴(대화 지우기)

## AI 구조
- 사진 분석: Gemini Vision → 물건 + 상태(JSON) → `rules.json`(헷갈림 규칙 사전 31종)으로 판정 → 필요하면 되묻기
- 챗봇: Gemini 텍스트(규칙 사전을 시스템 프롬프트로 넣음), 첨부 사진도 같이 봄
- 모델 자동 전환: `GEMINI_MODEL` → gemini-3.8-flash → 3.6-flash → 3.5-flash-lite (20초 넘거나 붐비면 다음 모델)
- **키가 없으면 데모 응답**으로 화면이 그대로 동작해요 (분석은 '배달 플라스틱 용기' 예시, 챗봇은 추천 질문 4개 + 치킨 상자)

## 실행법 (Win11 · Anaconda)
```bash
conda create -n bunriscan python=3.14 -y   # 이미 있는 환경 써도 됨
conda activate bunriscan
cd 분리스캔_v1
pip install -r requirements.txt
copy .env.example .env      # .env 열어서 GEMINI_API_KEY= 뒤에 키 붙여넣기 (AI Studio에서 발급)
streamlit run app.py
```
브라우저가 http://localhost:8501 로 열려요. 라이브 탭은 처음에 카메라 권한을 허용해야 해요.

## 휴대폰으로 열기 (중요)
휴대폰 브라우저는 **https 주소에서만 카메라를 열어줘요.** 같은 와이파이에서 `http://192.168.x.x:8501`로 열면 화면은 뜨지만 라이브 카메라는 안 켜져요. 아래 중 하나로 https 주소를 만들어서 폰으로 열면 돼요.
- **cloudflared 임시 주소(가장 쉬움)**: `winget install Cloudflare.cloudflared` 설치 → 앱 실행한 상태에서 새 터미널에 `cloudflared tunnel --url http://localhost:8501` → 나오는 `https://….trycloudflare.com` 주소를 폰에서 열기 (PC 켜져 있는 동안만 됨)
- **Streamlit Community Cloud**: GitHub에 올리고 배포하면 고정 https 주소가 생김. 키는 앱 설정의 Secrets에 `GEMINI_API_KEY = "..."`로 넣기

## 라이브 분석 간격
`.env`의 `LIVE_INTERVAL`(초, 기본 3). Gemini 무료 키는 분당 요청 수 제한이 있어서, 제한에 걸리면 4~6초로 늘려줘. 라이브는 가벼운 모델(3.5-flash-lite)부터 써서 빠르게 응답해요.

## 파일
| 파일 | 내용 |
|---|---|
| app.py | 화면 전체 (메인 + 챗봇 창 st.dialog) |
| live_cam.py | 라이브 카메라(브라우저에서 카메라 켜고 몇 초마다 프레임 전송, st.components.v2) |
| ai.py | Gemini 호출, 모델 자동 전환, 규칙 사전 판정, 데모 응답 |
| rules.json | 헷갈림 규칙 사전 |
| assets/bunriseugeol.gif | 분리스걸 도트 캐릭터 |
| .streamlit/config.toml | 세이지 그린 테마 |
| .env.example | 키·모델·라이브 간격 설정 예시 |
| reports.jsonl | 제보하기로 보낸 내용이 쌓이는 파일(첫 제보 때 생김) |

## 알려진 한계
- 라이브는 "몇 초마다 자동 분석"이에요. Gemini 응답이 1~3초 걸려서 0.5초마다 분석은 어려워요.
- 화면이 계속 켜져 있으면 키 사용량이 늘어요. 안 쓸 땐 사진 탭으로 바꾸면 카메라와 분석이 멈춰요.
- Streamlit 기본 문구(Take Photo 등)는 영어로 나와요.
