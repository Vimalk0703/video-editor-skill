# The style profile

A style profile is one markdown file that remembers what this creator likes, so every new video starts
from their approved choices instead of from zero. It is the most valuable file in the workflow: each edit
should leave it a little better.

## Where it lives

1. `video-style.md` in the working folder (per series or per channel), else
2. `~/.config/video-editor/style.md` (one creator, all projects).

Use `assets/style-profile.template.md` to start one. `examples/style-profile.example.md` in the repo is a
real, filled in profile from an AI education channel.

## What goes in it

- **Identity**: handle(s), channel language(s), audience.
- **Usual footage**: camera setups (talking head, whiteboard, desk), where the face sits, what is in shot.
- **Approved layouts**: which layout for which setup, with the measurements that worked.
- **Look**: colours with roles, fonts and weights, card style, logo sources, motion feel.
- **Captions**: on or off per language, style, size, position, highlight colour.
- **Sound**: SFX only or with music, density, measured levels that were approved, any approved music track.
- **Cutting**: how tight, which fillers to cut, what never to cut.
- **Words to fix**: product names and recurring mishearings.
- **Never do**: things the creator corrected (for example "never flip my footage").
- **Delivery**: chat size limit, folder, file naming, extra formats.

## When to update it

Two parts, two owners:
- The **learned rules** block (between `<!-- learned:start -->` and `<!-- learned:end -->`) is written
  automatically by `scripts/learn.py` from the user's own corrections and stated preferences. See
  `learning.md`. Never edit it by hand; use `learn.py rule` and `learn.py forget`.
- Everything **outside** that block (identity, colours, layouts with measurements) is the creator's. Offer
  additions at delivery and write them only after they say yes.

## How to use it at intake

Turn each relevant entry into the recommended option and say what "Same as last video" means in one line.
Still ask: the footage might call for something different.
