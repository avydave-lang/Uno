import streamlit as st
import random
import string
import json
import time
from datetime import datetime

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="UNO Online",
    page_icon="🃏",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Styling ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka+One&family=Nunito:wght@400;600;700;800&display=swap');

:root {
    --red: #E8354A;
    --yellow: #F5C800;
    --green: #2ECC71;
    --blue: #3498DB;
    --dark: #1a1a2e;
    --card-bg: #16213e;
    --surface: #0f3460;
    --text: #eaeaea;
    --accent: #e94560;
}

html, body, .stApp {
    background: var(--dark) !important;
    color: var(--text) !important;
    font-family: 'Nunito', sans-serif !important;
}

h1, h2, h3 { font-family: 'Fredoka One', cursive !important; }

/* Hide streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1rem 2rem !important; max-width: 1100px; }

/* Buttons */
.stButton > button {
    font-family: 'Nunito', sans-serif !important;
    font-weight: 800 !important;
    border-radius: 12px !important;
    border: none !important;
    transition: all 0.15s ease !important;
    cursor: pointer !important;
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(0,0,0,0.4) !important; }
.stButton > button:active { transform: translateY(0px); }

/* Text input */
.stTextInput input {
    background: var(--surface) !important;
    color: var(--text) !important;
    border: 2px solid #333 !important;
    border-radius: 10px !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 1.1rem !important;
}
.stTextInput label { color: var(--text) !important; font-family: 'Nunito', sans-serif !important; }

/* Cards */
.card {
    display: inline-block;
    width: 72px;
    height: 108px;
    border-radius: 10px;
    border: 3px solid rgba(255,255,255,0.15);
    font-family: 'Fredoka One', cursive;
    font-size: 1.1rem;
    color: white;
    text-align: center;
    line-height: 1;
    cursor: pointer;
    transition: transform 0.15s, box-shadow 0.15s;
    position: relative;
    margin: 4px;
    vertical-align: bottom;
    box-shadow: 2px 4px 12px rgba(0,0,0,0.5);
    user-select: none;
}
.card:hover { transform: translateY(-12px) scale(1.08); box-shadow: 0 16px 30px rgba(0,0,0,0.6); }
.card .top { position: absolute; top: 6px; left: 8px; font-size: 1rem; }
.card .center { position: absolute; top: 50%; left: 50%; transform: translate(-50%,-50%); font-size: 1.6rem; }
.card .bottom { position: absolute; bottom: 6px; right: 8px; font-size: 1rem; transform: rotate(180deg); }
.card-red    { background: linear-gradient(135deg, #E8354A, #c0182c); }
.card-yellow { background: linear-gradient(135deg, #F5C800, #d4a800); }
.card-green  { background: linear-gradient(135deg, #2ECC71, #1aab57); }
.card-blue   { background: linear-gradient(135deg, #3498DB, #1a7abf); }
.card-wild   { background: linear-gradient(135deg, #1a1a1a, #444); border: 3px solid gold; }
.card-back   { background: linear-gradient(135deg, #e94560, #0f3460); border: 3px solid gold; cursor: pointer; }
.card-back .center { font-size: 2rem; }

/* Pile top card - bigger */
.card-pile {
    width: 90px;
    height: 135px;
    font-size: 1.3rem;
    border: 4px solid rgba(255,255,255,0.3);
}
.card-pile .top { font-size: 1.2rem; }
.card-pile .center { font-size: 2rem; }

.card-playable { border: 3px solid gold !important; box-shadow: 0 0 15px 3px rgba(245,200,0,0.5) !important; }

/* Status / info areas */
.game-info {
    background: var(--surface);
    border-radius: 14px;
    padding: 14px 20px;
    margin: 8px 0;
    border: 1px solid rgba(255,255,255,0.08);
}
.player-tag {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-weight: 800;
    font-size: 0.95rem;
}
.tag-red    { background: var(--red);    color: white; }
.tag-yellow { background: var(--yellow); color: #111;  }
.tag-green  { background: var(--green);  color: white; }
.tag-blue   { background: var(--blue);   color: white; }
.tag-wild   { background: #444; color: gold; border: 1px solid gold; }

.big-title {
    font-family: 'Fredoka One', cursive;
    font-size: 4rem;
    background: linear-gradient(135deg, #e94560, #f5c800);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    line-height: 1;
    margin-bottom: 0;
}
.subtitle {
    text-align: center;
    color: #888;
    font-size: 1.1rem;
    margin-top: 4px;
    margin-bottom: 2rem;
}

.room-code {
    font-family: 'Fredoka One', cursive;
    font-size: 3.5rem;
    letter-spacing: 0.2em;
    color: var(--yellow);
    text-align: center;
    background: var(--surface);
    border-radius: 16px;
    padding: 16px 32px;
    border: 2px solid rgba(245,200,0,0.3);
    margin: 1rem 0;
}

.log-box {
    background: rgba(0,0,0,0.3);
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 0.85rem;
    color: #aaa;
    max-height: 140px;
    overflow-y: auto;
    border: 1px solid rgba(255,255,255,0.06);
}

.alert-box {
    background: linear-gradient(135deg, #e94560, #c0182c);
    border-radius: 12px;
    padding: 12px 20px;
    font-weight: 800;
    font-size: 1.1rem;
    text-align: center;
    margin: 8px 0;
    animation: pulse 1s infinite alternate;
}
@keyframes pulse { from { opacity: 0.85; } to { opacity: 1; } }

.hand-area {
    background: rgba(255,255,255,0.03);
    border-radius: 14px;
    padding: 16px;
    border: 1px solid rgba(255,255,255,0.07);
    min-height: 140px;
}

.color-btn {
    display: inline-block;
    width: 60px;
    height: 60px;
    border-radius: 50%;
    cursor: pointer;
    border: 3px solid rgba(255,255,255,0.2);
    margin: 6px;
    transition: transform 0.15s, box-shadow 0.15s;
}
.color-btn:hover { transform: scale(1.2); box-shadow: 0 0 20px rgba(255,255,255,0.3); }

div[data-testid="column"] { gap: 0 !important; }

/* Selectbox */
.stSelectbox select, [data-baseweb="select"] {
    background: var(--surface) !important;
    color: var(--text) !important;
}
</style>
""", unsafe_allow_html=True)

# ── Game Logic ────────────────────────────────────────────────────────────────

COLORS = ["red", "yellow", "green", "blue"]
COLOR_EMOJI = {"red": "🔴", "yellow": "🟡", "green": "🟢", "blue": "🔵", "wild": "🌈"}
NUMBERS = [str(i) for i in range(0, 10)]
SPECIALS = ["Skip", "Reverse", "Draw2"]
WILDS = ["Wild", "Wild4"]

def card_label(card):
    c, v = card["color"], card["value"]
    if v == "Wild":    return "🌈"
    if v == "Wild4":   return "🌈+4"
    if v == "Skip":    return "⊘"
    if v == "Reverse": return "⇄"
    if v == "Draw2":   return "+2"
    return v

def card_display_value(card):
    return card_label(card)

def make_deck():
    deck = []
    for color in COLORS:
        deck.append({"color": color, "value": "0"})
        for val in NUMBERS[1:] + SPECIALS:
            deck.append({"color": color, "value": val})
            deck.append({"color": color, "value": val})
    for _ in range(4):
        deck.append({"color": "wild", "value": "Wild"})
        deck.append({"color": "wild", "value": "Wild4"})
    random.shuffle(deck)
    return deck

def card_playable(card, top, chosen_color):
    active_color = chosen_color if chosen_color else top["color"]
    if card["color"] == "wild":
        return True
    if card["color"] == active_color:
        return True
    if card["value"] == top["value"]:
        return True
    return False

def init_game():
    deck = make_deck()
    hand1, hand2 = [], []
    for _ in range(7):
        hand1.append(deck.pop())
        hand2.append(deck.pop())
    # Ensure first discard is a number card
    while True:
        top = deck.pop()
        if top["color"] != "wild" and top["value"] in NUMBERS:
            break
        deck.insert(0, top)
    return {
        "deck": deck,
        "discard": [top],
        "hands": {"p1": hand1, "p2": hand2},
        "turn": "p1",
        "chosen_color": None,
        "pending_wild": False,
        "winner": None,
        "log": [f"Game started! First card: {top['color']} {top['value']}"],
        "draw_stack": 0,
        "must_draw": False,
        "last_updated": time.time(),
        "uno_called": {"p1": False, "p2": False},
    }

def add_log(state, msg):
    state["log"].append(msg)
    if len(state["log"]) > 30:
        state["log"] = state["log"][-30:]

def apply_card_effect(state, card, player):
    opponent = "p2" if player == "p1" else "p1"
    val = card["value"]
    if val == "Skip":
        add_log(state, f"{'Player 1' if opponent=='p1' else 'Player 2'} is skipped!")
    elif val == "Reverse":
        add_log(state, "Direction reversed! (in 2-player, acts as Skip)")
    elif val == "Draw2":
        for _ in range(2):
            if state["deck"]:
                state["hands"][opponent].append(state["deck"].pop())
            else:
                state["deck"] = state["discard"][:-1]
                random.shuffle(state["deck"])
                state["hands"][opponent].append(state["deck"].pop())
        add_log(state, f"{'Player 1' if opponent=='p1' else 'Player 2'} draws 2 cards!")
    elif val == "Wild4":
        for _ in range(4):
            if state["deck"]:
                state["hands"][opponent].append(state["deck"].pop())
            else:
                state["deck"] = state["discard"][:-1]
                random.shuffle(state["deck"])
                state["hands"][opponent].append(state["deck"].pop())
        add_log(state, f"{'Player 1' if opponent=='p1' else 'Player 2'} draws 4 cards!")

def play_card(state, player, card_idx):
    hand = state["hands"][player]
    card = hand[card_idx]
    top = state["discard"][-1]
    chosen = state["chosen_color"]
    if not card_playable(card, top, chosen):
        return False, "Can't play that card!"
    hand.pop(card_idx)
    state["discard"].append(card)
    state["chosen_color"] = None
    state["uno_called"][player] = False

    add_log(state, f"{'P1' if player=='p1' else 'P2'} played {card['color']} {card['value']}")

    if len(hand) == 0:
        state["winner"] = player
        add_log(state, f"🎉 {'Player 1' if player=='p1' else 'Player 2'} wins!")
        return True, "win"

    if card["color"] == "wild":
        state["pending_wild"] = True
        state["turn"] = player  # keep turn to pick color
        return True, "pick_color"

    apply_card_effect(state, card, player)

    # In 2-player: Skip and Reverse = skip opponent
    if card["value"] in ("Skip", "Reverse"):
        state["turn"] = player  # play again
    else:
        state["turn"] = "p2" if player == "p1" else "p1"

    return True, "ok"

def draw_card(state, player):
    if not state["deck"]:
        state["deck"] = state["discard"][:-1]
        random.shuffle(state["deck"])
    card = state["deck"].pop()
    state["hands"][player].append(card)
    add_log(state, f"{'P1' if player=='p1' else 'P2'} drew a card")
    state["turn"] = "p2" if player == "p1" else "p1"
    return card

# ── Persistence (file-based for Streamlit Cloud) ──────────────────────────────
import os, hashlib

ROOMS_DIR = "/tmp/uno_rooms"
os.makedirs(ROOMS_DIR, exist_ok=True)

def room_path(code):
    return os.path.join(ROOMS_DIR, f"{code}.json")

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

def gen_room_code():
    return ''.join(random.choices(string.ascii_uppercase, k=4))

# ── Card HTML ─────────────────────────────────────────────────────────────────

def card_html(card, playable=False, pile=False, back=False):
    if back:
        size = "card-pile" if pile else ""
        return f'<div class="card card-back {size}"><span class="center">🃏</span></div>'
    color_cls = f"card-{card['color']}"
    pile_cls = "card-pile" if pile else ""
    play_cls = "card-playable" if playable else ""
    lbl = card_label(card)
    return f'''<div class="card {color_cls} {pile_cls} {play_cls}">
        <span class="top">{lbl}</span>
        <span class="center">{lbl}</span>
        <span class="bottom">{lbl}</span>
    </div>'''

# ── Main App ──────────────────────────────────────────────────────────────────

def render_lobby():
    st.markdown('<div class="big-title">🃏 UNO</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">2-Player Online • No account needed</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("### 🎮 Create a Room")
        st.markdown("Start a new game and share the code with your friend.")
        name1 = st.text_input("Your name", key="create_name", placeholder="Player 1")
        if st.button("✨ Create Room", use_container_width=True):
            if not name1.strip():
                st.error("Enter your name first!")
            else:
                code = gen_room_code()
                while load_room(code):
                    code = gen_room_code()
                room = {
                    "code": code,
                    "players": {"p1": name1.strip(), "p2": None},
                    "state": None,
                    "phase": "waiting",
                    "created": time.time(),
                }
                save_room(code, room)
                st.session_state.room_code = code
                st.session_state.player_id = "p1"
                st.session_state.player_name = name1.strip()
                st.rerun()

    with col2:
        st.markdown("### 🔗 Join a Room")
        st.markdown("Enter the 4-letter code your friend shared.")
        name2 = st.text_input("Your name", key="join_name", placeholder="Player 2")
        join_code = st.text_input("Room code", key="join_code_input", placeholder="ABCD", max_chars=4)
        if st.button("🚀 Join Room", use_container_width=True):
            code = join_code.strip().upper()
            if not name2.strip():
                st.error("Enter your name first!")
            elif len(code) != 4:
                st.error("Room code must be 4 letters.")
            else:
                room = load_room(code)
                if not room:
                    st.error("Room not found. Check the code!")
                elif room["players"]["p2"]:
                    st.error("Room is full!")
                else:
                    room["players"]["p2"] = name2.strip()
                    room["phase"] = "ready"
                    save_room(code, room)
                    st.session_state.room_code = code
                    st.session_state.player_id = "p2"
                    st.session_state.player_name = name2.strip()
                    st.rerun()


def render_waiting():
    code = st.session_state.room_code
    room = load_room(code)
    st.markdown('<div class="big-title">🃏 UNO</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subtitle">Waiting for Player 2 to join...</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="room-code">{code}</div>', unsafe_allow_html=True)
    st.markdown('<p style="text-align:center;color:#888;">Share this code with your friend</p>', unsafe_allow_html=True)

    if room and room["phase"] == "ready" and room["players"]["p2"]:
        st.success(f"✅ {room['players']['p2']} joined! Starting game...")
        # P1 initializes game state
        game_state = init_game()
        room["state"] = game_state
        room["phase"] = "playing"
        save_room(code, room)
        st.rerun()
    else:
        time.sleep(2)
        st.rerun()


def render_ready():
    """P2 waits for P1 to start"""
    code = st.session_state.room_code
    room = load_room(code)
    pid = st.session_state.player_id

    if not room:
        st.error("Room not found!")
        return

    st.markdown('<div class="big-title">🃏 UNO</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subtitle">Both players connected! Starting soon...</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="room-code">{code}</div>', unsafe_allow_html=True)

    p1 = room["players"]["p1"] or "Player 1"
    p2 = room["players"]["p2"] or "Player 2"
    st.markdown(f'<p style="text-align:center">🎮 {p1} vs {p2}</p>', unsafe_allow_html=True)

    if room["phase"] == "playing":
        st.rerun()
    else:
        time.sleep(2)
        st.rerun()


def render_game():
    code = st.session_state.room_code
    pid = st.session_state.player_id
    pname = st.session_state.player_name
    opp = "p2" if pid == "p1" else "p1"

    room = load_room(code)
    if not room or not room.get("state"):
        st.info("Loading game...")
        time.sleep(1)
        st.rerun()
        return

    state = room["state"]
    p1name = room["players"]["p1"] or "Player 1"
    p2name = room["players"]["p2"] or "Player 2"
    my_name = p1name if pid == "p1" else p2name
    opp_name = p2name if pid == "p1" else p1name

    my_hand = state["hands"][pid]
    opp_hand = state["hands"][opp]
    top_card = state["discard"][-1]
    chosen_color = state.get("chosen_color")
    is_my_turn = state["turn"] == pid
    winner = state.get("winner")
    pending_wild = state.get("pending_wild", False)

    # ── Winner screen ──
    if winner:
        if winner == pid:
            st.markdown('<div class="alert-box">🎉 YOU WIN! 🎉</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="alert-box" style="background:linear-gradient(135deg,#333,#555)">😔 {opp_name} wins. Better luck next time!</div>', unsafe_allow_html=True)
        if st.button("🔄 Play Again"):
            game_state = init_game()
            room["state"] = game_state
            room["phase"] = "playing"
            save_room(code, room)
            st.rerun()
        return

    # ── Header ──
    hcol1, hcol2, hcol3 = st.columns([2, 3, 2])
    with hcol1:
        turn_label = "YOUR TURN" if is_my_turn else f"{opp_name}'s TURN"
        color = "#2ECC71" if is_my_turn else "#e94560"
        st.markdown(f'<div class="game-info"><b style="color:{color}">{turn_label}</b><br><small>Room: <b>{code}</b></small></div>', unsafe_allow_html=True)
    with hcol2:
        active_color = chosen_color if chosen_color else top_card["color"]
        color_display = COLOR_EMOJI.get(active_color, "")
        st.markdown(f'<div class="game-info" style="text-align:center">Active color: <b>{color_display} {active_color.upper()}</b><br><small>🃏 Deck: {len(state["deck"])} cards</small></div>', unsafe_allow_html=True)
    with hcol3:
        st.markdown(f'<div class="game-info" style="text-align:right">👤 You: <b>{len(my_hand)}</b> cards<br>👤 {opp_name}: <b>{len(opp_hand)}</b> cards</div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── Opponent hand (face down) ──
    st.markdown(f"### 🙈 {opp_name}'s Hand ({len(opp_hand)} cards)")
    opp_cards_html = "".join([card_html(None, back=True) for _ in opp_hand[:15]])
    if len(opp_hand) > 15:
        opp_cards_html += f'<span style="color:#aaa;font-size:1.1rem;vertical-align:middle"> +{len(opp_hand)-15} more</span>'
    if len(opp_hand) == 1:
        opp_cards_html = f'<div class="alert-box" style="display:inline-block;margin-right:10px">UNO!</div>' + opp_cards_html
    st.markdown(f'<div class="hand-area">{opp_cards_html}</div>', unsafe_allow_html=True)

    st.markdown("")

    # ── Center: pile + draw ──
    pcol1, pcol2, pcol3 = st.columns([1, 2, 1])
    with pcol2:
        st.markdown('<div style="text-align:center">', unsafe_allow_html=True)
        st.markdown(f'<div style="display:inline-block;margin:0 16px">{card_html(top_card, pile=True)}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        if is_my_turn and not pending_wild:
            if st.button("🃏 Draw Card", use_container_width=True, key="draw_btn"):
                draw_card(state, pid)
                state["last_updated"] = time.time()
                room["state"] = state
                save_room(code, room)
                st.rerun()

    # ── Wild color picker ──
    if pending_wild and is_my_turn:
        st.markdown("### 🌈 Choose a Color")
        wc1, wc2, wc3, wc4 = st.columns(4)
        color_map = {"🔴 Red": "red", "🟡 Yellow": "yellow", "🟢 Green": "green", "🔵 Blue": "blue"}
        for col_widget, (label, cval) in zip([wc1, wc2, wc3, wc4], color_map.items()):
            with col_widget:
                if st.button(label, use_container_width=True, key=f"color_{cval}"):
                    state["chosen_color"] = cval
                    state["pending_wild"] = False
                    # Apply draw effect if Wild4
                    last_played = state["discard"][-1]
                    apply_card_effect(state, last_played, pid)
                    if last_played["value"] in ("Skip", "Reverse"):
                        state["turn"] = pid
                    else:
                        state["turn"] = opp
                    state["last_updated"] = time.time()
                    room["state"] = state
                    save_room(code, room)
                    st.rerun()
        return  # Don't show hand until color picked

    st.markdown("")

    # ── My hand ──
    st.markdown(f"### 🤚 Your Hand — {my_name}")

    if not is_my_turn:
        st.markdown('<p style="color:#888;font-size:0.9rem">⏳ Waiting for your turn...</p>', unsafe_allow_html=True)

    playable_indices = []
    if is_my_turn:
        for i, c in enumerate(my_hand):
            if card_playable(c, top_card, chosen_color):
                playable_indices.append(i)

    hand_html = ""
    for i, c in enumerate(my_hand):
        hand_html += card_html(c, playable=(i in playable_indices))

    st.markdown(f'<div class="hand-area">{hand_html}</div>', unsafe_allow_html=True)

    # Card selection buttons
    if is_my_turn and playable_indices:
        st.markdown("**Play a card:**")
        cols_per_row = 8
        rows = [playable_indices[i:i+cols_per_row] for i in range(0, len(playable_indices), cols_per_row)]
        for row in rows:
            btn_cols = st.columns(len(row))
            for col_w, idx in zip(btn_cols, row):
                c = my_hand[idx]
                label = f"{COLOR_EMOJI.get(c['color'], '')} {c['value']}"
                with col_w:
                    if st.button(label, key=f"play_{idx}_{id(c)}", use_container_width=True):
                        ok, msg = play_card(state, pid, idx)
                        if ok:
                            state["last_updated"] = time.time()
                            room["state"] = state
                            save_room(code, room)
                            st.rerun()
                        else:
                            st.error(msg)

    # ── UNO call button ──
    if is_my_turn and len(my_hand) == 2:
        if st.button("🚨 UNO!", use_container_width=False, key="uno_btn"):
            state["uno_called"][pid] = True
            add_log(state, f"{'P1' if pid=='p1' else 'P2'} called UNO!")
            room["state"] = state
            save_room(code, room)
            st.rerun()

    # ── Game log ──
    st.markdown("")
    with st.expander("📜 Game Log", expanded=False):
        log_html = "<br>".join(reversed(state["log"][-15:]))
        st.markdown(f'<div class="log-box">{log_html}</div>', unsafe_allow_html=True)

    # ── Auto-refresh when not my turn ──
    if not is_my_turn:
        time.sleep(2)
        st.rerun()


# ── Router ────────────────────────────────────────────────────────────────────

def main():
    if "room_code" not in st.session_state:
        st.session_state.room_code = None
    if "player_id" not in st.session_state:
        st.session_state.player_id = None
    if "player_name" not in st.session_state:
        st.session_state.player_name = None

    code = st.session_state.room_code
    pid = st.session_state.player_id

    if not code or not pid:
        render_lobby()
        return

    room = load_room(code)
    if not room:
        st.error("Room expired or not found.")
        if st.button("🏠 Back to Lobby"):
            st.session_state.room_code = None
            st.session_state.player_id = None
            st.rerun()
        return

    phase = room["phase"]

    if phase == "waiting" and pid == "p1":
        render_waiting()
    elif phase in ("waiting", "ready") and pid == "p2":
        render_ready()
    elif phase == "playing":
        render_game()
    else:
        render_waiting()

    # Leave room button
    with st.sidebar:
        st.markdown(f"**Room:** `{code}`")
        st.markdown(f"**You:** {st.session_state.player_name} ({pid.upper()})")
        if st.button("🚪 Leave Room"):
            st.session_state.room_code = None
            st.session_state.player_id = None
            st.rerun()

main()
