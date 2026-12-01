# 받은 그림(마젠타 배경)을 게임이 읽는 파일로 바꾼다. Pillow 가 필요하다(게임 본체는 필요 없음).
#   C:\Python313\python.exe tools\prep_sprites.py [원본폴더]      (기본: res\raw)
#
# 원본 폴더에 두는 파일과 결과:
#   <이름>_sheet.png   캐릭터 스프라이트 시트 한 장. 3줄(아래·위·오른쪽을 보는 모습) x 열(왼쪽부터 idle, walk1, walk2, kick)
#                      -> res\sprites\<이름>_<down|up|right>_<idle|walk1|walk2|kick>.png (모두 같은 크기 정사각, 발 기준 아래 가운데)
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
        if base.endswith('_sheet'):
            process_sheet(path, base[:-len('_sheet')])
        elif base.startswith('obs_'):
            process_obstacle(path, base)
        elif base.startswith('bg_'):
            process_background(path, base)
        else:
            print('  이름 규칙에 맞지 않아 건너뜀')


if __name__ == '__main__':
    main()
