# 효과음 wav 를 코드로 합성해 res/sound/ 에 만든다 (외부 소리 파일 없이 저작권 문제 없음, 같은 결과를 다시 만들 수 있음).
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


def pickup():
    # 철컥: 금속 소리 두 번
    def f(t, i):
        a = math.sin(2 * math.pi * 1500 * t) * math.exp(-t * 60)
        t2 = t - 0.07
        b = math.sin(2 * math.pi * 2200 * t2) * math.exp(-t2 * 55) if t2 > 0 else 0
        return a * 0.8 + b + noise() * 0.15 * math.exp(-t * 90)
    return render(0.2, f)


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


def bell():
    # 결투 신호 종
    def f(t, i):
        return (math.sin(2 * math.pi * 880 * t) + 0.5 * math.sin(2 * math.pi * 1320 * t)) * math.exp(-t * 5)
    return render(0.6, f)


def main():
    random.seed(1)
    sounds = {
        'shot': shot(1.0), 'enemy_shot': shot(1.5, 0.2), 'click': click(), 'pickup': pickup(), 'kick': kick(),
        'hurt': hurt(), 'enemy_hit': enemy_hit(), 'bounce': bounce(), 'door': door(), 'win': win(),
        'lose': lose(), 'bell': bell(),
    }
    for name, samples in sounds.items():
        print(save(name, samples))


if __name__ == '__main__':
    main()
