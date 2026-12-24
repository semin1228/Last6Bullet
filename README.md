# Last 6 Bullet

한국어 | [English](README.en.md)

> 총알이 여섯 발뿐인 무법 마을. 내가 빗맞힌 한 발은 곧 무법자의 탄약이 된다.

2D 게임 프로그래밍 (2026-2학기) 1차 프로젝트 · 2023148012 손세민

## 게임 소개

탑뷰 아레나 액션 슈팅 게임이다. 구역 안에 존재하는 총알 수가 고정되어 있고, 쏜 총알은 바닥에 떨어진다. 그 총알을 플레이어와 적이 함께 주워 쓰기 때문에, 바닥의 총알 한 발을 두고 쟁탈전이 벌어진다.

- 장르: 탑뷰 아레나 액션 슈팅
- 개발 환경: Python 3.13, pico2d 1.5.1
- 목표: 술집, 광산, 달리는 기차, 은행 4구역을 돌파하고 은행의 두목을 쓰러뜨린다

자세한 기획은 [PRD.md](PRD.md)에 있다.

## 조작

| 입력 | 동작 | 상태 |
|---|---|---|
| W A S D | 8방향 이동 | 1주차 완료 |
| 마우스 | 조준 | 1주차 완료 |
| 마우스 왼쪽 클릭 | 발사 | 1주차 완료 |
| Space 또는 마우스 오른쪽 클릭 | 발차기 | 2주차 완료 |
| Enter 또는 클릭 | 타이틀에서 시작 | 4주차 완료 |
| F1 | FPS와 총알 장부(손·적·바닥·공중 합계) 표시 | 디버그 |
| F2 | 다음 구역으로 바로 이동 | 디버그 |
| A / D (타이틀) | 난이도 고르기 (EASY / HARD, 기본 EASY) | 버튼 클릭도 됨 |
| R / T | 게임 오버 뒤 다시 하기 / 타이틀로 | 2주차 완료 / 마무리 |
| ESC | 일시정지 (R 다시 하기, Q 종료). 타이틀·게임 오버·엔딩에서는 종료 | 마무리 |

## 실행 방법

```
C:\Python313\python.exe main.py              # 게임 실행 (pico2d 1.5.1, transitions 필요)
C:\Python313\python.exe tools\check.py       # 자동 점검 (창 없이 기능별 테스트)
C:\Python313\python.exe tools\shot.py        # 장면 스크린샷을 docs/shots/ 에 저장 (Pillow 필요)
C:\Python313\python.exe tools\record.py      # 발표 데모 장면을 자동 조작으로 녹화해 demo_video/ 에 mp4 저장 (ffmpeg 필요)
C:\Python313\python.exe tools\bot_measure.py  # 봇으로 구역마다 여러 판 돌려 난이도 수치 측정 (인자: 판 수, 구역 번호 또는 all, easy/hard)
```

개발 과정(명세 → 검토 → 실행 → 테스트 → 설명)은 [docs/DEVLOG.md](docs/DEVLOG.md)에 기록한다.

## 발표 자료

| 단계 | 자료 |
|---|---|
| 1차 발표 | 기획서 [PPT](docs/Last6Bullet_Design.pptx) · [PDF](docs/Last6Bullet_Design.pdf), 발표 [PPT](docs/Last6Bullet_Presentation1.pptx) · [PDF](docs/Last6Bullet_Presentation1.pdf), 발표 영상: [YouTube (1분 30초)](https://youtu.be/8qBhjlhKIVo) |
| 2차 발표 | 발표 [PDF](docs/Last6Bullet_Presentation2.pdf), 발표 영상: [YouTube (1분 30초)](https://youtu.be/5ouVvSuv2iM), [스크립트와 데모 촬영 순서](docs/Presentation2_Script.md) |
| 3차 발표 | 발표 [PPT](docs/Last6Bullet_Presentation3.pptx) · [PDF](docs/Last6Bullet_Presentation3.pdf), 발표 영상: [YouTube (1분 30초)](https://youtu.be/K0yVdXRL3hM), [스크립트와 데모 촬영 순서](docs/Presentation3_Script.md), [Git 개발 통계 보고서](git-audit-report.html) |

최종(4차) 발표는 지인 테스트 영상이다: [요구사항과 구성안](docs/FINAL_VIDEO_PLAN.md).

## 개발 진행

| 주차 | 목표 | 상태 |
|---|---|---|
| 1주차 | 뼈대, 이동과 조준, 발사와 반사, 바닥 총알과 줍기, HUD·조준점·연출 다듬기 | 완료 (자동 점검 38개 통과) |
| 2주차 | 적 3종(줍줍이·술꾼·들개), 발차기, 술집과 광산, 게임 오버 | 완료 (자동 점검 87개 통과) |
| 3주차 | 기차 구역(밀림·덜컹·추락), 정오의 결투, 두목 1페이즈, 클리어 화면 | 완료 (자동 점검 101개 통과) |
| 4주차 | 비판 점검 반영: 시작 총알 3+3, 맞은 총알 1초 줍기 금지, 결투 보상 조정, 두목 2페이즈 | 완료 |
| 4주차 | 타이틀 화면, 효과음 12종, AI 그림 적용(캐릭터 5종·배경·장애물), 술집·은행 이동 범위를 그림에 맞춤 | 완료 (자동 점검 113개 통과) |
| 마무리 | 수배 포스터·엔딩, 처음 하는 사람 안내, 일시정지, 문 그림, 배경음악과 총성·철컥·종 녹음, 덜컹 소리, EASY/HARD 선택, 마지막 한 발 연출, 구역 평가 별, 타격감, 리코셰 보너스 | 완료 (자동 점검 140개 통과) |
