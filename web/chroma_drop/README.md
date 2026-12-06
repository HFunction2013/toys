# chroma_drop · 色坠

A single-file browser game — one `chroma.html`, no build, no dependencies, no server. Open the
file and play.

## How to play

A ball keeps falling down an endless tower. Every layer has **two slabs: one matches the ball's
colour, one does not** — steer onto the matching one to pass through. Some layers carry a
**light array** that recolours the ball before you land, so you have to read the layer above
instead of trusting the colour you started with. Both slabs of a cleared layer part at once, so
the ball never bounces back into it.

Depth is the score; consecutive correct landings build a combo multiplier, three lives to a run.

## Notes

Rendering is a 2D canvas with a hand-rolled perspective transform (no WebGL, no libraries),
and the whole thing scales down to phone widths. Keyboard and touch both move the ball; sound
is off until you enable it.
