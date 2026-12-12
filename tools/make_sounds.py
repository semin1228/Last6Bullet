# 효과음 wav 를 코드로 합성해 res/sound/ 에 만든다 (외부 소리 파일 없이 저작권 문제 없음, 같은 결과를 다시 만들 수 있음).
# 총성(shot)·철컥(pickup)·종(bell)은 Freesound CC0 녹음이라 여기서 만들지 않는다 (res/sound/CREDITS.md).
# 사용: C:\Python313\python.exe tools\make_sounds.py
import math
import os
import random
import struct
import wave

RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'res', 'sound')


def save(name, samples):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + '.wav')
    peak = max(1e-9, max(abs(s) for s in samples))
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, s / peak)) * 30000)) for s in samples))
    return path


def render(seconds, fn):
    return [fn(i / RATE, i) for i in range(int(seconds * RATE))]


def noise():
    return random.uniform(-1, 1)


def sweep(f0, f1, dur, t):
    # 주파수가 f0 에서 f1 로 미끄러지는 사인파의 위상
    k = (f1 - f0) / dur
    return 2 * math.pi * (f0 * t + 0.5 * k * t * t)


def shot(pitch=1.0, dur=0.28):
    # 총성: 짧은 잡음 폭발 + 낮은 쿵
    def f(t, i):
        env = math.exp(-t * 22)
        return (noise() * 0.8 * env + math.sin(sweep(180 * pitch, 50, dur, t)) * 1.1 * math.exp(-t * 14))
    return render(dur, f)


def click():
    def f(t, i):
        return (noise() * math.exp(-t * 180) + math.sin(2 * math.pi * 1800 * t) * math.exp(-t * 220) * 0.5)
    return render(0.06, f)


def kick():
    # 퍽: 낮은 타격 + 바람
    def f(t, i):
        return math.sin(sweep(220, 60, 0.15, t)) * math.exp(-t * 20) + noise() * 0.5 * math.exp(-t * 35)
    return render(0.18, f)


def hurt():
    # 피격: 낮고 탁한 소리가 내려앉는다
    def f(t, i):
        return math.sin(sweep(420, 90, 0.3, t)) * math.exp(-t * 9) + noise() * 0.35 * math.exp(-t * 25)
    return render(0.32, f)


def enemy_hit():
    def f(t, i):
        return math.sin(sweep(600, 200, 0.12, t)) * math.exp(-t * 28) + noise() * 0.3 * math.exp(-t * 60)
    return render(0.15, f)


def bounce():
    # 튕김: 짧은 금속 '팅'
    def f(t, i):
        return math.sin(2 * math.pi * 2600 * t) * math.exp(-t * 55) * 0.8 + math.sin(2 * math.pi * 3900 * t) * math.exp(-t * 80) * 0.3
    return render(0.13, f)


def door():
    # 문이 열리는 소리: 올라가는 두 음
    def f(t, i):
        freq = 520 if t < 0.12 else 780
        return math.sin(2 * math.pi * freq * t) * math.exp(-(t % 0.12) * 14) * 0.9
    return render(0.3, f)


def jolt():
    # 기차 덜컹: 낮게 울리는 충격 두 번 (바퀴가 이음새를 넘는 소리)
    def f(t, i):
        v = 0
        for start, gain in ((0.0, 1.0), (0.11, 0.7)):
            tt = t - start
            if tt >= 0:
                v += gain * (math.sin(sweep(130, 45, 0.2, tt)) * math.exp(-tt * 14) + noise() * 0.45 * math.exp(-tt * 30))
        return v
    return render(0.4, f)


def win():
    notes = [(523, 0.0), (659, 0.14), (784, 0.28), (1046, 0.42)]

    def f(t, i):
        v = 0
        for freq, start in notes:
            tt = t - start
            if tt > 0:
                v += math.sin(2 * math.pi * freq * tt) * math.exp(-tt * 4)
        return v
    return render(1.1, f)


def lose():
    notes = [(392, 0.0), (330, 0.22), (262, 0.44), (196, 0.66)]

    def f(t, i):
        v = 0
        for freq, start in notes:
            tt = t - start
            if tt > 0:
                v += math.sin(2 * math.pi * freq * tt) * math.exp(-tt * 3.5) * (1 if math.sin(2 * math.pi * freq * tt) > -2 else 0)
        return v
    return render(1.3, f)


# 배경음악: 서부풍 짧은 곡을 코드로 만든다. 끝의 잔향은 처음에 겹쳐서 반복할 때 끊기지 않게 한다.
NOTE = {'E2': 82.4, 'F2': 87.3, 'G2': 98.0, 'A2': 110.0, 'C3': 130.8, 'D3': 146.8, 'E3': 164.8, 'G3': 196.0,
        'G#3': 207.7, 'A3': 220.0, 'B3': 246.9, 'C4': 261.6, 'D4': 293.7, 'E4': 329.6, 'F4': 349.2, 'G4': 392.0,
        'A4': 440.0, 'B4': 493.9, 'C5': 523.3, 'D5': 587.3, 'E5': 659.3, 'G5': 784.0, 'A5': 880.0}
CHORD = {'Am': ('A2', 'E3', ('A3', 'C4', 'E4')), 'G': ('G2', 'D3', ('G3', 'B3', 'D4')),
         'F': ('F2', 'C3', ('A3', 'C4', 'F4')), 'E': ('E2', 'E3', ('G#3', 'B3', 'E4'))}


def pluck(freq, seconds, damp=0.996):
    # 뜯는 줄 소리 (Karplus-Strong)
    n = int(RATE / freq)
    buf = [noise() for _ in range(n)]
    out = []
    for i in range(int(seconds * RATE)):
        v = buf[i % n]
        buf[i % n] = damp * 0.5 * (v + buf[(i + 1) % n])
        out.append(v)
    return out


def whistle(freq, seconds):
    def f(t, i):
        env = min(1.0, t * 14) * min(1.0, (seconds - t) * 8)
        vib = 0.009 * freq * math.sin(2 * math.pi * 5.5 * t) * min(1.0, t * 3)
        return env * (math.sin(2 * math.pi * freq * t + vib / 5.5) + noise() * 0.04)
    return render(seconds, f)


def clop(pitch):
    return render(0.07, lambda t, i: (math.sin(2 * math.pi * pitch * t) + noise() * 0.4) * math.exp(-t * 70))


def mix(track, part, at, gain):
    start = int(at * RATE)
    for i, v in enumerate(part):
        track[(start + i) % len(track)] += v * gain


def compose(bpm, chords, melody, drive):
    # chords: 마디마다 화음 하나(4박). melody: (시작 박, 길이 박, 음). drive 면 말발굽 박자와 빠른 스트럼
    beat = 60.0 / bpm
    track = [0.0] * int(len(chords) * 4 * beat * RATE)
    for bar, name in enumerate(chords):
        root, fifth, notes = CHORD[name]
        t0 = bar * 4 * beat
        for k in range(4):
            mix(track, pluck(NOTE[root if k % 2 == 0 else fifth], beat * 1.4), t0 + k * beat, 0.55)
            if drive:
                for j, n in enumerate(notes):                 # 엇박 스트럼
                    mix(track, pluck(NOTE[n], beat * 0.45, 0.99), t0 + (k + 0.5) * beat + j * 0.012, 0.22)
                mix(track, clop(620), t0 + k * beat, 0.30)
                mix(track, clop(470), t0 + (k + 0.66) * beat, 0.18)
        if not drive:
            for j, n in enumerate(notes + (notes[1],)):       # 느린 아르페지오
                mix(track, pluck(NOTE[n], beat * 2.5), t0 + j * beat, 0.30)
    for start, length, n in melody:
        mix(track, whistle(NOTE[n], length * beat), start * beat, 0.28)
    return track


def music_title():
    return compose(84, ['Am', 'G', 'F', 'E'] * 2,
                   [(0, 1.5, 'A4'), (1.5, .5, 'C5'), (2, 2, 'E5'), (4, 1.5, 'D5'), (5.5, .5, 'C5'), (6, 2, 'B4'),
                    (8, 1.5, 'A4'), (9.5, .5, 'B4'), (10, 2, 'C5'), (12, 3.5, 'B4'),
                    (16, 1, 'E5'), (17, 1, 'A5'), (18, 2, 'E5'), (20, 3, 'D5'), (24, 1, 'C5'), (25, 1, 'B4'),
                    (26, 2, 'A4'), (28, 3.5, 'E4')], drive=False)


def music_play():
    return compose(112, ['Am', 'Am', 'G', 'Am', 'F', 'G', 'E', 'Am'],
                   [(8, .75, 'E5'), (8.75, .25, 'D5'), (9, 1, 'B4'), (10, 2, 'D5'), (12, 1, 'C5'), (13, 1, 'B4'),
                    (14, 2, 'A4'), (16, 1.5, 'C5'), (17.5, .5, 'D5'), (18, 2, 'C5'), (20, 1, 'D5'), (21, 1, 'G5'),
                    (22, 2, 'D5'), (24, 1, 'E5'), (25, 1, 'D5'), (26, 2, 'B4'), (28, 3, 'A4')], drive=True)


def main():
    random.seed(1)
    sounds = {
        'enemy_shot': shot(1.5, 0.2), 'click': click(), 'kick': kick(),
        'hurt': hurt(), 'enemy_hit': enemy_hit(), 'bounce': bounce(), 'door': door(), 'win': win(),
        'lose': lose(),
    }
    sounds['music_title'] = music_title()
    sounds['music_play'] = music_play()
    for name, samples in sounds.items():
        print(save(name, samples))
    random.seed(2)             # 뒤에 더한 소리는 시드를 따로 줘서 앞 파일들이 바뀌지 않게
    print(save('jolt', jolt()))


if __name__ == '__main__':
    main()
