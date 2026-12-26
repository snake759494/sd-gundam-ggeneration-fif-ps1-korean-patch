# SD건담 G제네레이션 F.I.F (PS1) 비공식 한글패치

플레이스테이션 일본판 **SD건담 G제네레이션 F.I.F (SDガンダム GGENERATION-F.I.F, 반다이 2001)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 번역, 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본은 포함하지 않습니다. 모든 문장은 외부 기계번역 없이 번역했습니다.

![타이틀 (오른쪽 아래 작은 한글 제목)](docs/images/01_title.png)

## 게임 소개
『SD건담 G제네레이션 F』의 뒤를 이어 나온 작품으로, F의 자료를 바탕으로 대전과 감상에 초점을 맞췄습니다. 개발은 톰 크리에이트가 맡았습니다.

턴 제한 안에 적을 전멸시키는 고난도 **슈퍼 챌린지 모드**, 전함과 MS를 생산해 겨루는 **배틀 매치 셀렉션**, **건담 파이트 EX**가 중심입니다. 유닛과 캐릭터를 강화하는 커스터마이즈, 기체·인물 도감, CG 갤러리, 원하는 전투 장면을 만들어 보는 배틀 시뮬레이터, 무비 컬렉션도 들어 있습니다.

## 적용 방법
1. 아래 해시와 일치하는 원본 bin/cue를 준비합니다. **Track 1**(데이터)만 바꾸고 Track 2는 그대로 씁니다.
2. xdeltaUI 같은 도구로 xdelta를 적용합니다. (Patch = `SD_Gundam_GGeneration-F.I.F_PS1_KO_v1.1.xdelta`, Source File = `SD Gundam - GGeneration-F.I.F (Japan) (Track 1).bin`, Output File = `SD Gundam - GGeneration-F.I.F (Japan) (Korean) (Track 1).bin`)
   - 명령줄 예: `xdelta3 -d -s "SD Gundam - GGeneration-F.I.F (Japan) (Track 1).bin" SD_Gundam_GGeneration-F.I.F_PS1_KO_v1.1.xdelta "SD Gundam - GGeneration-F.I.F (Japan) (Korean) (Track 1).bin"`
3. 원본 cue를 복사해 메모장으로 열고 **첫 번째 FILE 줄**의 파일명만 새 Track 1 이름으로 바꿉니다.
4. 고친 cue를 DuckStation 등 PS1 에뮬레이터에서 실행합니다.

| 항목 | 크기 | MD5 |
| --- | --- | --- |
| 원본 Track 1 | 639,656,976 바이트 | `f2aacc8d72b0406fe381177b9b9dd10a` |
| xdelta | 20,290,088 바이트 | `a4cd661ff9b88bc03e3de438db685917` |
| 결과 Track 1 | 639,656,976 바이트 | `b5a843d01e314946acbf8abd6eb083ff` |

SHA-1·SHA-256은 [release_manifest.json](release_manifest.json)에 있습니다.

## 주의
- **SLPS-03195** 이미지 전용입니다. 해시가 다르면 적용되지 않습니다.
- CHD·PBP·ECM 상태로는 적용되지 않으니 bin/cue로 바꾼 뒤 적용하세요.
- 원본에서 만든 **상태저장(세이브 스테이트)**은 쓰지 마세요. 메모리 카드 세이브의 형식은 바꾸지 않았습니다.

## 한글화 내용
- 슈퍼 챌린지 모드 10개 스테이지의 이벤트 대사와 작전 설명, 승리·패배 조건
- 전투 대사 23,595문장
- 퍼펙트 프로필(도감) 해설 1,572항목, 시리즈 목록, 정렬 화면
- 기체·인물·무기·능력·작품 이름과 배틀 매치·건담 파이트 EX·커스터마이즈·배틀 시뮬레이터·MAP병기 데모·2D 데모·무비 컬렉션·옵션의 메뉴와 안내문
- 메모리 카드 저장·로드 안내, 이름 입력판(한글), 스태프롤 전체
- 그림 글자: 원본 위치와 크기를 측정해 그 자리에 다시 그림
- 동영상 한글 자막, 타이틀 로고를 가리지 않는 작은 한글 제목
- 글꼴: 모든 한글을 **갈무리** 원래 크기로 넣음 (늘리거나 줄이지 않음)

## 그대로 둔 것
- 타이틀·작품 로고 그림과 저작권 표기, 원본부터 영어인 메뉴와 장식 글자 (LOAD START, PASS, STAGE CLEAR 등)
- 음성과 음악. **2D 시추에이션 데모와 전투 연출의 음성**에는 원본에도 글자가 없어 자막을 새로 넣지 않았습니다.
- 『G제네레이션』『제로』『F』 디스크를 넣어야 볼 수 있는 영상 (이 게임 디스크에 없는 영상)

## 확인 범위와 알려진 한계
- 전원을 켠 뒤부터 모든 모드에 들어가 화면을 확인했습니다. 두 가지 PS1 에뮬레이터(mednafen 코어, DuckStation)를 썼습니다. **실제 PS1 본체에서는 확인하지 못했습니다.**
- 슈퍼 챌린지 모드는 10개 스테이지의 개막 대사를 화면으로 보았고(일부는 앞부분만), 7을 뺀 9개는 치트로 클리어 화면까지 확인했습니다. 7은 매 턴 증원이 이어져 클리어 화면을 보지 못했습니다.
- 치트 없이 처음부터 끝까지 정상 진행으로 깨 본 것은 아닙니다. 전투 대사와 도감은 일부만 화면으로 보고, 나머지는 번역 누락·일본어 잔존·줄 길이를 프로그램으로 검사했습니다.
- 다른 시리즈의 세이브 데이터를 읽어 오는 LOAD START는 확인하지 못했습니다.
- 영상 자막은 귀로 들은 내용을 옮긴 것이고, 스태프 인명 독음 일부는 추정입니다.
- xdelta를 원본에 적용한 결과가 한글판과 바이트 단위로 같은지 확인했습니다.

문제를 발견하면 Issues에 알려 주세요. 스크린샷을 함께 올려 주시면 빨리 고칠 수 있습니다.

## 스크린샷
| | |
| --- | --- |
| ![메인 메뉴](docs/images/02_menu.png)<br>메인 메뉴 | ![슈퍼 챌린지 모드 스테이지 선택](docs/images/03_stage.png)<br>슈퍼 챌린지 모드 스테이지 선택 |
| ![이벤트 대사 (0083)](docs/images/04_event1.png)<br>이벤트 대사 (0083) | ![이벤트 대사 (지온공국)](docs/images/05_event2.png)<br>이벤트 대사 (지온공국) |
| ![오퍼레이터의 작전 설명](docs/images/06_event3.png)<br>오퍼레이터의 작전 설명 | ![승리·패배 조건](docs/images/07_mission.png)<br>승리·패배 조건 |
| ![유닛·파일럿 정보](docs/images/08_status.png)<br>유닛·파일럿 정보 | ![전투 대사](docs/images/09_battle.png)<br>전투 대사 |
| ![배틀 시뮬레이터](docs/images/10_simulator.png)<br>배틀 시뮬레이터 | ![렌탈 캐릭터 리스트](docs/images/11_match.png)<br>렌탈 캐릭터 리스트 |
| ![배틀 매치 결과](docs/images/12_score.png)<br>배틀 매치 결과 | ![건담 파이트 EX 국제조약](docs/images/13_fight.png)<br>건담 파이트 EX 국제조약 |
| ![한글 이름 입력](docs/images/14_name.png)<br>한글 이름 입력 | ![퍼펙트 프로필(도감)](docs/images/15_profile.png)<br>퍼펙트 프로필(도감) |
| ![영상 자막](docs/images/16_movie.png)<br>영상 자막 | ![스태프롤](docs/images/17_staff.png)<br>스태프롤 |
| ![스테이지 제목](docs/images/18_stage.png)<br>스테이지 제목 |  |

일부 화면은 확인용 치트와 자동 조작으로 띄운 것입니다.

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 디스크 구조와 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
