# 직접 빌드하기

## 준비물
- 원본 bin/cue(README의 해시와 일치), Python 3.13, `pip install pillow numpy`, xdelta3, 글꼴(`FONT_CREDITS.md`)
- 원본에서 꺼낸 `SLPS_031.95`, `OVL.BIN`, `DATA.BIN` 등을 `work/orig/`에 둡니다. 갈무리는 `tools/`, 나머지 글꼴은 작업 폴더에 둡니다.

## 순서
1. `python tools/kr/build.py` — 번역·글꼴·그림·영상 자막을 넣어 한글판 Track 1과 cue를 기록
2. `xdelta3 -e -0 -S none -f -s 원본.bin 결과.bin 패치.xdelta`

메뉴 낱말의 원문-번역 대조표(`text/ko/labels.txt`)와 영상 자막 중간 자료는 일본어 원문이나 게임 자료가 들어 있어 저장소에 없습니다. 그래서 이 저장소만으로는 바로 빌드되지 않습니다.

## 번역문 형식
`번호<탭>문장`. `~`와 `…`는 말줄임표, `_`는 전각 공백, 일반 공백은 반 칸입니다. `$n`(줄바꿈) `$k`(키 대기) `$b` `$c` `$w(n)` `$p(n)`은 게임의 제어 코드이고, 문장 맨 앞의 반각 숫자는 얼굴 표정 번호입니다.
