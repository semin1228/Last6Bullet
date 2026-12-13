# 효과음 출처

`res/sound/` 의 wav 중 아래 3개는 Freesound 의 CC0(Public Domain) 파일이고, 나머지 효과음과 배경음악 2곡
(`music_title`, `music_play`)은 `tools/make_sounds.py` 로 직접 합성한 것이다 (덜컹 `jolt` 포함).

받은 파일은 Freesound 의 공개 미리듣기(hq mp3)를 ffmpeg 로 모노 22050Hz wav 로 바꾼 뒤 일부만 잘라 크기를 맞췄다
(원본 wav 는 로그인이 필요해서 받지 않았다. 음질은 128kbps 급 mp3 기준).

| 게임 파일 | 원본 | 작성자 | 라이선스 | 자른 구간 |
|---|---|---|---|---|
| shot.wav | [Revolver Gunshots](https://freesound.org/people/C-V/sounds/835200/) | C-V | CC0 | 0.15~0.95초 |
| pickup.wav | [revolvercock1.wav](https://freesound.org/people/Dredile/sounds/111676/) | Dredile | CC0 | 0~0.5초 |
| bell.wav | [church bell.WAV](https://freesound.org/people/DisasterServices/sounds/252789/) | DisasterServices | CC0 | 0~3초 (끝 0.8초 페이드) |
