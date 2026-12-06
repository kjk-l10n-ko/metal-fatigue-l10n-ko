# Metal Fatigue 한글 패치 & 파츠 언락 패치 (v1.00) (2026-12-06)

* 검수: 김작가
* 작업/번역: Claude Sonnet 5.5/Deepseek v4 flash
* 오류, 오타는 kimjakka96@gmail.com로 제보해주시면 수정 배포하도록 하겠습니다.

<p align="center"><a href="https://store.steampowered.com/app/888040">Steam🔗</a>&nbsp;&nbsp;&nbsp;·&nbsp;&nbsp;&nbsp;<a href="https://github.com/kjk-l10n-ko/metal-fatigue-l10n-ko/releases/latest">Korean Patch Download⬇️</a></p>

## 설치기 구성 (3종)

* **한글 패치** (`MetalFatigue-Korean_*.exe`): 게임 텍스트 번역 + 한글 폰트·출력 패치 (백업: `kor_bak`)
* **파츠 언락 패치** (`MetalFatigue-UnlockParts_*.exe`): 림텍·밀애그로·뉴로파·헤도스 전 부품 해금 (백업: `unlock_parts_bak`)
* **한글 + 파츠 언락 통합 패치** (`MetalFatigue-Korean-UnlockParts_*.exe`): 위 둘을 한 번에 설치 (백업: `kor_unlock_bak`)

## 설정 방법

설정이 필요 없음. 설치 후 게임을 실행하면 바로 적용됨.

## 패치 내용

* 게임 UI·안내 문장 번역 (TBD 폴더 `Menu`, `strings`, `ingamemenu` 등)
* 미션 브리핑·목표·힌트 번역 (미션별 `MissionInfo`, `MultiInfo`, `gobjects`)
* 유닛·부품·AI 지휘관 이름 번역 (`objinfo.tbd`, `MFatigue.exe`)
* 한글 폰트 적용과 한글 출력 패치 (`font.tbd`, `toolbarX~Z.tbd`, `MFatigue.exe`, `GlideRendEng.dll`)
* (파츠 언락) 림텍·밀애그로·뉴로파가 세 세력 및 헤도스(외계 다리·몸체·팔, 다중 발톱, 시험형 대포) 로봇 부품을 모두 사용

그림에 들어간 영문(로딩 화면, 툴바 버튼, 부품 아이콘, 튜토리얼 이미지)은 번역하지 않음. 한글 패치와 파츠 언락 패치는 서로 파일이 겹치지 않아 따로 설치하거나 병행 설치할 수 있으며, 통합 설치기를 쓰려면 기존 패치를 먼저 삭제해야 함.

## 사용 폰트

| 폰트 | 제작자 | 라이선스 |
|---|---|---|
| [Galmuri (갈무리) 9/11 Bold/14](https://galmuri.quiple.dev/) | Lee Minseo | [OFL 1.1](assets/fonts/OFL-Galmuri.txt) |

* Galmuri (갈무리) 9/11 Bold/14: 영문·숫자는 게임 원본 글리프를 그대로 사용하고 한글 글리프를 추가함. 9·14는 굵기를 1px 더해 사용함.

## 라이선스

* 본 패치는 팬 번역·제작물이며 판매·유료 재배포를 금지함.
* 게임의 저작권은 개발사 및 배급사 등 원 권리자에게 있으며, 본 패치는 공식과 무관함.
* 폰트는 위 표의 각 라이선스를 따름.
