# ♻️분리스캔

사진이나 카메라로 쓰레기를 인식하고 분리배출 방법을 안내하는 앱입니다. 마스코트 **분리스걸**과 채팅으로 분리배출에 대해 질문할 수도 있습니다.

## 주요 기능

- 사진을 올려 쓰레기 품목과 상태 분석
- 카메라를 이용한 실시간 분석
- 분석 결과에 따른 분리배출 방법 안내
- Gemini 기반 분리배출 챗봇
- 분석 결과에 대한 사용자 제보

## 화면

**홈화면**

<img width="371" height="724" alt="bulli_scan home" src="https://github.com/user-attachments/assets/aaefaab5-250e-4c1c-a5d4-ca3aec705a37" />

**실시간탐지**

<img width="371" height="724" alt="KakaoTalk_20261210_172145869" src="https://github.com/user-attachments/assets/5558874c-fcf9-4005-b86b-c778b0f7eb98" />

<img width="371" height="724" alt="KakaoTalk_20261210_172145869_01" src="https://github.com/user-attachments/assets/969f97c7-0e6b-40b7-bbf3-ee7ed0e70875" />

**객체탐지(YOLO)**

<img width="371" height="724" alt="KakaoTalk_20261210_172145869_02" src="https://github.com/user-attachments/assets/ebce7282-1526-4a73-aca8-bb54d666365b" />

**챗봇(분리스걸)화면**

<img width="371" height="724" alt="KakaoTalk_20261210_172145869_03" src="https://github.com/user-attachments/assets/abf959bf-0ccb-4ddf-8c79-17c58f70fd12" />

<img width="371" height="724" alt="KakaoTalk_20261210_172145869_04" src="https://github.com/user-attachments/assets/37d76b0b-921c-442e-a6cb-284b7f5ce99d" />

<img width="371" height="724" alt="KakaoTalk_20261210_172145869_05" src="https://github.com/user-attachments/assets/1efea9cf-1fe0-4c9d-83a7-78c98ad6790c" />

<img width="371" height="724" alt="KakaoTalk_20261210_172145869_06" src="https://github.com/user-attachments/assets/c41ae62f-c8fd-4a7b-97e0-b5ab45742e2e" />

## 사전 준비

- Python `권장 3.11 (최소 3.08)' 
- Gemini API 키
- 카메라

## 프로젝트 구조

```text
bulli_scan/
├── .env.example
├── .gitignore
├── README.md
├── ai.py
├── app.py
├── args.yaml
├── best.pt
├── daily_tip.py
├── data.yaml
├── live_cam.py
├── README.md
├── requirements.txt
├── rules.json
└── assets/
    └── bunriseugeol.gif
```

## 설치

1. 저장소 복제
```bash
git clone https://github.com/fjcsud/bulli_scan.git
cd bulli_scan
```

2. 패키지 설치
```
python -m pip install --upgrade pip
pip install -r requirements.txt
```

3. Streamlit 실행
```
streamlit run app.py
```

## 환경 변수 설정

.env.example 파일을 복사해 .env파일을 만들고, 사용할 설정을 입력합니다.

| 변수 | 설명 | 기본값 |
|---|---|---|
| `GEMINI_API_KEY` | Gemini API 키 | 미설정 시 AI 기능 사용 불가 |
| `GEMINI_MODEL` | 우선 사용할 Gemini 모델 | `gemini-3.5-flash-lite` |
| `LIVE_INTERVAL` | 라이브 분석 간격(초) | `3` |
| `YOLO_MODEL_PATH` | YOLO 모델 파일 경로 | 프로젝트 폴더의 `best.pt` |
| `YOLO_CONFIDENCE` | YOLO 감지 신뢰도 기준 | `0.25` |

*프로젝트 기본 YOLO 모델을 사용하지 않는 경우 YOLO_MODEL_PATH를 지정해 주세요.

## 사용 방법

1. 앱을 실행하고 라이브 또는 사진 모드를 선택합니다.
2. 라이브 모드에서는 카메라를 켜고 분석할 물건을 비춥니다. 사진 모드에서는 이미지를 올립니다.
3. 분석 결과에서 품목, 상태, 분리배출 판정을 확인합니다.
4. 추가 질문이 표시되면 해당하는 답을 선택합니다.
5. 분리배출에 관해 더 궁금한 점은 분리스걸 채팅창에 질문합니다.

## 기술 스택
- Python
- Streamlit
- Google Gemini API
- Ultralytics YOLO
