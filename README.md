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
├── .env.example : Gemini API 키와 실행 환경 설정을 저장하는 로컬 비밀 설정 파일
├── .gitignore : Git에서 비밀 설정, 캐시, 생성 파일 등을 제외
├── ai.py : YOLO 모델 추론, Gemini 이미지·챗봇 분석, 클래스 매핑과 배출 규칙 조회를 담당
├── app.py : 사진·라이브 카메라 입력과 분석 결과, 챗봇 등을 보여주는 Streamlit 앱의 메인 화면
├── args.yaml : YOLO 학습·검증 설정 기록
├── best.pt : 앱에서 사용하는 학습된 YOLO 가중치 파일
├── daily_tip.py : 짜별 한 줄 분리배출 상식을 제공하는 별도 모듈
├── data.yaml : YOLO 학습 데이터 경로, 클래스 수와 클래스 이름을 정의
├── live_cam.py : 브라우저 카메라를 열고 분석 프레임을 Streamlit 앱으로 전달
├── README.md : 앱 기능, 설치·실행 방법과 환경 변수 설정을 설명
├── requirements.txt : 앱 실행에 필요한 Python 패키지 목록
├── rules.json : 품목별 분리배출 안내와 상태별 판정 규칙을 담은 데이터
└── assets/ 
    └── bunriseugeol.gif : 앱의 마스코트 애니메이션으로, 메인 화면의 캐릭터와 챗봇 창의 아바타에 사용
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

## 팀원 및 담당 업무

| 이름 | 초기 역할 | 최종 역할 (회의 후) |
| :--- | :--- | :--- |
| **강승아** | OX 퀴즈 | • 지역별 배출 정보 정리<br>• 66문항 구성 · 구현<br>• 한줄 상식 개발<br>• 포인트 · 참여 기획 |
| **김선재** | 모델 학습 | • YOLO 모델 학습<br>• 오류 분석 · 해결 |
| **이인혜** | 도감 · 주소지 설정 | • UX/UI 통일 기획서<br>• 화면 시안 제작 · 공유<br>• 마스코트 제작 |
| **정연철** | 스캔 기능 | • 파일 구조 · 경로 연결<br>• 배포 시 작동 확인<br>• 오류 · 연동 수정 |

## 한계 및 개선 방향

| 분류 | 한계 및 문제점 | 개선 방향 |
| :--- | :--- | :--- |
| **성능** | **YOLO 속도 · API 토큰 소모**<br><sub>하드웨어 · 데이터 한계, 3초 간격</sub> | YOLO 반복 학습 + 애매할 때만 API 호출 |
| **성능** | **확신도와 실제 정확도의 괴리** | 직접 찍은 사진으로 테스트셋 구축 |
| **기획** | **오염도 수치 오해 소지**<br><sub>0 · 50 · 100은 범주형 값</sub> | 상태 가이드임을 UI · 안내 문구로 명확히 |
| **UI** | **모바일 화면 깨짐**<br><sub>Streamlit 구조적 한계</sub> | HTTPS 환경 + 모바일 친화 UI로 전환 |
