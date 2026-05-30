import streamlit as st
import random
import string
import json
import time
import os

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="UNO Online",
    page_icon="🃏",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka+One&family=Nunito:wght@400;600;700;800&display=swap');

:root {
    --dark: #1a1a2e; --surface: #16213e; --raised: #0f3460;
    --red: #E8354A; --yellow: #F5C800; --green: #27AE60; --blue: #2980B9;
    --text: #eaeaea; --muted: #888;
}
html, body, .stApp { background: var(--dark) !important; color: var(--text) !important; font-family: 'Nunito', sans-serif !important; }
h1,h2,h3 { font-family: 'Fredoka One', cursive !important; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.2rem 2rem !important; max-width: 1100px; }

/* Buttons */
.stButton > button {
    font-family: 'Nunito', sans-serif !important; font-weight: 800 !important;
    border-radius: 10px !important; border: none !important;
    transition: transform 0.12s, box-shadow 0.12s !important;
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 18px rgba(0,0,0,0.5) !important; }
.stTextInput input {
    background: var(--raised) !important; color: var(--text) !important;
    border: 2px solid #333 !important; border-radius: 10px !important;
    font-family: 'Nunito', sans-serif !important; font-size: 1.05rem !important;
}
.stTextInput label { color: var(--text) !important; font-weight: 700 !important; }

.big-title {
    font-family: 'Fredoka One', cursive; font-size: 3.8rem;
    background: linear-gradient(135deg,#e94560,#f5c800);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    text-align: center; line-height: 1.1; margin-bottom: 4px;
}
.subtitle { text-align:center; color:var(--muted); font-size:1.05rem; margin-bottom:1.5rem; }
.room-code {
    font-family:'Fredoka One',cursive; font-size:3rem; letter-spacing:.25em;
    color:var(--yellow); text-align:center; background:var(--raised);
    border-radius:14px; padding:14px 28px; border:2px solid rgba(245,200,0,.25); margin:1rem 0;
}
.info-box {
    background:var(--surface); border-radius:12px; padding:12px 18px;
    border:1px solid rgba(255,255,255,.07); margin:6px 0;
}
.turn-banner {
    border-radius:12px; padding:12px 18px; text-align:center;
    font-family:'Fredoka One',cursive; font-size:1.5rem; margin:8px 0;
}
.your-turn  { background:linear-gradient(135deg,#27AE60,#1a7a43); color:white; }
.their-turn { background:var(--surface); color:var(--muted); }
.hand-area  { background:rgba(255,255,255,.03); border-radius:14px; padding:14px; border:1px solid rgba(255,255,255,.06); min-height:120px; }
.log-box    { background:rgba(0,0,0,.3); border-radius:8px; padding:10px 14px; font-size:.83rem; color:#aaa; max-height:130px; overflow-y:auto; }

/* UNO cards */
.card {
    display:inline-flex; flex-direction:column; justify-content:center; align-items:center;
    width:68px; height:104px; border-radius:10px; border:3px solid rgba(255,255,255,.15);
    font-family:'Fredoka One',cursive; font-size:1.5rem; color:white; margin:3px;
    vertical-align:bottom; box-shadow:2px 4px 12px rgba(0,0,0,.5); user-select:none;
    position:relative;
}
.card-top    { position:absolute; top:5px; left:7px; font-size:.85rem; }
.card-bottom { position:absolute; bottom:5px; right:7px; font-size:.85rem; transform:rotate(180deg); }
.card-red    { background:linear-gradient(140deg,#E8354A,#b01f33); }
.card-yellow { background:linear-gradient(140deg,#F5C800,#c9a200); }
.card-green  { background:linear-gradient(140deg,#27AE60,#1a7a43); }
.card-blue   { background:linear-gradient(140deg,#2980B9,#1a5f8a); }
.card-wild   { background:linear-gradient(140deg,#2c2c2c,#555); border:3px solid gold; }
.card-back   { background:linear-gradient(140deg,#e94560,#0f3460); border:3px solid gold; }
.card-playable { border:3px solid gold !important; box-shadow:0 0 14px 4px rgba(245,200,0,.55) !important; }
.pile-card   { width:84px; height:126px; font-size:1.8rem; }
.pile-card .card-top { font-size:1rem; }
.pile-card .card-bottom { font-size:1rem; }
.uno-badge { display:inline-block; background:var(--red); color:white; font-family:'Fredoka One',cursive; padding:4px 12px; border-radius:20px; font-size:.9rem; margin-right:6px; vertical-align:middle; }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
COLORS   = ["red", "yellow", "green", "blue"]
EMOJI    = {"red":"🔴","yellow":"🟡","green":"🟢","blue":"🔵","wild":"🌈"}
NUMBERS  = [str(i) for i in range(10)]
SPECIALS = ["Skip","Reverse","Draw2"]

# ── Card helpers ──────────────────────────────────────────────────────────────
def card_symbol(card):
    v = card["value"]
    return {"Skip":"⊘","Reverse":"⇄","Draw2":"+2","Wild":"🌈","Wild4":"🌈+4"}.get(v, v)

def card_html(card, playable=False, pile=False, back=False):
    pile_cls = "pile-card" if pile else ""
    if back:
        return f'<div class="card card-back {pile_cls}"><span>🃏</span></div>'
    color_cls = f"card-{card['color']}"
    play_cls  = "card-playable" if playable else ""
    sym       = card_symbol(card)
    return (f'<div class="card {color_cls} {pile_cls} {play_cls}">'
            f'<span class="card-top">{sym}</span>'
            f'<span>{sym}</span>'
            f'<span class="card-bottom">{sym}</span>'
            f'</div>')

# ── Deck / Game init ──────────────────────────────────────────────────────────
def make_deck():
    deck = []
    for color in COLORS:
        deck.append({"color": color, "value": "0"})
        for val in NUMBERS[1:] + SPECIALS:
            for _ in range(2):
                deck.append({"color": color, "value": val})
    for _ in range(4):
        deck.append({"color": "wild", "value": "Wild"})
        deck.append({"color": "wild", "value": "Wild4"})
    random.shuffle(deck)
    return deck

def card_playable(card, top, chosen_color):
    active = chosen_color if chosen_color else top["color"]
    if card["color"] == "wild":
        return True
    if card["color"] == active:
        return True
    if card["value"] == top["value"]:
        return True
    return False

def replenish_deck(state):
    """Shuffle discard pile (minus top card) back into deck"""
    if len(state["discard"]) <= 1:
        return
    top = state["discard"][-1]
    state["deck"] = state["discard"][:-1]
    random.shuffle(state["deck"])
    state["discard"] = [top]

def draw_n(state, player, n):
    for _ in range(n):
        if not state["deck"]:
            replenish_deck(state)
        if state["deck"]:
            state["hands"][player].append(state["deck"].pop())

def init_game():
    deck = make_deck()
    hand1, hand2 = [], []
    for _ in range(7):
        hand1.append(deck.pop())
        hand2.append(deck.pop())
    # First discard must be a plain number card
    while True:
        top = deck.pop()
        if top["color"] != "wild" and top["value"] in NUMBERS:
            break
        deck.insert(0, top)
    return {
        "deck":          deck,
        "discard":       [top],
        "hands":         {"p1": hand1, "p2": hand2},
        "turn":          "p1",
        "chosen_color":  None,
        "pending_wild":  False,
        "winner":        None,
        "log":           [f"Game started! First card: {top['color']} {top['value']}"],
        "last_updated":  time.time(),
    }

# ── Persistence ───────────────────────────────────────────────────────────────
ROOMS_DIR = "/tmp/uno_rooms"
os.makedirs(ROOMS_DIR, exist_ok=True)

def room_path(code): return os.path.join(ROOMS_DIR, f"{code}.json")

def save_room(code, data):
    with open(room_path(code), "w") as f:
        json.dump(data, f)

def load_room(code):
    p = room_path(code)
    if not os.path.exists(p):
        return None
    try:
        with open(p) as f:
            return json.load(f)
    except:
        return None

def gen_code():
    code = ''.join(random.choices(string.ascii_uppercase, k=4))
    while load_room(code):
        code = ''.join(random.choices(string.ascii_uppercase, k=4))
    return code

# ── Game actions ──────────────────────────────────────────────────────────────
def do_play_card(state, pid, card_idx):
    """Play card at index. Returns (success, message)."""
    hand = state["hands"][pid]
    if card_idx < 0 or card_idx >= len(hand):
        return False, "Invalid card index"
    card = hand[card_idx]
    top  = state["discard"][-1]
    if not card_playable(card, top, state["chosen_color"]):
        return False, "That card can't be played right now"

    # Remove from hand and place on discard
    hand.pop(card_idx)
    state["discard"].append(card)
    state["chosen_color"] = None

    opp = "p2" if pid == "p1" else "p1"
    pname = "P1" if pid == "p1" else "P2"
    state["log"].append(f"{pname} played {card['color']} {card['value']}")
    if len(state["log"]) > 40: state["log"] = state["log"][-40:]

    # Check win
    if len(hand) == 0:
        state["winner"] = pid
        state["log"].append(f"🎉 {'Player 1' if pid=='p1' else 'Player 2'} wins!")
        return True, "win"

    # Wild cards: stay on this player's turn to pick color
    if card["color"] == "wild":
        state["pending_wild"] = True
        state["turn"] = pid
        return True, "pick_color"

    # Apply special effects
    val = card["value"]
    if val == "Draw2":
        draw_n(state, opp, 2)
        state["log"].append(f"{'P1' if opp=='p1' else 'P2'} draws 2!")
        state["turn"] = opp  # skip: it's now opp's turn but they skip (we switch back)
        # In 2-player Draw2 = opponent draws AND loses turn
        state["turn"] = pid  # play again? No — standard UNO: Draw2 skips opponent
        # Actually standard: opponent draws 2 AND is skipped
        state["turn"] = pid  # player gets another turn? Let's do standard: opp is skipped
        state["turn"] = "p2" if pid == "p1" else "p1"  # switch turn to opp
        # Then opp is skipped: switch back
        state["turn"] = pid
    elif val == "Skip":
        state["log"].append(f"{'P1' if opp=='p1' else 'P2'} is skipped!")
        state["turn"] = pid  # play again (skip opponent)
    elif val == "Reverse":
        state["log"].append("Reversed! (acts as Skip in 2-player)")
        state["turn"] = pid  # play again
    else:
        state["turn"] = opp  # normal: switch turns

    return True, "ok"

def do_choose_color(state, pid, color):
    state["chosen_color"] = color
    state["pending_wild"] = False
    opp = "p2" if pid == "p1" else "p1"
    # Apply Wild4 draw effect
    last = state["discard"][-1]
    if last["value"] == "Wild4":
        draw_n(state, opp, 4)
        state["log"].append(f"{'P1' if opp=='p1' else 'P2'} draws 4! Color: {color}")
        state["turn"] = pid  # opponent skipped
    else:
        state["log"].append(f"Color chosen: {color}")
        state["turn"] = opp
    if len(state["log"]) > 40: state["log"] = state["log"][-40:]

def do_draw_card(state, pid):
    draw_n(state, pid, 1)
    opp = "p2" if pid == "p1" else "p1"
    state["log"].append(f"{'P1' if pid=='p1' else 'P2'} drew a card")
    state["turn"] = opp  # drawing ends your turn
    if len(state["log"]) > 40: state["log"] = state["log"][-40:]

# ── Session state helpers ─────────────────────────────────────────────────────
def ss_get(key, default=None):
    return st.session_state.get(key, default)

# ── Screens ───────────────────────────────────────────────────────────────────
def screen_lobby():
    st.markdown('<div class="big-title">🃏 UNO</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">2-Player Online — No account needed</div>', unsafe_allow_html=True)

    left, right = st.columns(2, gap="large")

    with left:
        st.markdown("### ✨ Create a Room")
        name = st.text_input("Your name", key="c_name", placeholder="e.g. Alice")
        if st.button("Create Room", use_container_width=True, type="primary"):
            if not name.strip():
                st.error("Please enter your name")
            else:
                code = gen_code()
                room = {"code": code, "players": {"p1": name.strip(), "p2": None}, "state": None, "phase": "waiting"}
                save_room(code, room)
                st.session_state.room_code   = code
                st.session_state.player_id   = "p1"
                st.session_state.player_name = name.strip()
                st.rerun()

    with right:
        st.markdown("### 🔗 Join a Room")
        name2 = st.text_input("Your name", key="j_name", placeholder="e.g. Bob")
        code_in = st.text_input("4-letter room code", key="j_code", placeholder="ABCD", max_chars=4)
        if st.button("Join Room", use_container_width=True):
            code_in = code_in.strip().upper()
            if not name2.strip():
                st.error("Please enter your name")
            elif len(code_in) != 4:
                st.error("Enter a valid 4-letter code")
            else:
                room = load_room(code_in)
                if not room:
                    st.error("Room not found")
                elif room["players"]["p2"]:
                    st.error("Room is already full")
                else:
                    room["players"]["p2"] = name2.strip()
                    room["phase"] = "starting"
                    save_room(code_in, room)
                    st.session_state.room_code   = code_in
                    st.session_state.player_id   = "p2"
                    st.session_state.player_name = name2.strip()
                    st.rerun()


def screen_waiting():
    """P1 waiting for P2"""
    code = ss_get("room_code")
    room = load_room(code)

    st.markdown('<div class="big-title">🃏 UNO</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Share this code with your friend</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="room-code">{code}</div>', unsafe_allow_html=True)
    st.markdown('<p style="text-align:center;color:#888">Waiting for Player 2 to join…</p>', unsafe_allow_html=True)

    if room and room.get("phase") in ("starting", "playing"):
        if room["phase"] == "starting":
            # P1 kicks off the game
            room["state"] = init_game()
            room["phase"] = "playing"
            save_room(code, room)
        st.rerun()
    else:
        time.sleep(2)
        st.rerun()


def screen_joining():
    """P2 waiting for P1 to init game"""
    code = ss_get("room_code")
    room = load_room(code)

    st.markdown('<div class="big-title">🃏 UNO</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subtitle">Joined room <b>{code}</b> — starting soon…</div>', unsafe_allow_html=True)

    if room and room.get("phase") == "playing":
        st.rerun()
    else:
        time.sleep(2)
        st.rerun()


def screen_game():
    code  = ss_get("room_code")
    pid   = ss_get("player_id")
    opp   = "p2" if pid == "p1" else "p1"

    room  = load_room(code)
    if not room or not room.get("state"):
        st.info("Loading…"); time.sleep(1); st.rerun(); return

    state    = room["state"]
    my_hand  = state["hands"][pid]
    opp_hand = state["hands"][opp]
    top      = state["discard"][-1]
    chosen   = state.get("chosen_color")
    is_mine  = state["turn"] == pid
    pending  = state.get("pending_wild", False)
    winner   = state.get("winner")

    p1n = room["players"]["p1"] or "P1"
    p2n = room["players"]["p2"] or "P2"
    my_name  = p1n if pid == "p1" else p2n
    opp_name = p2n if pid == "p1" else p1n

    # ── Winner ────────────────────────────────────────────────────────────────
    if winner:
        if winner == pid:
            st.markdown('<div class="turn-banner your-turn">🎉 YOU WIN! 🎉</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="turn-banner their-turn">😔 {opp_name} wins this round</div>', unsafe_allow_html=True)
        st.markdown("")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Play Again", use_container_width=True, type="primary"):
                room["state"] = init_game()
                save_room(code, room)
                st.rerun()
        with col2:
            if st.button("🏠 Leave", use_container_width=True):
                st.session_state.room_code  = None
                st.session_state.player_id  = None
                st.rerun()
        return

    # ── Turn banner ───────────────────────────────────────────────────────────
    if is_mine:
        label = "🟢 YOUR TURN"
        if pending:
            label = "🌈 Choose a color"
        st.markdown(f'<div class="turn-banner your-turn">{label}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="turn-banner their-turn">⏳ {opp_name}\'s turn…</div>', unsafe_allow_html=True)

    # ── Status row ────────────────────────────────────────────────────────────
    sc1, sc2, sc3 = st.columns(3)
    active_color = chosen if chosen else top["color"]
    with sc1:
        st.markdown(f'<div class="info-box">🃏 Deck: <b>{len(state["deck"])}</b> cards<br>Room: <b>{code}</b></div>', unsafe_allow_html=True)
    with sc2:
        st.markdown(f'<div class="info-box" style="text-align:center">Active color<br><b style="font-size:1.4rem">{EMOJI.get(active_color,"")} {active_color.upper()}</b></div>', unsafe_allow_html=True)
    with sc3:
        st.markdown(f'<div class="info-box" style="text-align:right">You: <b>{len(my_hand)}</b> · {opp_name}: <b>{len(opp_hand)}</b></div>', unsafe_allow_html=True)

    st.markdown("")

    # ── Opponent hand (face down) ─────────────────────────────────────────────
    uno_badge = '<span class="uno-badge">UNO!</span>' if len(opp_hand) == 1 else ""
    opp_html  = "".join(card_html(None, back=True) for _ in opp_hand[:14])
    if len(opp_hand) > 14:
        opp_html += f'<span style="color:#aaa;vertical-align:middle"> +{len(opp_hand)-14}</span>'
    st.markdown(f"**{opp_name}'s hand** ({len(opp_hand)} cards) {uno_badge}")
    st.markdown(f'<div class="hand-area">{opp_html}</div>', unsafe_allow_html=True)

    st.markdown("")

    # ── Discard pile ─────────────────────────────────────────────────────────
    pile_col, _ = st.columns([1, 4])
    with pile_col:
        st.markdown(f'<div style="text-align:center">{card_html(top, pile=True)}<br><small style="color:#888">Discard</small></div>', unsafe_allow_html=True)

    # ── Wild color picker ─────────────────────────────────────────────────────
    if pending and is_mine:
        st.markdown("### 🌈 Pick a color")
        cc1, cc2, cc3, cc4 = st.columns(4)
        for col_w, (emoji, cname) in zip(
            [cc1, cc2, cc3, cc4],
            [("🔴","red"),("🟡","yellow"),("🟢","green"),("🔵","blue")]
        ):
            with col_w:
                if st.button(f"{emoji} {cname.title()}", use_container_width=True, key=f"clr_{cname}"):
                    do_choose_color(state, pid, cname)
                    state["last_updated"] = time.time()
                    room["state"] = state
                    save_room(code, room)
                    st.rerun()
        # Don't show hand while picking color
        return

    st.markdown("")

    # ── My hand ───────────────────────────────────────────────────────────────
    playable = [i for i, c in enumerate(my_hand) if is_mine and card_playable(c, top, chosen)]

    my_html = "".join(card_html(c, playable=(i in playable)) for i, c in enumerate(my_hand))
    my_uno  = '<span class="uno-badge">UNO!</span> ' if len(my_hand) == 1 else ""
    st.markdown(f"**Your hand** ({len(my_hand)} cards) {my_uno}")
    st.markdown(f'<div class="hand-area">{my_html}</div>', unsafe_allow_html=True)

    st.markdown("")

    # ── Action area (only shown on your turn) ─────────────────────────────────
    if is_mine:
        if playable:
            st.markdown("**▶ Click a card to play it:**")
            # Show buttons for every playable card
            # Use rows of up to 6
            cols_per_row = 6
            rows = [playable[r:r+cols_per_row] for r in range(0, len(playable), cols_per_row)]
            for row in rows:
                btns = st.columns(len(row))
                for btn_col, idx in zip(btns, row):
                    c = my_hand[idx]
                    lbl = f"{EMOJI.get(c['color'],'')} {c['value']}"
                    with btn_col:
                        # Use a stable key: position in hand + card identity
                        btn_key = f"play__{pid}__{idx}__{c['color']}__{c['value']}"
                        if st.button(lbl, key=btn_key, use_container_width=True):
                            ok, msg = do_play_card(state, pid, idx)
                            if ok:
                                state["last_updated"] = time.time()
                                room["state"] = state
                                save_room(code, room)
                                st.rerun()
                            else:
                                st.error(msg)
        else:
            st.markdown("**No playable cards — draw one:**")

        draw_key = f"draw__{pid}__{len(state['deck'])}"
        if st.button("🃏 Draw a Card", key=draw_key, use_container_width=False):
            do_draw_card(state, pid)
            state["last_updated"] = time.time()
            room["state"] = state
            save_room(code, room)
            st.rerun()
    else:
        st.markdown('<p style="color:#888;font-size:.9rem">⏳ Waiting for your turn…</p>', unsafe_allow_html=True)

    # ── Log ───────────────────────────────────────────────────────────────────
    st.markdown("")
    with st.expander("📜 Game log", expanded=False):
        st.markdown(f'<div class="log-box">{"<br>".join(reversed(state["log"][-15:]))}</div>', unsafe_allow_html=True)

    # ── Poll when waiting ─────────────────────────────────────────────────────
    if not is_mine:
        time.sleep(2)
        st.rerun()


# ── Router ────────────────────────────────────────────────────────────────────
def main():
    for key in ("room_code","player_id","player_name"):
        if key not in st.session_state:
            st.session_state[key] = None

    code = ss_get("room_code")
    pid  = ss_get("player_id")

    if not code or not pid:
        screen_lobby()
        with st.sidebar:
            st.markdown("### How to play")
            st.markdown("1. **Create** a room and share the code\n2. Friend **joins** with the code\n3. Match colors or numbers\n4. First to empty hand wins!")
        return

    room = load_room(code)
    if not room:
        st.error("Room not found or expired.")
        if st.button("Back to Lobby"):
            st.session_state.room_code = None
            st.session_state.player_id = None
            st.rerun()
        return

    phase = room.get("phase")

    if phase == "waiting"  and pid == "p1": screen_waiting()
    elif phase in ("waiting","starting") and pid == "p2": screen_joining()
    elif phase == "playing": screen_game()
    else: screen_waiting()

    with st.sidebar:
        st.markdown(f"**Room:** `{code}`")
        st.markdown(f"**You:** {ss_get('player_name')} ({pid.upper()})")
        if st.button("🚪 Leave"):
            st.session_state.room_code  = None
            st.session_state.player_id  = None
            st.rerun()

main()
