# Termux Animations ✨

Fun terminal animations that run live inside Termux. Pure Python —
nothing to install.

## Files

| File | What it does |
|---|---|
| `glitter_butterfly.py` | A blue butterfly flies across the screen, wings flapping, leaving a glitter trail |
| `i_love_you_globe.py` | A dotted globe forms out of drifting dots and "I love you" in many languages, then slowly rotates with sentence/language counters |
| `ascii_eye.py` | A cinematic eye made of dots that looks around and blinks |
| `infinity_heart.py` | A glowing heart drawn by travelling light with an infinity loop inside |
| `lyrics.py` | Karaoke-style song lines typed on screen with floating notes |
| `birthday_cake.py` | A glowing cake with nine flickering candles and confetti |
| `hundred_things.py` | Kind statements appear one by one in gold light |
| `suspended.py` | A glowing frame floats and reveals a heart |
| `black_hole.py` | A spinning black hole with a glowing accretion disk and photon ring |
| `birthday_animation.py` | A pink 3D fly-through of floating birthday messages, hearts and stars |
| `astronaut.py` | A lone astronaut drifts toward a planet |
| `ocean_drive.py` | Retro sunset drive with palms and neon road |
| `kitten.py` | A kitten plays with a ball of yarn |
| `newyear.py` | Snowy night, Christmas tree and fireworks |

## Install (once)

```bash
pkg update
pkg upgrade -y
pkg install git python
git clone https://github.com/rafixt/animations.git
cd animations
```

## How to run

```bash
python glitter_butterfly.py
python newyear.py
python kitten.py
python ocean_drive.py
python astronaut.py
python i_love_you_globe.py
python ascii_eye.py
python infinity_heart.py
python lyrics.py
python birthday_cake.py
python hundred_things.py
python suspended.py
python black_hole.py
python birthday_animation.py
python birthday_animation.py --name "Priya"
```

Stop with **Ctrl + C**. For the best look, shrink the Termux font
(pinch to zoom out) and use a dark background.

## Options

```bash
python glitter_butterfly.py --duration 15   # stop after 15 seconds
python i_love_you_globe.py --duration 20
python birthday_animation.py --name "Priya" --duration 20
```

Without `--duration`, every animation loops until you stop it.
