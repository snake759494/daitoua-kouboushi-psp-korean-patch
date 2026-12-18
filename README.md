# 대전략 대동아흥망사 ~토라·토라·토라 우리 기습에 성공했노라~ (PSP) 비공식 한글패치

<p align="center"><img src="docs/images/01_title.png" width="480" alt="타이틀"></p>

PSP 일본판 **大戦略 大東亜興亡史 ～トラ・トラ・トラ ワレ奇襲ニ成功セリ～ (시스템소프트 알파, 2008, v1.01)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본·일본어 원문·번역 대본은 포함하지 않습니다.

## 적용 방법

1. 아래 해시와 일치하는 **원본 `.iso`** 를 준비합니다. (CSO·CHD 등으로 변환한 이미지에는 적용할 수 없습니다.)
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Daisenryaku - Daitoua Kouboushi - Tora Tora Tora Ware Kishuu ni Seikou Seri (Japan) (v1.01).iso'`
2. xdeltaUI 같은 도구로 원본 `.iso` 에 `Daitoua_Kouboushi_KR_v1.0.xdelta` 를 적용합니다. (Patch = xdelta, Source File = 원본 ISO, Output File = 새 파일명)
   - 명령줄: `xdelta3 -d -s "원본.iso" Daitoua_Kouboushi_KR_v1.0.xdelta "Daitoua Kouboushi (Korean).iso"`
3. 만들어진 ISO를 PPSSPP 또는 커스텀 펌웨어(PSP·PS Vita Adrenaline 등)에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 ISO 크기 | 265,158,656 바이트 |
| 원본 ISO MD5 | `34512bd7e6344f5e2bdedf60c615a2e1` |
| 원본 ISO SHA-256 | `8bd9859f1676dc0f34a989203726636be8b37c41339949da72a05c034a4088fd` |
| xdelta SHA-256 | `2180e4f5a749263342b40f088eb11ce43bd81ff9a88ca54cbb7ecd2d34bf6f8f` |
| 결과 ISO 크기 | 265,338,880 바이트 |
| 결과 ISO MD5 | `acbe919b296e3dbbee09e2adba97bb18` |
| 결과 ISO SHA-256 | `377e475b57602072272d01d97aeba340e4706186aa481af2aa0fb3d8722f6dc2` |

## 주의
- 일본판 v1.01 원본 전용입니다.
- 결과 ISO는 원본보다 약 176KB 큽니다. 실행 파일은 복호화한 평문 실행 파일로 바뀝니다.
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 일반 세이브는 새로 만드는 것을 권장합니다.
- xdelta는 2차 압축을 쓰지 않은 형식입니다(약 30.0MB).
- PSP 화면은 원래 16:9라서 와이드 패치가 필요 없습니다.

## 한글화 내용
- 메뉴·안내문·병기 이름과 해설·장교·맵 이름·역사 설명·작전 지령서·엔딩 등 **문자열 약 8,000줄 전체 직접 번역** (기계 번역 사용하지 않음)
- 실행 파일 안의 메뉴·시스템 문자열 번역
- 게임 글꼴(FONT.DAT)에 한글 1,580자 추가 (나눔스퀘어네오)
- 세계지도 지명, 메뉴 단추·창 제목·표 머리글 등 **그림 글자 약 500개** 한글화 (원본 위치·크기 측정 맞춤, 아주 작은 글자는 갈무리11)
- 오프닝 동영상 **한글 자막**, 타이틀 로고 옆에 원본을 가리지 않는 작은 한글 부제
- XMB 게임 제목·저장 그림 한글 부제

## 그대로 둔 것
- 원본 타이틀 로고 그림(한글 부제는 옆에 따로 넣음), 회사 로고, 영상 속 글자 그림(자막으로 대신함)
- PRESS START BUTTON·BGM 등 원판부터 영어인 표기, 병기 형식 번호

## 알려진 현상
- 작전 지령서 해설은 게임이 글자 수로 줄을 나눠, 줄 첫머리에 빈칸이 하나 남는 곳이 있습니다. (같은 글을 폭이 다른 두 창에서 함께 써서 직접 줄바꿈하지 않았습니다.)
- 오프닝 영상을 START로 건너뛸 때 드물게 검은 화면에서 멈춥니다. 원본에서도 똑같이 일어납니다. 다시 실행하면 됩니다.

## 검증 범위
PPSSPP에서 타이틀·오프닝 자막·일본군 캠페인(광역 맵·메뉴·편성·생산·개발·경로·탑승·지도)·시나리오 모드(동해 해전)·싱글 맵·병기 상세·환경 설정·작전 지령서·맵 설정·맵 화면 메뉴 전체·자동행군·정보 일람·부대 상세·무장 교환·위임 전투와 전투 결과 화면·엔딩을 실제로 확인했습니다. 텍스처는 디스크 안 모든 그림을 꺼내 일본어가 있는 것을 전수 확인했습니다. 진화·개량 창, 미군 캠페인 중후반, 실기 PSP는 직접 확인하지 못했습니다. 문제를 발견하면 Issues로 알려 주세요.

## 스크린샷
<p>
<img src="docs/images/02_opening_logo.png" width="400"> <img src="docs/images/03_opening_subtitle.png" width="400">
<img src="docs/images/04_opening_subtitle2.png" width="400"> <img src="docs/images/05_title_menu.png" width="400">
<img src="docs/images/06_world_map.png" width="400"> <img src="docs/images/07_campaign_menu.png" width="400">
<img src="docs/images/08_route.png" width="400"> <img src="docs/images/09_briefing.png" width="400">
<img src="docs/images/10_map_setting.png" width="400"> <img src="docs/images/11_unit_command.png" width="400">
<img src="docs/images/12_map_menu.png" width="400">
</p>

## 문서
- [다시 빌드하기](docs/BUILD.md) · [기술 메모](docs/TECHNICAL.md) · [번역 지침](docs/TRANSLATION_GUIDE.md) · [글꼴](docs/FONT_CREDITS.md) · [권리](RIGHTS.md) · [변경 기록](CHANGELOG.md)
