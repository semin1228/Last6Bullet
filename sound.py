# 효과음 재생. res/sound/<이름>.wav 를 처음 쓸 때 한 번 읽어 두고 play('이름') 으로 재생한다.
# 소리 장치나 파일이 없어도 게임은 계속 돌아가야 해서 실패하면 조용히 넘어간다.
# 자동 점검과 봇 측정은 ENABLED = False 로 꺼서 소리 없이 돌린다.
import os

from pico2d import load_wav

ENABLED = True
VOLUME = 48                    # 0~128
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'res', 'sound')
_cache = {}


def play(name):
    if not ENABLED:
        return
    if name not in _cache:
        try:
            wav = load_wav(os.path.join(DIR, name + '.wav'))
            wav.set_volume(VOLUME)
        except Exception:
            wav = None
        _cache[name] = wav
    wav = _cache[name]
    if wav is not None:
        try:
            wav.play()
        except Exception:
            pass
