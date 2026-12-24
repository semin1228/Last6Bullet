# Last 6 Bullet

[한국어](README.md) | English

> Only six bullets in the room. Every shot you miss becomes your enemy's ammo.

A top-down Western arena shooter where you and the enemies fight over the same six bullets.
Solo project by Semin Son for a 2D Game Programming course (Fall 2026).

![Saloon](docs/shots/final_saloon.png)

- **Gameplay video:** [YouTube, 1 min 30 s, in Korean](https://youtu.be/K0yVdXRL3hM) (third presentation; the build has been polished since)
- **Built with:** Python 3.13, pico2d 1.5.1

## The core rule

Each zone always holds exactly six bullets. A fired bullet bounces up to twice, lands on the floor, and can be picked up by anyone.

- Shooting arms your enemies. Missing is expensive.
- After a bounce, a bullet can hit anyone, including the person who fired it.
- Enemies compete for ammo: one steals and shoots bullets, one kicks them to allies, and one swallows them.
- Your kick interrupts pickups and knocks bullets loose.

## Four zones, one twist each

| Zone | Twist |
|---|---|
| Saloon | Bullets ricochet off tables |
| Mine | You only see floor bullets inside your lantern light |
| Moving train | Bullets and people slide toward the back, and jolts can throw you off |
| Bank | A quick-draw duel decides how the six bullets are split for the boss fight |

| Mine | Train | Bank boss |
|---|---|---|
| ![Mine](docs/shots/final_mine.png) | ![Train](docs/shots/final_train.png) | ![Boss](docs/shots/final_boss_spread.png) |

## Technical highlights

- **Bullet ledger:** tracks every bullet in hands, on the floor and in the air, so the total stays at six. Press F1 to see it live.
- **Automated checks:** 140 checks run the game rules without opening a window (`tools/check.py`).
- **Bot-measured balance:** a bot plays each zone repeatedly and reports win rate and health lost, which guided the EASY and HARD settings (`tools/bot_measure.py`).
- **Reproducible captures:** scripts replay scenes to take screenshots and record demos (`tools/shot.py`, `tools/record.py`).

## Controls

| Input | Action |
|---|---|
| W A S D | Move |
| Mouse / left click | Aim / shoot |
| Space or right click | Kick |
| A / D on the title screen | Choose EASY or HARD |
| Esc | Pause |

## Run it

Tested on Windows with Python 3.13.

```
pip install pico2d==1.5.1 transitions
python main.py
python tools/check.py
```

## Use of AI and third-party assets

- I used AI tools for coding, design review and testing. Commits made with Claude carry a `Co-Authored-By` line.
- Character, background and obstacle art is AI-generated, then processed with `tools/prep_sprites.py`.
- The gunshot, pickup and bell sounds are CC0 recordings from Freesound ([credits](res/sound/CREDITS.md)). The two music tracks are synthesized by `tools/make_sounds.py`.

The design document ([PRD.md](PRD.md)) and development log ([docs/DEVLOG.md](docs/DEVLOG.md)) are in Korean.
