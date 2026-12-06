# Bara Depths: notes for Claude

The user is a 39-year-old gay architect who writes in Thai. Reply in Thai. Claude works as artist, writer and game developer and checks beauty and composition before showing anything.

## Censoring painted art (mosaic + SECRET bar)
- Censoring is part of the appeal: it makes a scene feel hotter, so it is used on purpose.
- The source paintings (generated elsewhere) have no genitals. The censor patch suggests there is something there.
- Draw the mosaic as a **shaft shape** in skin tone or dark, **with pubic hair around it**, at the crotch. It must read as a real organ hidden by the mosaic, not a smooth blank.
- Always add the **"SECRET" bar** over or next to the mosaic. Mosaic and bar always go together.
- Use it on any image where the crotch is bare. Images still covered by briefs, loincloth, jeans or a towel do not need it.
- Tool: `art/cards/mosaic.py` (stepped-ellipse grid mosaic). Censored examples: `web/art/paint/ben_s6-8`, `tiger_s8`, `ming_7`, `ming_8`.

## Standing rules
- All access is allowed; no need to ask for permission to read or run things.
- PixelLab (`art/pl.py`, `env PIXELLAB_KEY=proxy-injected`): be frugal, show the plan and get approval before generating, one stage at a time, and check proportions and anatomy before showing.
- Daily automated updates may generate PixelLab sprites or effect sprites only (max 30 gens/day), saved as proposals in `art/proposals/<date>/` and sent to the user; nothing goes into the game until the user approves.
- Do not use other artists' art or copy other games' assets. Reference images are for proportion and size only.
- Do not delete old art without asking.
- Commit and push to the session branch. Do not open PRs unless asked. Leave no untracked files (a stop hook checks).

## Game scope
- Six playable heroes only: ben, tiger, jay, dave, ming, singh (`CORE` in `web/depths/index.html`). Other characters are shelved in `S.bench`, not deleted.
- A fallen hero rests one expedition instead of dying.
- The gate (ประตูมิติ) is an artifact gacha using the 16 Loy Krathong relics (`web/art/arts/`).
- Quests (ปุ่ม "เควส"): a tutorial chain, plus private scenes for each hero at Lv4 and Lv8 (`HMS`).
