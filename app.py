import html
import time

import streamlit as st

from src.rag import answer

st.set_page_config(
    page_title="Course assistant",
    layout="centered",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------------------------
# Helpers that generate repetitive CSS (orbs and bubbles)
# ---------------------------------------------------------------------------
def orb_layers(stops, size, pos):
    """A glossy round gel dot drawn as two background layers (highlight + body)."""
    body = f"radial-gradient(circle closest-side at 50% 50%, {stops}) no-repeat {pos} / {size}px {size}px"
    gloss = (
        "radial-gradient(ellipse 30% 20% at 36% 27%, rgba(255,255,255,.9), rgba(255,255,255,0)) "
        f"no-repeat {pos} / {size}px {size}px"
    )
    return gloss + ", " + body


def bubble_layers(specs):
    """Background layers for floating bubbles: (size px, x %, y %) each."""
    imgs, sizes, poss = [], [], []
    for size, x, y in specs:
        imgs += ["var(--b-hl)", "var(--b-body)"]
        sizes += [f"{size}px {size}px"] * 2
        poss += [f"{x}% {y}%"] * 2
    return (
        f"background-image: {', '.join(imgs)}; "
        f"background-size: {', '.join(sizes)}; "
        f"background-position: {', '.join(poss)};"
    )


# Window title bar: orb icon on the left, three gel controls on the right (decorative)
TITLEBAR_BG = ", ".join(
    [
        orb_layers("#fecaca 0%, #ef4444 55%, #b91c1c 94%, rgba(185,28,28,0) 100%", 13, "right 1rem center"),
        orb_layers("#bbf7d0 0%, #22c55e 55%, #15803d 94%, rgba(21,128,61,0) 100%", 13, "right calc(1rem + 19px) center"),
        orb_layers("#fef9c3 0%, #eab308 55%, #a16207 94%, rgba(161,98,7,0) 100%", 13, "right calc(1rem + 38px) center"),
        orb_layers("#ffffff 0%, #7dd3fc 30%, #0284c7 72%, #0369a1 94%, rgba(3,105,161,0) 100%", 22, "1rem center"),
        "linear-gradient(180deg, rgba(255,255,255,.95) 0%, rgba(224,242,254,.8) 50%, rgba(186,230,253,.6) 100%)",
    ]
)

BUBBLES_BIG = bubble_layers([(220, 6, 14), (130, 92, 24), (90, 76, 68), (300, 8, 86)])
BUBBLES_SMALL = bubble_layers([(60, 30, 8), (110, 97, 56), (40, 52, 94), (170, 64, 40)])

# ---------------------------------------------------------------------------
# Style: Frutiger Aero (frutiger-js). Window frame, glass, gel buttons, orbs,
# taskbar chat bar, drifting bubbles. Font: Pixelify Sans (kept).
# ---------------------------------------------------------------------------
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Tifinagh&family=Pixelify+Sans:wght@400..700&display=swap');

:root {
  color-scheme: light;

  --sky-100: #e0f2fe;
  --sky-200: #bae6fd;
  --sky-300: #7dd3fc;
  --sky-400: #38bdf8;
  --sky-500: #0ea5e9;
  --sky-600: #0284c7;
  --sky-700: #0369a1;
  --sky-950: #082f49;
  --water-300: #5eead4;
  --water-600: #0d9488;
  --berry-400: #fb7185;
  --berry-600: #e11d48;
  --berry-700: #be123c;

  --text: #0c2d48;
  --muted: #1e4976;
  --border: rgba(186, 230, 253, 0.9);

  --glass: linear-gradient(135deg, rgba(255, 255, 255, 0.88) 0%, rgba(224, 242, 254, 0.65) 100%);
  --glass-shadow:
    inset 0 1.5px 1px 0 rgba(255, 255, 255, 0.95),
    inset 0 -1px 1px 0 rgba(14, 165, 233, 0.15),
    0 12px 36px rgba(14, 165, 233, 0.15);
  --glow: 0 8px 24px -4px rgba(14, 165, 233, 0.35), 0 2px 6px rgba(14, 165, 233, 0.15);
  --orb: radial-gradient(circle at 35% 30%, #ffffff 0%, #38bdf8 30%, #0284c7 70%, #0369a1 100%);
  --orb-shadow:
    0 0 10px rgba(2, 132, 199, 0.4), 0 2px 6px rgba(0, 0, 0, 0.2),
    inset 0 2px 3px rgba(255, 255, 255, 0.9), inset 0 -2px 3px rgba(3, 105, 161, 0.6);

  /* bubble = specular highlight + glassy body with a bright rim, clipped to a circle */
  --b-hl: radial-gradient(ellipse 24% 18% at 34% 26%, rgba(255, 255, 255, 0.95) 0%, rgba(255, 255, 255, 0) 100%);
  --b-body: radial-gradient(ellipse 50% 50% at 50% 50%,
    rgba(224, 242, 254, 0.06) 0%, rgba(186, 230, 253, 0.16) 62%,
    rgba(255, 255, 255, 0.55) 90%, rgba(125, 211, 252, 0.35) 95%, rgba(255, 255, 255, 0) 100%);
}

html, body, [class*="st-"], .stMarkdown, p, li, label, input, textarea, button {
  font-family: 'Pixelify Sans', 'Noto Sans Tifinagh', system-ui, sans-serif !important;
}
h1, h2, h3, h4 {
  font-family: 'Pixelify Sans', 'Noto Sans Tifinagh', system-ui, sans-serif !important;
  letter-spacing: 0;
}

/* ---- Text colors (explicit, so they stay dark in any browser mode) ---- */
.stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stMarkdownContainer"], [data-testid="stSpinner"] { color: var(--text); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--muted); }

/* ---- Wallpaper: daylight sky into grass, with two layers of drifting bubbles ---- */
.stApp {
  isolation: isolate;
  background:
    radial-gradient(ellipse at 50% 0%, rgba(255, 255, 255, 0.85) 0%, rgba(224, 242, 254, 0.35) 40%, transparent 70%),
    radial-gradient(circle at 20% 80%, rgba(134, 239, 172, 0.4) 0%, transparent 50%),
    radial-gradient(circle at 80% 85%, rgba(56, 189, 248, 0.45) 0%, transparent 60%),
    linear-gradient(180deg, #0284c7 0%, #38bdf8 30%, #7dd3fc 60%, #bae6fd 85%, #dcfce7 100%);
  background-attachment: fixed;
}
.stApp::before, .stApp::after {
  content: "";
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  background-repeat: no-repeat;
}
.stApp::before { /*BUBBLES_BIG*/ animation: float 14s ease-in-out infinite; }
.stApp::after { /*BUBBLES_SMALL*/ animation: float 19s ease-in-out -6s infinite; }
@keyframes float {
  0%, 100% { transform: translate3d(0, 0, 0); }
  50% { transform: translate3d(0, -14px, 0); }
}

/* ---- Header: keep the sidebar button, hide only the deploy and menu buttons ---- */
footer, #MainMenu,
[data-testid="stToolbarActions"],
[data-testid="stMainMenu"],
[data-testid="stAppDeployButton"],
[data-testid="stDecoration"] { display: none !important; }
[data-testid="stHeader"] { background: transparent; }

::selection { background: var(--sky-500); color: #fff; }

/* ---- Aero scrollbars ---- */
* { scrollbar-width: thin; scrollbar-color: rgba(56, 189, 248, 0.7) rgba(224, 242, 254, 0.4); }
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: rgba(224, 242, 254, 0.4); border-radius: 9999px; box-shadow: inset 0 1px 2px rgba(12, 74, 110, 0.08); }
::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, #7dd3fc 0%, #38bdf8 50%, #0284c7 100%);
  border-radius: 9999px;
  border: 1.5px solid rgba(255, 255, 255, 0.9);
  box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.9), 0 1px 3px rgba(2, 132, 199, 0.35);
}

/* ---- The whole page is one Aero window: title bar + glass body ---- */
[data-testid="stMainBlockContainer"] {
  max-width: 800px !important;
  margin: 2.2rem auto 7.5rem !important;
  padding: 0 1.4rem 1.4rem !important;
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(24px) saturate(190%);
  -webkit-backdrop-filter: blur(24px) saturate(190%);
  border: 1px solid rgba(255, 255, 255, 0.95);
  border-radius: 18px;
  box-shadow: inset 0 1px 1px #ffffff, 0 12px 36px rgba(2, 132, 199, 0.2), 0 1px 3px rgba(0, 0, 0, 0.05);
  overflow: hidden;
}
[data-testid="stMainBlockContainer"]::before {
  content: "Ask the course";
  display: block;
  margin: 0 -1.4rem 1.1rem;
  padding: 0.7rem 1rem 0.7rem 3.1rem;
  font-weight: 700;
  font-size: 1rem;
  color: var(--sky-950);
  border-bottom: 1px solid rgba(186, 230, 253, 0.8);
  box-shadow: inset 0 1px 0 #ffffff;
  background: /*TITLEBAR_BG*/;
}
.sub { margin: 0 0 0.9rem; color: var(--muted); }

/* ---- Sidebar (frosted glass) ---- */
[data-testid="stSidebar"] {
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-right: 1px solid rgba(186, 230, 253, 0.7);
  box-shadow: inset -1px 0 0 rgba(255, 255, 255, 0.8), 4px 0 16px rgba(12, 74, 110, 0.06);
}
[data-testid="stSidebar"] hr { border-color: rgba(186, 230, 253, 0.9); }
[data-testid="stSidebar"] h3::before {
  content: "";
  display: inline-block;
  width: 20px; height: 20px;
  margin-right: 0.55rem;
  vertical-align: -4px;
  border-radius: 50%;
  background: var(--orb);
  border: 1.5px solid rgba(255, 255, 255, 0.95);
  box-shadow: var(--orb-shadow);
}

/* Sidebar open and close buttons as gel orbs */
[data-testid="stExpandSidebarButton"],
button[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapseButton"] button {
  background: var(--orb);
  border: 2px solid rgba(255, 255, 255, 0.95);
  border-radius: 50%;
  box-shadow: var(--orb-shadow);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
[data-testid="stExpandSidebarButton"]:hover,
[data-testid="stSidebarCollapseButton"] button:hover { transform: scale(1.08); }
[data-testid="stExpandSidebarButton"] *,
[data-testid="stSidebarCollapseButton"] * { color: #ffffff !important; fill: #ffffff !important; }

/* ---- Gel buttons: gloss body plus a specular dome on top ---- */
.stButton > button {
  position: relative;
  overflow: hidden;
  background: linear-gradient(180deg, #ffffff 0%, var(--sky-100) 55%, var(--sky-200) 100%);
  border: 1px solid var(--sky-300);
  border-radius: 9999px;
  box-shadow: inset 0 1px 0 #ffffff, inset 0 -1px 0 rgba(2, 132, 199, 0.25), 0 2px 6px rgba(2, 132, 199, 0.2);
  text-align: left;
  justify-content: flex-start;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}
.stButton > button::before {
  content: "";
  position: absolute;
  top: 1px; left: 4px; right: 4px;
  height: 48%;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.75) 0%, rgba(255, 255, 255, 0.3) 60%, rgba(255, 255, 255, 0) 100%);
  border-radius: 9999px 9999px 100% 100%;
  pointer-events: none;
}
.stButton > button p, .stButton > button div { position: relative; z-index: 1; color: var(--text); }
.stButton > button:hover {
  background: linear-gradient(180deg, #ffffff 0%, #f0f9ff 50%, var(--sky-200) 100%);
  border-color: var(--sky-500);
  box-shadow: inset 0 1px 0 #ffffff, var(--glow);
  transform: translateY(-1px);
}
.stButton > button:active { transform: translateY(1px); box-shadow: inset 0 2px 4px rgba(2, 132, 199, 0.3); }
.stButton > button:focus-visible { outline: 3px solid rgba(14, 165, 233, 0.5); outline-offset: 2px; }

.st-key-clear button {
  background: linear-gradient(180deg, var(--berry-400) 0%, var(--berry-600) 60%, var(--berry-700) 100%);
  border-color: var(--berry-600);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.8), 0 2px 6px rgba(225, 29, 72, 0.4);
}
.st-key-clear button p, .st-key-clear button div { color: #ffffff; text-shadow: 0 1px 1px rgba(0, 0, 0, 0.3); }
.st-key-clear button:hover { background: linear-gradient(180deg, #fda4af 0%, #f43f5e 60%, var(--berry-600) 100%); border-color: var(--berry-600); }

/* ---- Chat messages: glass panels with a specular gloss cap ---- */
[data-testid="stChatMessage"] {
  position: relative;
  overflow: hidden;
  background: var(--glass);
  backdrop-filter: blur(20px) saturate(190%);
  -webkit-backdrop-filter: blur(20px) saturate(190%);
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: 18px;
  box-shadow: var(--glass-shadow);
  padding: 1rem 1.15rem;
  margin-bottom: 0.9rem;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}
[data-testid="stChatMessage"]::before {
  content: "";
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 42%;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.55) 0%, rgba(255, 255, 255, 0) 100%);
  border-radius: inherit;
  border-bottom-left-radius: 40% 14px;
  border-bottom-right-radius: 40% 14px;
  pointer-events: none;
}
[data-testid="stChatMessage"] > * { position: relative; z-index: 1; }
[data-testid="stChatMessage"]:hover { transform: translateY(-1px); box-shadow: inset 0 1.5px 1px rgba(255, 255, 255, 0.95), var(--glow); }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
  background: linear-gradient(180deg, var(--sky-100) 0%, var(--sky-200) 100%);
  border: 1px solid rgba(56, 189, 248, 0.55);
  box-shadow: inset 0 1px 0 #ffffff, 0 6px 18px rgba(2, 132, 199, 0.15);
}
[data-testid^="stChatMessageAvatar"] {
  color: #ffffff;
  border: 1.5px solid rgba(255, 255, 255, 0.95);
  box-shadow: inset 0 2px 3px #ffffff, 0 3px 10px rgba(2, 132, 199, 0.35);
}
[data-testid="stChatMessageAvatarAssistant"] { background: radial-gradient(circle at 35% 28%, #ccfbf1 0%, var(--water-300) 35%, var(--water-600) 100%); }
[data-testid="stChatMessageAvatarUser"] { background: radial-gradient(circle at 35% 28%, #e0f2fe 0%, var(--sky-400) 40%, var(--sky-700) 100%); }
.stMarkdown p, .stMarkdown li { unicode-bidi: plaintext; text-align: start; line-height: 1.6; }

/* ---- Chat bar = Aero taskbar with a start orb ---- */
[data-testid="stBottom"] { background: transparent; }
[data-testid="stBottom"] > div { background: transparent; }
[data-testid="stBottomBlockContainer"] {
  position: relative;
  max-width: none !important;
  width: 100%;
  padding: 0.65rem 1.4rem 0.65rem 4.6rem !important;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.75) 0%, rgba(224, 242, 254, 0.6) 35%, rgba(186, 230, 253, 0.5) 70%, rgba(125, 211, 252, 0.65) 100%);
  backdrop-filter: blur(16px) saturate(170%);
  -webkit-backdrop-filter: blur(16px) saturate(170%);
  border-top: 1px solid rgba(255, 255, 255, 0.95);
  box-shadow: 0 -4px 20px rgba(2, 132, 199, 0.15), inset 0 1px 1px rgba(255, 255, 255, 0.9), inset 0 -1px 2px rgba(2, 132, 199, 0.1);
}
[data-testid="stBottomBlockContainer"]::before {
  content: "";
  position: absolute;
  left: 0.9rem; top: 50%;
  width: 38px; height: 38px;
  transform: translateY(-50%);
  border-radius: 50%;
  background: var(--orb);
  border: 2px solid rgba(255, 255, 255, 0.95);
  box-shadow: var(--orb-shadow);
  pointer-events: none;
}
[data-testid="stBottomBlockContainer"]::after {
  content: "";
  position: absolute;
  left: calc(0.9rem + 9px); top: calc(50% - 15px);
  width: 20px; height: 13px;
  border-radius: 50%;
  background: radial-gradient(ellipse at 50% 30%, rgba(255, 255, 255, 0.95), rgba(255, 255, 255, 0));
  pointer-events: none;
}
[data-testid="stChatInput"] {
  max-width: 780px;
  margin: 0 auto;
  background: rgba(255, 255, 255, 0.88);
  border: 1px solid var(--border);
  border-radius: 14px;
  box-shadow: inset 0 1px 2px rgba(12, 74, 110, 0.08), inset 0 0 0 1px rgba(255, 255, 255, 0.8);
  transition: all 0.2s ease;
}
[data-testid="stChatInput"]:focus-within {
  background: #ffffff;
  border-color: var(--sky-500);
  box-shadow: inset 0 1px 2px rgba(12, 74, 110, 0.05), 0 0 0 3px rgba(14, 165, 233, 0.25);
}
[data-testid="stChatInput"] textarea { color: var(--text); background: transparent; }
[data-testid="stChatInput"] textarea::placeholder { color: var(--muted); opacity: 0.7; }
[data-testid="stChatInputSubmitButton"] {
  background: linear-gradient(180deg, var(--sky-400) 0%, var(--sky-600) 60%, var(--sky-700) 100%);
  border: 1px solid var(--sky-600);
  border-radius: 9999px;
  color: #ffffff;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.8), 0 2px 6px rgba(2, 132, 199, 0.4);
}
[data-testid="stChatInputSubmitButton"]:hover { background: linear-gradient(180deg, var(--sky-300) 0%, var(--sky-500) 60%, var(--sky-600) 100%); }

/* ---- Expander ---- */
[data-testid="stExpander"] {
  background: rgba(255, 255, 255, 0.55);
  border: 1px solid var(--border);
  border-radius: 14px;
  box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.9);
}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span { color: var(--text); }

/* ---- Source cards ---- */
.src {
  border: 1px solid var(--border);
  background: rgba(255, 255, 255, 0.82);
  border-radius: 12px;
  box-shadow: inset 0 1px 0 #ffffff, 0 2px 8px rgba(12, 74, 110, 0.06);
  padding: 0.8rem 0.95rem;
  margin: 0.55rem 0;
  transition: border-color 0.2s, box-shadow 0.25s;
}
.src:hover { border-color: var(--sky-400); box-shadow: inset 0 1px 0 #ffffff, var(--glow); }
.src-head { display: flex; justify-content: space-between; align-items: center; gap: 1rem; font-size: 0.9rem; color: var(--text); font-weight: 600; }
.src-head span {
  flex-shrink: 0;
  padding: 1px 11px;
  font-size: 0.78rem;
  font-weight: 500;
  color: #075985;
  background: linear-gradient(180deg, #ffffff 0%, var(--sky-100) 100%);
  border: 1px solid var(--sky-300);
  border-radius: 9999px;
  box-shadow: inset 0 1px 0 #ffffff;
}
.bar { height: 8px; margin: 0.6rem 0 0.15rem; background: rgba(224, 242, 254, 0.9); border-radius: 9999px; box-shadow: inset 0 1px 2px rgba(12, 74, 110, 0.15); overflow: hidden; }
.bar i {
  display: block; height: 100%; border-radius: 9999px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.55) 0%, rgba(255, 255, 255, 0) 55%), linear-gradient(90deg, var(--water-300), var(--sky-500));
}
.src p { margin: 0.55rem 0 0; font-size: 0.88rem; color: var(--muted); line-height: 1.55; }

/* ---- Empty state ---- */
.intro {
  position: relative;
  overflow: hidden;
  padding: 1.1rem 1.3rem;
  background: var(--glass);
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: 18px;
  box-shadow: var(--glass-shadow);
  color: var(--muted);
  line-height: 1.6;
}
.intro::before {
  content: "";
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 45%;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.55) 0%, rgba(255, 255, 255, 0) 100%);
  pointer-events: none;
}

@media (prefers-reduced-motion: reduce) {
  .stApp::before, .stApp::after { animation: none; }
  * { transition: none !important; }
}
"""
CSS = (
    CSS.replace("/*BUBBLES_BIG*/", BUBBLES_BIG)
    .replace("/*BUBBLES_SMALL*/", BUBBLES_SMALL)
    .replace("/*TITLEBAR_BG*/", TITLEBAR_BG)
)
st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def stream_words(text):
    """Typing effect: the answer appears word by word."""
    for word in text.split(" "):
        yield word + " "
        time.sleep(0.015)


def render_sources(chunks):
    if not chunks:
        return
    with st.expander(f"Sources ({len(chunks)})"):
        cards = []
        for c in chunks:
            match = max(0.0, min(1.0, 1.0 - float(c["distance"])))
            excerpt = html.escape(c["text"][:300]) + ("..." if len(c["text"]) > 300 else "")
            cards.append(
                f'<div class="src">'
                f'<div class="src-head">{html.escape(str(c["source"]))}<span>page {c["page"]}</span></div>'
                f'<div class="bar"><i style="width:{match * 100:.0f}%"></i></div>'
                f'<p dir="auto">{excerpt}</p>'
                f"</div>"
            )
        st.markdown("".join(cards), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state["messages"] = []

with st.sidebar:
    st.markdown("### Course assistant")
    st.caption("Answers come only from the course documents, with the pages they were found on.")

    st.markdown("#### Try a question")
    # Replace these with questions taken from your own documents
    examples = [
        "What is virtualization?",
        "C'est quoi un hyperviseur ?",
        "What are the advantages of virtualization?",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True, key=f"ex_{ex}"):
            st.session_state["pending"] = ex

    st.divider()
    if st.button("Clear conversation", use_container_width=True, key="clear"):
        st.session_state["messages"] = []
        st.rerun()

# ---------------------------------------------------------------------------
# Main (the "Ask the course" title bar is drawn by the CSS above)
# ---------------------------------------------------------------------------
st.markdown('<p class="sub">Course documents, answered with sources.</p>', unsafe_allow_html=True)

if not st.session_state["messages"]:
    st.markdown(
        '<div class="intro">Each answer lists the file and page it came from. '
        "If the documents do not contain the answer, the assistant says so.</div>",
        unsafe_allow_html=True,
    )

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        render_sources(msg.get("chunks"))

question = st.chat_input("Ask a question about the documents")
if "pending" in st.session_state:
    question = st.session_state.pop("pending")

if question:
    st.session_state["messages"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching the documents"):
            text, chunks = answer(question)
        st.write_stream(stream_words(text))
        render_sources(chunks)

    st.session_state["messages"].append({"role": "assistant", "content": text, "chunks": chunks})