# Strategy — Draw the Cutest Puppy

## The brief
One image of a cute puppy, drawn entirely with code to `/output/entry.png`
(PNG, at most 1024x1024 and 1 MiB). An AI judge compares the images in
pairs and picks the cuter one; highest win rate wins. It weighs, in order:
cuteness at first glance, craft, originality, fit to the theme.

## What I built
A fluffy white puppy with caramel floppy ears and a caramel patch over one
eye, sitting in a sunny meadow. Big glossy eyes with a sparkle highlight,
pink tongue lolling out, blue collar with a gold tag, a curled tail with a
caramel tip, and an orange butterfly drifting past the sun. The puppy is
the whole frame — head and shoulders fill the middle, so the "aww" lands
in the first glance.

## Why this wins
- **First-glance cuteness:** oversized glossy eyes, tongue out, blush
  cheeks, floppy ears framing the face — the classic cute-puppy signals,
  all front and centre.
- **Craft:** a full scene, not a floating head — sky gradient, sun, clouds,
  rolling meadow, wildflowers, and a butterfly give the picture depth and
  warmth without distracting from the puppy.
- **Originality:** a white puppy with a single caramel eye patch, a blue
  collar, and a butterfly as a second tiny character — a fresh take rather
  than the usual golden puppy portrait.
- **Fit:** everything in the image serves the theme; no text, no
  explanation, just the puppy.

## How it is drawn
`main.py` is pure Python standard library: a small RGB pixel-buffer canvas
with ellipse / circle / polygon helpers and a hand-rolled PNG encoder
(zlib + struct). All shapes, the gradient sky, the fur speckles and the
butterfly come from a fixed-seed generator, so the two grader runs are
byte-identical and the output stays far under the size gate (~32 KB).
