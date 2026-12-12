# 효과음 재생. res/sound/<이름>.wav 를 처음 쓸 때 한 번 읽어 두고 play('이름') 으로 재생한다.
# 소리 장치나 파일이 없어도 게임은 계속 돌아가야 해서 실패하면 조용히 넘어간다.
# 자동 점검과 봇 측정은 ENABLED = False 로 꺼서 소리 없이 돌린다.
import os

from pico2d import load_music, load_wav

ENABLED = True
VOLUME = 64                    # 효과음 0~128
MUSIC_VOLUME = 28              # 배경음악 0~128. 효과음이 묻히지 않게 작게
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'res', 'sound')
_cache = {}
_music = {}
playing = None                 # 지금 흐르는 배경음악 이름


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


def music(name):
    # 배경음악을 반복 재생한다. 같은 곡이 흐르는 중이면 처음부터 다시 틀지 않는다
    global playing
    if not ENABLED or playing == name:
        return
    try:
        if name not in _music:
            _music[name] = load_music(os.path.join(DIR, name + '.wav'))
        _music[name].repeat_play()
        _music[name].set_volume(MUSIC_VOLUME)
        playing = name
    except Exception:
        pass


def stop_music():
    global playing
    if playing in _music:
        try:
            _music[playing].stop()
        except Exception:
            pass
    playing = None
