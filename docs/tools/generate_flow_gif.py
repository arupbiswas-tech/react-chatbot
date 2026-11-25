"""Render docs/assets/functional-flow.gif - the animated end-to-end functional flow.

Run:  python -m pip install pillow  &&  python docs/tools/generate_flow_gif.py
"""

from __future__ import annotations

import math
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "assets" / "functional-flow.gif"
W, H, SS = 1000, 640, 2  # final size, supersample factor

FONT_DIR = Path("C:/Windows/Fonts")


def font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    name = ("consolab.ttf" if bold else "consola.ttf") if mono else (
        "segoeuib.ttf" if bold else "segoeui.ttf"
    )
    for candidate in (FONT_DIR / name, Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")):
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size * SS)
    return ImageFont.load_default()


BG = (13, 17, 28)
PANEL = (22, 28, 45)
EDGE = (52, 62, 90)
TEXT = (230, 235, 247)
MUTED = (140, 152, 180)
INGEST = (56, 189, 248)  # sky
CHAT = (167, 139, 250)  # violet
GOOD = (52, 211, 153)
WARN = (251, 191, 36)

# name -> (x0, y0, x1, y1, title, subtitle, accent)
NODES = {
    "ui": (30, 190, 230, 320, "React UI", "Vite · TS · MUI", (96, 165, 250)),
    "api": (380, 190, 600, 320, "FastAPI", "routers → services", (45, 212, 191)),
    "emb": (770, 90, 970, 170, "Embedder", "MiniLM-L6-v2 · local", (244, 114, 182)),
    "db": (770, 215, 970, 295, "ChromaDB", "cosine HNSW · /data", (251, 146, 60)),
    "llm": (770, 340, 970, 420, "Groq LLM", "answers from context", (250, 204, 21)),
}

# (scene, src, dst, edge label, title, detail, chip)
STEPS = [
    ("ingest", "ui", "api", "multipart file", "Upload a document",
     "The user picks a .pdf or .txt. The browser checks type and size, then POSTs it to the API.",
     "POST /ingest"),
    ("ingest", "api", "api", "validate · extract", "Validate and extract text",
     "Extension (415) and size (413) are checked. pypdf reads each page, keeping page numbers, and whitespace is cleaned.",
     "pypdf"),
    ("ingest", "api", "api", "chunk", "Split into overlapping chunks",
     "Text is cut into ~800-character chunks with 100 characters of overlap, preferring word boundaries. Every chunk keeps source + page.",
     "800 / 100"),
    ("ingest", "api", "emb", "chunk texts", "Embed the chunks",
     "The local sentence-transformers model turns each chunk into a normalised 384-dimension vector, in a threadpool.",
     "embed_texts()"),
    ("ingest", "api", "db", "vectors + metadata", "Store in the vector database",
     "Vectors, text and metadata are saved to ChromaDB in batches. A named Docker volume keeps them across restarts.",
     "collection.add()"),
    ("ingest", "api", "ui", "{document_id, chunks}", "Ready to answer",
     "The API returns the document id and chunk count. The UI shows a chip and a success toast.",
     "200 OK"),
    ("chat", "ui", "api", "{question}", "Ask a question",
     "The user sends a question. The hook adds it to the transcript and shows a typing indicator.",
     "POST /chat"),
    ("chat", "api", "emb", "question", "Embed the question",
     "The same model embeds the question, so it lands in the same vector space as the chunks.",
     "embed_texts()"),
    ("chat", "api", "db", "top-k = 4", "Similarity search",
     "ChromaDB returns the 4 nearest chunks by cosine distance, with their metadata.",
     "collection.query()"),
    ("chat", "db", "api", "chunks + distances", "Filter by relevance",
     "Chunks farther than max_distance (0.8) are dropped. If nothing is left, the LLM is never called and the answer is \"I don't know\".",
     "max_distance"),
    ("chat", "api", "llm", "question + context", "Grounded prompt",
     "The prompt says: answer ONLY from the numbered passages, or reply \"I don't know\". Passages are treated as data, never instructions.",
     "AsyncGroq"),
    ("chat", "llm", "api", "answer", "Model answers",
     "Groq returns a concise answer at temperature 0.1. Errors map to 502 (LLM failed) or 503 (not configured).",
     "chat.completions"),
    ("chat", "api", "api", "attach sources", "Attach sources",
     "A real answer is returned with source, page and snippet for each chunk used. An \"I don't know\" answer returns no sources.",
     "sources[]"),
    ("chat", "api", "ui", "{answer, sources}", "Render the answer",
     "The UI renders the answer as safe Markdown (no raw HTML) with an expandable Sources panel. Errors offer a Retry.",
     "react-markdown"),
]

SCENE_COLOR = {"ingest": INGEST, "chat": CHAT}
SCENE_NAME = {"ingest": "1 · INGEST", "chat": "2 · CHAT"}


def new_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W * SS, H * SS), BG)
    return img, ImageDraw.Draw(img)


def S(v: float) -> float:
    return v * SS


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([S(c) for c in box], radius=S(r), fill=fill, outline=outline, width=int(S(width)))


def text(d, xy, s, f, fill=TEXT, anchor="la"):
    d.text((S(xy[0]), S(xy[1])), s, font=f, fill=fill, anchor=anchor)


def center(n):
    x0, y0, x1, y1 = NODES[n][:4]
    return ((x0 + x1) / 2, (y0 + y1) / 2)


def anchor_point(src, dst):
    """Point on src's boundary facing dst."""
    cx, cy = center(src)
    tx, ty = center(dst)
    x0, y0, x1, y1 = NODES[src][:4]
    dx, dy = tx - cx, ty - cy
    hw, hh = (x1 - x0) / 2, (y1 - y0) / 2
    k = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
    return (cx + dx * k, cy + dy * k)


def edge_points(src, dst):
    return anchor_point(src, dst), anchor_point(dst, src)


STATIC_EDGES = [("ui", "api"), ("api", "emb"), ("api", "db"), ("api", "llm")]


def draw_header(d, scene):
    text(d, (30, 18), "RAG Chatbot", font(26, True), TEXT)
    text(d, (30, 50), "End-to-end functional flow", font(14), MUTED)
    x = 640
    for key in ("ingest", "chat"):
        active = key == scene
        col = SCENE_COLOR[key]
        rrect(d, (x, 22, x + 160, 54), 16, fill=col if active else PANEL, outline=col, width=1.5)
        text(d, (x + 80, 38), SCENE_NAME[key], font(14, True), BG if active else col, "mm")
        x += 175
    d.line([(0, S(76)), (S(W), S(76))], fill=EDGE, width=int(S(1)))


def draw_nodes(d, active=()):
    for name, (x0, y0, x1, y1, title, sub, accent) in NODES.items():
        on = name in active
        rrect(d, (x0, y0, x1, y1), 14, fill=PANEL, outline=accent if on else EDGE, width=3 if on else 1.5)
        if on:
            rrect(d, (x0 - 4, y0 - 4, x1 + 4, y1 + 4), 17, outline=accent + (), width=1)
        d.rectangle([S(x0 + 14), S(y0 + 14), S(x0 + 20), S(y0 + 44)], fill=accent)
        text(d, (x0 + 30, y0 + 12), title, font(19, True), TEXT)
        text(d, (x0 + 30, y0 + 40), sub, font(12), MUTED)
    text(d, (130, 335), "browser :8080", font(12), MUTED, "ma")
    text(d, (490, 335), "container :8000", font(12), MUTED, "ma")


def draw_edges(d, active_edge, color):
    for a, b in STATIC_EDGES:
        p, q = edge_points(a, b)
        live = active_edge is not None and {a, b} == set(active_edge)
        d.line([(S(p[0]), S(p[1])), (S(q[0]), S(q[1]))],
               fill=color if live else EDGE, width=int(S(3 if live else 2)))


def arrow_head(d, tip, frm, color, size=11):
    ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
    pts = [tip]
    for off in (2.6, -2.6):
        pts.append((tip[0] - size * math.cos(ang + off * 0.2 + (0 if off > 0 else 0)) ,
                    tip[1] - size * math.sin(ang + off * 0.2)))
    d.polygon([(S(x), S(y)) for x, y in pts], fill=color)


def draw_packet(d, src, dst, t, color, label):
    p, q = edge_points(src, dst)
    x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
    arrow_head(d, q, p, color)
    r = 9
    d.ellipse([S(x - r - 5), S(y - r - 5), S(x + r + 5), S(y + r + 5)], fill=tuple(int(c * 0.35 + BG[i] * 0.65) for i, c in enumerate(color)))
    d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], fill=color)
    # label pill, placed above the line midpoint
    f = font(12, True, mono=True)
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    wlab = d.textlength(label, font=f) / SS + 18
    horizontal = abs(q[0] - p[0]) > abs(q[1] - p[1])
    ly = my - 26 if horizontal else my
    lx = mx if horizontal else mx - wlab / 2 - 12
    if not horizontal and q[0] >= p[0]:
        lx = mx - wlab - 14
    rrect(d, (lx - wlab / 2 if horizontal else lx, ly - 12, lx + wlab / 2 if horizontal else lx + wlab, ly + 12), 12, fill=PANEL, outline=color, width=1.2)
    text(d, (lx if horizontal else lx + wlab / 2, ly), label, f, color, "mm")


def draw_pulse(d, node, t, color, label):
    x0, y0, x1, y1 = NODES[node][:4]
    grow = 4 + 10 * t
    rrect(d, (x0 - grow, y0 - grow, x1 + grow, y1 + grow), 18 + grow / 2,
          outline=tuple(int(c * (1 - t * 0.7) + BG[i] * t * 0.7) for i, c in enumerate(color)), width=3)
    f = font(12, True, mono=True)
    w = d.textlength(label, font=f) / SS + 20
    cx = (x0 + x1) / 2
    rrect(d, (cx - w / 2, y0 - 38, cx + w / 2, y0 - 14), 12, fill=PANEL, outline=color, width=1.2)
    text(d, (cx, y0 - 26), label, f, color, "mm")


def draw_caption(d, idx, color):
    scene, _, _, _, title, detail, chip = STEPS[idx]
    rrect(d, (20, 448, W - 20, H - 18), 16, fill=PANEL, outline=EDGE, width=1.5)
    cx, cy = 66, 500
    d.ellipse([S(cx - 26), S(cy - 26), S(cx + 26), S(cy + 26)], fill=color)
    text(d, (cx, cy), str(idx + 1 if scene == "ingest" else idx + 1 - 6), font(24, True), BG, "mm")
    text(d, (112, 470), title, font(24, True), TEXT)
    cw = d.textlength(chip, font=font(13, True, mono=True)) / SS + 22
    rrect(d, (W - 44 - cw, 472, W - 44, 500), 14, outline=color, width=1.5)
    text(d, (W - 44 - cw / 2, 486), chip, font(13, True, mono=True), color, "mm")
    body = font(16)
    lines = textwrap.wrap(detail, width=92)[:3]
    for i, line in enumerate(lines):
        text(d, (112, 512 + i * 24), line, body, MUTED)
    # progress dots for this scene
    scene_idx = [i for i, s in enumerate(STEPS) if s[0] == scene]
    x = 112
    for i in scene_idx:
        on = i == idx
        d.ellipse([S(x), S(594), S(x + (22 if on else 10)), S(604)], fill=color if on else EDGE) if False else None
        rrect(d, (x, 596, x + (28 if on else 10), 604), 4, fill=color if i <= idx else EDGE)
        x += 36 if on else 18


def frame_step(idx, t):
    scene, src, dst, label, *_ = STEPS[idx]
    color = SCENE_COLOR[scene]
    img, d = new_canvas()
    draw_header(d, scene)
    draw_edges(d, (src, dst) if src != dst else None, color)
    active = (src, dst) if t >= 0 else ()
    draw_nodes(d, active)
    if src == dst:
        draw_pulse(d, src, abs(math.sin(t * math.pi)), color, label)
    else:
        draw_packet(d, src, dst, t, color, label)
    draw_caption(d, idx, color)
    return img


def card(title, subtitle, bullets, color):
    img, d = new_canvas()
    d.rectangle([0, 0, S(W), S(8)], fill=color)
    text(d, (W / 2, 260), title, font(54, True), TEXT, "mm")
    text(d, (W / 2, 322), subtitle, font(22), MUTED, "mm")
    x = W / 2 - sum(d.textlength(b, font=font(15, True)) / SS + 52 for b in bullets) / 2
    for b in bullets:
        w = d.textlength(b, font=font(15, True)) / SS + 36
        rrect(d, (x, 392, x + w, 428), 18, fill=PANEL, outline=color, width=1.5)
        text(d, (x + w / 2, 410), b, font(15, True), color, "mm")
        x += w + 16
    return img


def main() -> None:
    frames: list[Image.Image] = []
    durations: list[int] = []

    def add(img, ms):
        frames.append(img)
        durations.append(ms)

    add(card("RAG Chatbot", "Chat with your own documents - answers grounded, sources cited",
             ["React + MUI", "FastAPI", "ChromaDB", "Local embeddings", "Groq LLM"], INGEST), 2600)

    last_scene = None
    for i, step in enumerate(STEPS):
        if step[0] != last_scene and last_scene is not None:
            add(card("Now: ask a question", "Retrieve the right chunks, then generate a grounded answer",
                     ["embed", "search", "filter", "generate", "cite"], CHAT), 1800)
        last_scene = step[0]
        n = 1 if step[1] == step[2] else 0
        travel = 8
        for k in range(travel):
            add(frame_step(i, (k + 1) / travel), 55)
        add(frame_step(i, 1.0), 2400)

    add(card("Grounded answers, with sources", "Off-topic questions say \"I don't know\" - the LLM is never called",
             ["no hallucinated citations", "data persists", "runs in Docker"], GOOD), 3200)

    # Quantise to a shared palette-friendly form and save
    out = [f.resize((W, H), Image.LANCZOS).quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
           for f in frames]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out[0].save(OUT, save_all=True, append_images=out[1:], duration=durations, loop=0, optimize=True, disposal=1)
    print(f"{OUT} - {len(out)} frames, {OUT.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
