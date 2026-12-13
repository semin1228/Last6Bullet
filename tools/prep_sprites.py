# 받은 그림(마젠타 배경)을 게임이 읽는 파일로 바꾼다. Pillow 가 필요하다(게임 본체는 필요 없음).
#   C:\Python313\python.exe tools\prep_sprites.py [원본폴더]      (기본: res\raw)
#
# 원본 폴더에 두는 파일과 결과:
#   <이름>_sheet.png   캐릭터 스프라이트 시트 한 장. 3줄(아래·위·오른쪽을 보는 모습) x 열(왼쪽부터 idle, walk1, walk2, kick)
#                      -> res\sprites\<이름>_<down|up|right>_<idle|walk1|walk2|kick>.png (모두 같은 크기 정사각, 발 기준 아래 가운데)
#   <이름>_walkright.png  (선택) 오른쪽 옆모습 걷기 4컷을 한 줄로 -> res\sprites\<이름>_right_run1~4.png (시트를 먼저 변환해 둘 것)
#   obs_*.png          장애물 그림 (마젠타 배경 제거, 가장자리 여백 자름) -> res\obs_*.png
#   bg_*.png           구역 배경 -> 1280x720 으로 맞춰 res\bg_*.png
# 시트의 칸 구분은 마젠타 배경에서 그림 덩어리를 찾아 자동으로 한다. 덩어리를 못 찾으면 칸을 균등하게 나눈다.
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
RES = os.path.join(ROOT, 'res')
DIRS = ['down', 'up', 'right']
ANIMS = ['idle', 'walk1', 'walk2', 'kick']
LEG_PART, LEG_HALF, LEG_LIFT = 0.24, 0.155, 0.065   # 다리 높이, 한쪽 다리 폭, 드는 높이 (그림 크기에 대한 비율)
MIN_GAP = 10            # 이 픽셀 이하로 붙어 있는 덩어리는 한 그림으로 본다


def key_out_magenta(im):
    # 마젠타 계열(분홍 번짐 포함)을 투명하게 만든다. 가장자리 분홍 테두리는 한 픽셀 깎아 지운다.
    im = im.convert('RGBA')
    px = im.load()
    w, h = im.size
    alpha = Image.new('L', (w, h), 255)
    ap = alpha.load()
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            if r > 170 and b > 120 and g < min(r, b) - 60:
                ap[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3))
    im.putalpha(alpha)
    return im


def groups(counts, min_gap):
    # 0 이 아닌 값이 이어진 구간 [(시작, 끝), ...]. 간격이 min_gap 이하면 합친다.
    spans, start = [], None
    for i, c in enumerate(counts):
        if c > 1 and start is None:
            start = i
        elif c <= 1 and start is not None:
            spans.append([start, i])
            start = None
    if start is not None:
        spans.append([start, len(counts)])
    merged = []
    for s in spans:
        if merged and s[0] - merged[-1][1] <= min_gap:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    return merged


def projection(alpha, box, axis):
    l, t, r, b = box
    px = alpha.load()
    if axis == 'rows':
        return [sum(1 for x in range(l, r) if px[x, y] > 0) for y in range(t, b)]
    return [sum(1 for y in range(t, b) if px[x, y] > 0) for x in range(l, r)]


def split_even(total, n):
    return [[round(total * i / n), round(total * (i + 1) / n)] for i in range(n)]


def cut_sheet(im):
    # 시트를 (줄, 열) 칸으로 나눈다. 반환: {(줄, 열): 이미지}
    w, h = im.size
    alpha = im.split()[3]
    rows = groups(projection(alpha, (0, 0, w, h), 'rows'), MIN_GAP)
    if len(rows) != len(DIRS):
        print('  줄 %d개를 찾았다(기대 %d) -> 균등 분할' % (len(rows), len(DIRS)))
        rows = split_even(h, len(DIRS))
    frames = {}
    for ri, (t, b) in enumerate(rows):
        cols = groups(projection(alpha, (0, t, w, b), 'cols'), MIN_GAP)
        if not 2 <= len(cols) <= len(ANIMS):
            print('  %s 줄: 그림 %d개(기대 %d) -> 균등 분할' % (DIRS[ri], len(cols), len(ANIMS)))
            cols = split_even(w, len(ANIMS))
        for ci, (l, r) in enumerate(cols):
            cell = im.crop((l, t, r, b))
            box = cell.getbbox()
            if box:
                frames[(ri, ci)] = cell.crop(box)
    return frames


def process_sheet(path, name):
    im = key_out_magenta(Image.open(path))
    frames = cut_sheet(im)
    if not frames:
        print('  그림을 찾지 못했다')
        return
    size = max(max(f.size) for f in frames.values()) + 8
    out_dir = os.path.join(RES, 'sprites')
    os.makedirs(out_dir, exist_ok=True)
    for (ri, ci), f in frames.items():
        canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        canvas.paste(f, ((size - f.width) // 2, size - f.height - 4), f)   # 발 기준: 아래 가운데
        canvas.save(os.path.join(out_dir, '%s_%s_%s.png' % (name, DIRS[ri], ANIMS[ci])))
    print('  %s: 칸 %d개, 한 칸 %dx%d' % (name, len(frames), size, size))


def process_walkright(path, name):
    # 오른쪽 옆모습 걷기 4컷(한 줄 x 4열) -> <이름>_right_run1~4.png. 크기는 이미 만든 오른쪽 idle 그림의 키에 맞춘다.
    im = key_out_magenta(Image.open(path))
    alpha = im.split()[3]
    cols = groups(projection(alpha, (0, 0, im.width, im.height), 'cols'), MIN_GAP)
    if len(cols) != 4:
        print('  그림 %d개를 찾았다(기대 4) -> 균등 분할' % len(cols))
        cols = split_even(im.width, 4)
    frames = []
    for l, r in cols:
        cell = im.crop((l, 0, r, im.height))
        box = cell.getbbox()
        if box:
            frames.append(cell.crop(box))
    ref_path = os.path.join(RES, 'sprites', '%s_right_idle.png' % name)
    if len(frames) != 4 or not os.path.exists(ref_path):
        print('  4컷을 못 얻었거나 %s_right_idle.png 가 없다. 시트(%s_sheet.png)를 먼저 변환한다' % (name, name))
        return
    ref = Image.open(ref_path)
    size = ref.width
    ref_h = ref.getbbox()[3] - ref.getbbox()[1]
    scale = ref_h / max(f.height for f in frames)               # 가장 큰 컷이 idle 그림의 키가 되도록
    for i, f in enumerate(frames, 1):
        f = f.resize((max(1, round(f.width * scale)), max(1, round(f.height * scale))), Image.LANCZOS)
        canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        canvas.paste(f, ((size - f.width) // 2, size - f.height - 4), f)
        canvas.save(os.path.join(RES, 'sprites', '%s_right_run%d.png' % (name, i)))
    print('  %s: 옆모습 걷기 4컷 (한 칸 %dx%d)' % (name, size, size))


def make_front_walk(name):
    # 앞·뒷모습 걷기 두 컷은 받은 그림이 몸이 옆으로 돌아간 자세라, 서 있는 그림과 번갈아 나오면 튄다.
    # 그래서 서 있는 그림에서 다리를 한쪽씩 들어 올려 다시 만든다. 들개는 다리 모양이 달라 walk1 을 뒤집어 쓴다.
    for d in ('down', 'up'):
        path = os.path.join(RES, 'sprites', '%s_%s_%%s.png' % (name, d))
        if name == 'hound':
            Image.open(path % 'walk1').transpose(Image.FLIP_LEFT_RIGHT).save(path % 'walk2')
            continue
        idle = Image.open(path % 'idle').convert('RGBA')
        l, t, r, b = idle.getbbox()
        cx = idle.width // 2
        hip = b - round((b - t) * LEG_PART)
        half, lift = round(idle.width * LEG_HALF), round(idle.height * LEG_LIFT)
        for anim, box in (('walk1', (cx - half, hip, cx, b)), ('walk2', (cx, hip, cx + half, b))):
            leg = idle.crop(box)
            body = idle.copy()
            body.paste((0, 0, 0, 0), box)
            out = Image.new('RGBA', idle.size, (0, 0, 0, 0))
            out.paste(leg, (box[0], box[1] - lift))        # 든 다리는 몸 뒤에 깐다
            out.alpha_composite(body)
            out.save(path % anim)
    print('  %s: 앞·뒷모습 걷기 다시 만듦' % name)


def process_obstacle(path, name):
    im = key_out_magenta(Image.open(path))
    box = im.getbbox()
    if box:
        im = im.crop(box)
    im.save(os.path.join(RES, name + '.png'))
    print('  %s: %dx%d' % (name, im.width, im.height))


def process_background(path, name):
    im = Image.open(path).convert('RGB').resize((1280, 720), Image.LANCZOS)
    # 생성 도구가 오른쪽 아래에 찍는 반짝이 마크를 주변 색으로 뭉개 지운다
    box = (1190, 632, 1262, 704)
    patch = im.crop((box[0], box[1] - 72, box[2], box[3] - 72))      # 바로 위쪽 같은 크기 조각
    mask = Image.new('L', patch.size, 0)
    ImageDraw.Draw(mask).ellipse((2, 2, patch.width - 3, patch.height - 3), fill=255)
    im.paste(patch, box[:2], mask.filter(ImageFilter.GaussianBlur(6)))
    im.save(os.path.join(RES, name + '.png'))
    print('  %s: 1280x720' % name)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, 'raw')
    if not os.path.isdir(src):
        print('원본 폴더가 없다:', src)
        return
    os.makedirs(RES, exist_ok=True)
    for fn in sorted(os.listdir(src)):
        base, ext = os.path.splitext(fn)
        if ext.lower() not in ('.png', '.jpg', '.jpeg'):
            continue
        path = os.path.join(src, fn)
        print(fn)
        if base.endswith('_walkright'):
            process_walkright(path, base[:-len('_walkright')])
        elif base.endswith('_sheet'):
            process_sheet(path, base[:-len('_sheet')])
        elif base.startswith('obs_'):
            process_obstacle(path, base)
        elif base.startswith('bg_'):
            process_background(path, base)
        else:
            print('  이름 규칙에 맞지 않아 건너뜀')
    for fn in sorted(os.listdir(src)):
        if fn.endswith('_sheet.png'):
            make_front_walk(fn[:-len('_sheet.png')])


if __name__ == '__main__':
    main()
