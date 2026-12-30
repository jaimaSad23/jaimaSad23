"""Falling petals and flying butterflies, layered over any profile SVG.

Run as a script to decorate files in place:  python decor.py <file.svg> [...]
"""
import random
import re
import sys
import zlib
from pathlib import Path

# Size of one displayed unit in each file's own coordinates, so that petals and
# butterflies look the same size in every section of the profile.
# Only a few sections get butterflies, so the page stays calm.
BUTTERFLIES = {"header.svg": 2, "missions.svg": 1, "footer.svg": 1}

UNITS = {"activity-graph.svg": 0.75, "snake-kocho.svg": 0.73}

WINGS = [("#ffd6e7", "#f25f9c"), ("#e9dcff", "#8e5bd6")]

STYLE = """<style>
.dfall{animation:dfall linear infinite}
@keyframes dfall{0%{transform:translate(0,-24px) rotate(0deg);opacity:0}10%{opacity:.9}88%{opacity:.75}100%{transform:translate(-110px,var(--drop)) rotate(520deg);opacity:0}}
.dflip{animation:dflip cubic-bezier(.45,0,.55,1) infinite alternate}
.dsway{animation:dsway cubic-bezier(.45,0,.55,1) infinite alternate}
@keyframes dsway{from{transform:translateX(-14px)}to{transform:translateX(14px)}}
@keyframes dflip{from{transform:scaleX(1)}to{transform:scaleX(.25)}}
@media (prefers-reduced-motion:reduce){.dfall,.dflip,.dsway{animation:none}.dfall,.dfly{display:none}}
</style>"""


def _wing(index):
    return (f'<path d="M1,-2C5,-20 22,-31 31,-23C37,-16 27,-2 3,1Z" fill="url(#dwing{index})" stroke="#3a1d5c" stroke-width="1.2"/>'
            f'<path d="M2,2C16,1 27,10 21,19C15,27 4,18 1,5Z" fill="url(#dwing{index})" stroke="#3a1d5c" stroke-width="1.2"/>'
            '<circle cx="25" cy="-20" r="2.3" fill="#fff"/><circle cx="29" cy="-14" r="1.4" fill="#fff"/><circle cx="17" cy="17" r="1.8" fill="#fff"/>'
            '<path d="M3,-2C10,-10 18,-17 26,-21M3,0C12,-4 19,-8 26,-13M3,4C9,9 13,13 17,19" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width=".8"/>')


def _butterfly(r, width, height, index):
    color = index % len(WINGS)
    # A closed, wandering loop across the section.
    points = [(r.uniform(.04, .96) * width, r.uniform(.12, .88) * height) for _ in range(4)]
    path = f"M{points[0][0]:.0f},{points[0][1]:.0f}"
    for i in range(4):
        # Catmull-Rom spline: the direction never jumps where two curves meet.
        p0, p1, p2, p3 = (points[(i + k - 1) % 4] for k in range(4))
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        path += f"C{c1[0]:.0f},{c1[1]:.0f} {c2[0]:.0f},{c2[1]:.0f} {p2[0]:.0f},{p2[1]:.0f}"
    duration, flap = r.uniform(30, 44), r.uniform(.32, .42)
    flapping = f'<g class="dflip" style="animation-duration:{flap:.2f}s">{_wing(color)}</g>'
    return (f'<g class="dfly"><animateMotion calcMode="paced" dur="{duration:.1f}s" begin="-{r.uniform(0, duration):.1f}s" repeatCount="indefinite" path="{path}"/>'
            f'<g transform="rotate({r.uniform(-25, 25):.0f}) scale({r.uniform(.6, .9):.2f})">{flapping}<g transform="scale(-1,1)">{flapping}</g>'
            '<ellipse rx="2" ry="11" cy="2" fill="#2a1644" stroke="#e9dcff" stroke-width=".7"/>'
            '<path d="M0,-9C-2,-16 -6,-19 -9,-20M0,-9C2,-16 6,-19 9,-20" fill="none" stroke="#e9dcff" stroke-width="1"/></g></g>')


def decorate(svg, name):
    """Return the SVG with petals and butterflies on top. Same name gives the same result."""
    if 'id="decor"' in svg:
        return svg
    x, y, w, h = (float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split())
    unit = UNITS.get(name, 1.0)
    width, height = w / unit, h / unit
    r = random.Random(zlib.crc32(name.encode()))
    petals = ""
    for _ in range(max(5, round(width * height / 26000))):
        duration = r.uniform(11, 19) * max(.6, min(1.6, height / 400))
        petals += (f'<g transform="translate({r.uniform(0, width + 100):.0f},0)">'
                   f'<g class="dfall" style="--drop:{height + 30:.0f}px;animation-duration:{duration:.1f}s;animation-delay:-{r.uniform(0, duration):.1f}s">'
                   f'<g class="dsway" style="animation-duration:{r.uniform(2, 3.6):.1f}s"><path d="M0,-10C7,-8 9,2 2,10L0,7L-2,10C-9,2 -7,-8 0,-10Z" fill="{r.choice(["#ffc2da", "#f7a8c4", "#f7a8c4", "#c8a2ff"])}" transform="scale({r.uniform(.45, .95):.2f})"/></g></g></g>')
    count = BUTTERFLIES.get(name, 0)
    start = r.randrange(len(WINGS))
    butterflies = "".join(_butterfly(r, width, height, start + i) for i in range(count))
    gradients = "".join(f'<linearGradient id="dwing{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
                        for i, (a, b) in enumerate(WINGS))
    layer = (f'<g id="decor" transform="translate({x:g},{y:g}) scale({unit})" aria-hidden="true">{STYLE}<defs>{gradients}</defs>'
             f'{petals}{butterflies}</g>')
    end = svg.rindex("</svg>")
    return svg[:end] + layer + svg[end:]


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        path = Path(arg)
        path.write_bytes(decorate(path.read_bytes().decode("utf-8"), path.name).encode("utf-8"))
