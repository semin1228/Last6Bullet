# 스프라이트 시트 요청서 (Last 6 Bullet 그림 교체)

그림은 Antigravity(Stella) 등으로 만들고, 게임은 아래 형식을 읽는다. 그림이 없는 부분은 기존 도형으로 그려지므로 **만든 것부터 넣어도 된다**.
스타일 문단과 참고 그림은 `docs/GEMINI_IMAGE_PROMPTS.md` 의 "0. 공통 스타일"과 `docs/reference/` 를 그대로 쓴다.

## 1. 캐릭터: 한 장짜리 스프라이트 시트 (5장)

캐릭터마다 시트 **한 장**. 파일 이름은 `res/raw/<이름>_sheet.png`.

| 파일 | 캐릭터 |
|---|---|
| `sheriff_sheet.png` | 보안관 (주인공) |
| `picker_sheet.png` | 줍줍이 |
| `drunk_sheet.png` | 술꾼 |
| `hound_sheet.png` | 들개 |
| `boss_sheet.png` | 두목 |

시트 형식 (모든 캐릭터 같다):

- 크기 1536x1024 안팎, **배경은 순수한 마젠타(#FF00FF) 단색**
- **3줄 x 4열**, 그림 사이를 넉넉히 띄워 서로 닿지 않게 한다 (자동으로 잘라 내기 위해서)
- 줄: 1줄 = 화면 아래(보는 사람 쪽)를 봄, 2줄 = 뒷모습(화면 위쪽을 봄), 3줄 = 오른쪽 옆모습 (왼쪽은 게임이 뒤집어 쓴다)
- 열: 1 = 가만히 서 있음(idle), 2 = 걷기 왼발, 3 = 걷기 오른발, 4 = 공격(발차기, 두목·적은 총 쏘는 자세도 괜찮음)
- 12칸 모두 옷·모자·색·몸 비율이 같은 캐릭터, 발 아래 둥근 그림자 포함, 칸마다 크기 비슷하게

요청 문장 예 (캐릭터 설명만 바꾼다):

```
(공통 스타일 문단)
Create ONE sprite sheet on a single page, 1536x1024, of the SAME character: <캐릭터 설명>.
Solid pure magenta (#FF00FF) background. A clean grid of 3 rows x 4 columns with generous empty magenta space
between every pose so the poses can be cut apart.
Row 1: facing toward the viewer. Row 2: seen from behind, facing away. Row 3: facing right in side view.
Columns in every row: 1) idle standing, 2) walk step with left foot forward, 3) walk step with right foot forward,
4) quick kick forward. Same outfit, colors, hat and proportions in all 12 poses. Classic game sprite sheet.
```

캐릭터 설명:
- 보안관: a Wild West sheriff with a tan wide-brim hat, blue shirt, brown vest with a star badge, holding a revolver
- 줍줍이: a small scrappy bandit with a flat cap and a sack over the shoulder, crouched posture
- 술꾼: a drunk cowboy in a stained green vest holding a whiskey bottle, leaning to one side
- 들개: a lean stray hound dog, ears back, tail visible, alert pose (네 발, 사람 아님)
- 두목: a large outlaw boss in a long dark red coat and black wide-brim hat, two revolvers at the belt, broad shoulders

## 2. 장애물 (선택): 마젠타 배경, 512x512

`res/raw/obs_table.png`(술집 테이블), `obs_rock.png`(광산 바위), `obs_pillar.png`(은행 기둥), `obs_crate.png`(기차 상자, 아직 코드가 안 읽음). 사각형에 가깝게 꽉 차게.

## 3. 구역 배경 (선택): 1280x720

`res/raw/bg_saloon.png`, `bg_bank.png` 를 읽는다 (광산은 랜턴 빛 연출 때문에, 기차는 흔들림 연출 때문에 지금은 도형 그대로). 장애물과 인물은 그리지 않은 빈 방, 가운데는 비운다.

## 4. 넣는 법

1. 만든 그림을 `C:\dev\2dgp\Last6Bullet\res\raw\` 에 위 이름으로 넣는다.
2. 변환: `C:\Python313\python.exe tools\prep_sprites.py` (마젠타 제거, 칸 자르기, 크기 맞추기. 결과는 `res\sprites\`, `res\obs_*.png`, `res\bg_*.png`)
3. 게임 실행해서 확인: `C:\Python313\python.exe main.py`
4. 칸이 잘못 잘렸다고 출력되면(예: "줄 2개를 찾았다") 시트의 그림 사이 간격을 더 벌려 다시 만든다.

## 5. 옆모습 걷기 다시 만들기 (선택, 다리가 번갈아 나가게)

시트의 오른쪽 옆모습 걷기 두 장이 거의 같아서 다리 교차가 약하다. 캐릭터마다 **오른쪽을 보고 걷는 4컷을 한 줄로** 만든다.
파일 이름은 `res/raw/<이름>_walkright.png` (예: `sheriff_walkright.png`). 이미 변환해 둔 시트(`<이름>_sheet.png`)가 있어야 크기를 맞춘다.

- 크기 1536x512 안팎, 마젠타(#FF00FF) 배경, 1줄 x 4열, 그림 사이 넉넉히 띄움
- 같은 캐릭터를 오른쪽 옆모습으로, 걷기 한 바퀴: 1) 왼발이 앞으로 뻗은 순간, 2) 다리가 모이는 가운데, 3) 오른발이 앞으로 뻗은 순간, 4) 다리가 모이는 가운데
- 1번과 3번은 **앞발·뒷발 위치가 확실히 반대**여야 한다 (다리가 X 자로 교차해 보이게)

```
(공통 스타일 문단)
Create ONE walk-cycle strip on a single page, 1536x512, of the SAME character as the attached sprite sheet:
<캐릭터 설명>, facing RIGHT in side view. Solid pure magenta (#FF00FF) background, 4 poses in one row with generous
empty magenta space between them. Pose 1: left leg stretched forward, right leg back (stride). Pose 2: legs close
together passing each other. Pose 3: right leg stretched forward, left leg back (opposite stride). Pose 4: legs close
together passing each other again. Arms swing opposite to the legs. Same outfit, colors and size in all four.
```

변환: `C:\Python313\python.exe tools\prep_sprites.py` → `res\sprites\<이름>_right_run1~4.png`. 게임은 이 4컷이 있으면 옆모습 걷기에 쓴다.
