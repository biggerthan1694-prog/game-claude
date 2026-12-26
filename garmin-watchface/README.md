# Mongle Retro (Garmin Connect IQ 워치페이스)

초록 케이스 + 레트로 LCD 스타일. 요일, 날짜, 시간, 초, 배터리를 표시합니다.
캐릭터와 이름은 직접 만든 오리지널입니다.

![preview](preview.png)

## 빌드
1. Garmin [Connect IQ SDK](https://developer.garmin.com/connect-iq/sdk/)와 VS Code "Monkey C" 확장 설치
2. 이 폴더를 VS Code로 열고 `Monkey C: Generate a Developer Key` 실행
3. SDK Manager에서 내 워치 기기 파일 다운로드
4. `Monkey C: Run Without Debugging` 으로 시뮬레이터 확인
5. `Monkey C: Build for Device` 로 만든 `.prg`를 USB로 연결한 워치의 `GARMIN/APPS`에 복사

## 지원 기기
Venu Sq 2, Venu 2/2S/3/3S, Forerunner 165/255/265/955/965, vivoactive 5

## 그림 수정
`tools/generate.py`를 고친 뒤 `python3 tools/generate.py` 실행 (Pillow 필요).
