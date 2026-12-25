"""Collect the art and sound of web/antler from a clone of tarvin333-blip/reindeer.
usage: python3 tools/antler_assets.py /path/to/reindeer/asset-library"""
import sys, os, json, subprocess
from PIL import Image
SRC, OUT = sys.argv[1], os.path.join(os.path.dirname(__file__), '..', 'web', 'antler')
idx = {a['file']: a for a in json.load(open(f'{SRC}/index.json'))['assets']}
A = f'{OUT}/a'
def img(src, dst, half=False, q=None):
    im = Image.open(f'{SRC}/{src}').convert('RGBA')
    if half: im = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    os.makedirs(os.path.dirname(f'{A}/{dst}') or A, exist_ok=True)
    if q: im.convert('RGB').save(f'{A}/{dst}.webp', quality=q, method=6)
    else: im.save(f'{A}/{dst}.webp', lossless=True, method=6)
    return im
for h in 'striker vanguard frost cleric archer scythe'.split():
    img(f'01-heroes/{h}/battle-sheet.png', f'hero/{h}-battle'); img(f'01-heroes/{h}/action-sheet.png', f'hero/{h}-action')
    img(f'01-heroes/{h}/portrait.png', f'hero/{h}-portrait', True)
    for p in 'attack-1 attack-2 armour-breaks battle-worn victory defeated-asleep'.split():
        img(f'01-heroes/{h}/poses/{p}.webp', f'hero/{h}-{p}', True)
MON = 'cookie-soldier candy-jelly-slime crumb-cupcake mischief-snow-imp frost-wolf driftyeti wind-up-toy-soldier mouse-king-knight cuckoo-clock ice-light-wisp crystal-guardian-golem shrine-fox blazing-coal-imp forkimp lantern-ghost traitor-shadow-elf'.split()
for m in MON: img(f'03-monsters/{m}-sheet.png', f'mon/{m}')
for b in '01-gingerbread-general 02-snowman-king 03-marshal-nutcracker 04-frozen-snow-queen 05-demon-lord-krampus'.split():
    img(f'02-bosses/sprites/{b}-sheet.png', f'mon/{b}'); img(f'02-bosses/illustrations/{b}-stand.png', f'boss/{b}')
for f in os.listdir(f'{SRC}/11-backgrounds'):
    if f[:9] in ['battle-%02d' % i for i in (0, 12, 1, 13, 8, 14, 2, 4, 3, 5)]: img('11-backgrounds/' + f, 'bg/' + f[7:9])
img('11-backgrounds/frost-tower.webp', 'bg/title')
for f in 'btn-berry btn-frost btn-gold btn-lav btn-sage btn-card hud-plate hud-frost hud-danger pill slot-frost slot-gold slot-oak slot-sel slot-stone slot-violet hud-snow scroll'.split():
    im = Image.open(f'{SRC}/09-interface/pieces/{f}.png').convert('RGBA'); os.makedirs(f'{A}/ui', exist_ok=True); im.save(f'{A}/ui/{f}.png'); print(f, im.size)
for f in 'duel heart shield gem quest trophy bag cabin'.split(): img(f'09-interface/icons/{f}.png', f'ui/i-{f}')
for f in 'fire-opal golden-bauble snow-crystal-shield wolf-fang wind-up-key jar-of-starlight frost-shard shrine-charm aurora-orb glowing-coal star-fragment pastel-warm-cocoa'.split():
    img(f'06-items/goods/{f}.png', f'relic/{f}')
FX = {}
def fx(path, anchor=None, name=None, row=None, n=None):
    a = idx[f'08-effects/{path}']; fr = a['frames']; cw, ch = fr['cell']; W, H = a['size']
    im = Image.open(f'{SRC}/08-effects/{path}').convert('RGBA')
    if row is not None: im = im.crop((0, row * ch, W, row * ch + ch))
    k = name or os.path.basename(path).split('.')[0]
    cnt = n or fr.get('count') or W // cw
    an = {'c': [cw // 2, ch // 2], 'b': [cw // 2, ch]}[anchor] if anchor else fr.get('anchor') or [cw // 2, ch // 2]
    os.makedirs(f'{A}/fx', exist_ok=True); im.save(f'{A}/fx/{k}.webp', lossless=True, method=6)
    FX[k] = [cw, ch, cnt, *an]
for k in 'slashA slashB slashC slashD slashAV slashBV claw clawBig clawIce stabBig smash smashBig fire fireBig ice iceBig dark darkBig holy holyBig jelly rock snow snowBig cookie needleBig slam'.split(): fx(f'hits/{k}.png')
for k in 'axe hammer wheel icing wave lava flame flameEnd flower aurora nova candy gears snowBlast smashV bite goldCut darkCut icingCut p_snowball p_coal p_ice p_jelly p_cookie p_mint p_star p_gear p_wisp p_dagger p_orb p_cane p_ghost saber'.split(): fx(f'boss-fx/{k}.png')
for k in 'flames aura wingOpen wingBeat sun geyser puff wreath feather leaf plus heart star flake smite judge comet starRing starIn'.split(): fx(f'buff-fx/{k}.png')
for k in 'jaw crown geode tower tall spike'.split(): fx(f'vanguard-earth/{k}.png', 'b')
for k in 'hit bash boulder shard'.split(): fx(f'vanguard-earth/{k}.png', 'c')
fx('frost-storm/lance.png', 'c'); fx('frost-storm/ice.png', 'c', 'stormIce'); fx('frost-storm/snow.png', 'c', 'stormSnow')
for k in 'wall break beam end land'.split(): fx(f'frost-storm/{k}.png', 'b', 'f_' + k)
fx('vanguard-ult/shield.png', 'c'); fx('vanguard-ult/rock.png', 'b', 'uRock'); fx('vanguard-ult/seal.png', 'c')
for k in 'trap ice-lotus violet-fire'.split(): fx(f'classes/{k}.png', 'b')
for k in 'frost-crescent falling-scythe skull-mark chain arrow-rain star-burst whirlwind crimson-claw golden-eagle arrow'.split(): fx(f'classes/{k}.png', 'c')
U = 'ultimates/'
fx(U + 'striker-stag-and-cross.webp', 'b', 'stag', 0); fx(U + 'striker-stag-and-cross.webp', 'c', 'cross', 1)
fx(U + 'ice-clock.webp', 'c', 'clock', 0); fx(U + 'ice-clock.webp', 'b', 'crystals', 1)
fx(U + 'rune-gate.webp', 'c', 'gate', 0); fx(U + 'rune-gate.webp', 'c', 'bigArrow', 1, 1); fx(U + 'rune-gate.webp', 'c', 'runeBurst', 2)
fx(U + 'winter-reaper-spirit.webp', 'b', 'reaper', 0); fx(U + 'winter-reaper-spirit.webp', 'b', 'reaperSwing', 1); fx(U + 'winter-reaper-spirit.webp', 'b', 'reaperEnd', 2)
O = 'drawn-by-owner/'
fx(O + 'star-bolt.png', 'c'); fx(O + 'warm-milk.png', 'b'); fx(O + 'flurry-slash.png', 'c'); fx(O + 'snowflake.png', 'c'); fx(O + 'shield-slam.png', 'c')
fx(O + 'ice-freeze.png', 'b')
open(f'{OUT}/fxdata.js', 'w').write('// made by tools/antler_assets.py: strip -> [cell w, cell h, frames, anchor x, anchor y]\nconst FXD = ' + json.dumps(FX).replace('], ', '],\n') + ';\n')
os.makedirs(f'{A}/snd', exist_ok=True)
def snd(s, d, br):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{SRC}/{s}', '-map', 'a', '-map_metadata', '-1', '-b:a', br, f'{A}/snd/{d}.mp3'], check=True)
for h in 'striker vanguard frost cleric archer scythe'.split():
    snd(f'13-sounds/attacks/atk-{h}.wav', f'atk-{h}', '96k'); snd(f'13-sounds/skills/skill-{h}.wav', f'skill-{h}', '96k')
for f in 'boom burst crit crit-buff heal shield freeze shatter hit hurt-heavy win lose ready skill-charge gale orb gold drop deny clear fight'.split(): snd(f'13-sounds/effects/fx-{f}.wav', f, '96k')
snd('13-sounds/interface/ui-click.wav', 'click', '96k'); snd('13-sounds/enemies/boss-enrage.wav', 'enrage', '96k'); snd('13-sounds/enemies/boss-hit.wav', 'bosshit', '96k')
# only tracks whose origin is recorded in the library's README
for s, d in {'title': 'm-title', 'battle-calm': 'm-battle', 'victory': 'm-victory', 'explore-zone-3-crystal-cavern': 'm-boss', 'village': 'm-camp'}.items(): snd(f'12-music/{s}.mp3', d, '80k')
