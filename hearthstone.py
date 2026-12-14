import random
import streamlit as st

st.set_page_config(page_title="Card Duel", page_icon="🃏", layout="wide")


# --- GAME LOGIC CLASSES ---
class Card:
    def __init__(self, name, attack, health, mana, taunt=False, role=""):
        self.name = name
        self.attack = attack
        self.health = health
        self.mana = mana
        self.taunt = taunt
        self.role = role


class Player:
    def __init__(self, name, is_bot=False):
        self.name = name
        self.is_bot = is_bot
        self.health = 30
        self.mana = 1
        self.max_mana = 1
        self.bonus_mana_used = False
        self.deck = []
        self.hand = []
        self.board = []


def create_deck():
    # Balanced stat curve:
    # 1 mana -> 3 stats (1/2)
    # 2 mana -> 5 stats (2/3)
    # 3 mana -> 8 stats (4/4)
    # 4 mana -> 11 stats (3/8 Taunt or 5/6)
    # 5 mana -> 14 stats (7/7 or 5/9 Taunt)
    card_templates = [
        ("Water Sprite", 1, 2, 1, False, "Fast opener"),
        ("Forest Elf", 2, 3, 2, False, "Steady value"),
        ("Flame Wizard", 4, 4, 3, False, "Glass cannon"),
        ("Stone Golem", 3, 8, 4, True, "Taunt wall"),
        ("Dark Knight", 5, 6, 4, False, "Midgame bruiser"),
        ("Fire Dragon", 7, 7, 5, False, "Heavy finisher"),
        ("Ancient Warden", 5, 9, 5, True, "Heavy Taunt"),
    ]
    deck = [Card(*c) for c in card_templates for _ in range(2)]
    random.shuffle(deck)
    return deck


# --- SHARED MULTIPLAYER STATE ---
@st.cache_resource
def get_game_rooms():
    """Stores all active game rooms in shared server memory."""
    return {}


rooms = get_game_rooms()


def init_room(room_code, p1_name, vs_bot=False):
    p1 = Player(p1_name)
    p1.deck = create_deck()
    for _ in range(3):
        p1.hand.append(p1.deck.pop())

    p2 = None
    logs = [f"Room '{room_code}' created by {p1_name}. Waiting for Player 2..."]

    if vs_bot:
        p2 = Player("Training Bot 🤖", is_bot=True)
        p2.deck = create_deck()
        for _ in range(4):
            p2.hand.append(p2.deck.pop())
        p2.bonus_mana_used = False
        logs = [f"Solo match started! {p1_name} vs. Training Bot 🤖."]

    rooms[room_code] = {
        "players": {1: p1, 2: p2},
        "turn": 1,
        "turn_count": 1,
        "logs": logs,
        "winner": None,
        "vs_bot": vs_bot,
    }

    if vs_bot:
        start_turn(rooms[room_code], 1)


def join_room(room_code, p2_name):
    room = rooms[room_code]
    p2 = Player(p2_name)
    p2.deck = create_deck()
    # Player 2 starts with 4 cards to balance going second
    for _ in range(4):
        p2.hand.append(p2.deck.pop())

    room["players"][2] = p2
    room["logs"].append(
        f"{p2_name} joined with 4 opening cards + 1 Bonus Mana charge! {room['players'][1].name} goes first."
    )
    start_turn(room, 1)


def start_turn(room, player_num):
    player = room["players"][player_num]
    if room["turn_count"] > 1 or player_num == 2:
        player.max_mana = min(10, player.max_mana + 1)
    player.mana = player.max_mana

    if player.deck:
        drawn = player.deck.pop()
        player.hand.append(drawn)
        room["logs"].append(f"{player.name} drew a card.")
    else:
        room["logs"].append(f"{player.name}'s deck is empty!")


def use_bonus_mana(room, player_num):
    player = room["players"][player_num]
    if player_num == 2 and not player.bonus_mana_used and player.mana < 10:
        player.mana += 1
        player.bonus_mana_used = True
        room["logs"].append(f"✨ {player.name} activated +1 Bonus Mana!")


def play_card(room, player_num, card_idx):
    player = room["players"][player_num]
    card = player.hand[card_idx]
    if card.mana <= player.mana:
        player.mana -= card.mana
        player.board.append(player.hand.pop(card_idx))
        taunt_tag = " [TAUNT]" if card.taunt else ""
        room["logs"].append(f"🃏 {player.name} summoned {card.name}{taunt_tag}!")


def resolve_combat(attacker, defender, logs):
    """
    Taunt minions intercept incoming attacks first.
    If no Taunt is up, minions hit the defending hero directly.
    """
    if not attacker.board:
        return

    taunts = [c for c in defender.board if c.taunt and c.health > 0]
    if taunts:
        target = taunts[0]
        total_dmg = sum(c.attack for c in attacker.board)
        target.health -= total_dmg
        logs.append(
            f"🛡️ {target.name} (Taunt) absorbed {total_dmg} damage from {attacker.name}'s board!"
        )
        # Defending Taunt deals its attack back to the first attacker
        first_attacker = attacker.board[0]
        first_attacker.health -= target.attack
        logs.append(
            f"⚔️ {target.name} struck back for {target.attack} damage to {first_attacker.name}!"
        )

        # Clean up defeated minions
        defender.board = [c for c in defender.board if c.health > 0]
        attacker.board = [c for c in attacker.board if c.health > 0]
    else:
        damage = sum(c.attack for c in attacker.board)
        defender.health -= damage
        logs.append(
            f"⚔️ {attacker.name}'s board dealt {damage} damage to {defender.name}!"
        )


def take_bot_turn(room):
    """Automatically executes the Bot's turn."""
    bot = room["players"][2]
    player = room["players"][1]

    # Use bonus mana if facing a strong player board early
    player_threat = sum(c.attack for c in player.board)
    if not bot.bonus_mana_used and player_threat >= 4 and bot.mana < 10:
        use_bonus_mana(room, 2)

    # Play highest-value cards that fit current mana
    while True:
        playable = [i for i, c in enumerate(bot.hand) if c.mana <= bot.mana]
        if not playable:
            break
        best_idx = max(playable, key=lambda i: (bot.hand[i].mana, bot.hand[i].attack + bot.hand[i].health))
        play_card(room, 2, best_idx)

    end_turn(room, 2)


def end_turn(room, player_num):
    attacker = room["players"][player_num]
    defender_num = 2 if player_num == 1 else 1
    defender = room["players"][defender_num]

    resolve_combat(attacker, defender, room["logs"])

    if defender.health <= 0:
        room["winner"] = attacker.name
        room["logs"].append(f"🏆 {attacker.name} wins the duel!")
        return

    room["turn"] = defender_num
    if defender_num == 1:
        room["turn_count"] += 1
    start_turn(room, defender_num)

    if defender.is_bot:
        take_bot_turn(room)


# --- UI & LOBBY ---
st.title("🃏 Elemental Card Duel")

if "room_code" not in st.session_state:
    st.session_state.room_code = None
    st.session_state.player_num = None

# 1. LOBBY SCREEN
if not st.session_state.room_code or st.session_state.room_code not in rooms:
    st.markdown("Practice solo against the Bot, or share a **Room Code** with a friend!")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("🤖 Solo vs. Bot")
        solo_name = st.text_input("Your Name", value="Player 1", key="s_name")
        if st.button("Play vs. Bot", type="primary", use_container_width=True):
            bot_code = f"BOT_{random.randint(1000, 9999)}"
            init_room(bot_code, solo_name or "Player 1", vs_bot=True)
            st.session_state.room_code = bot_code
            st.session_state.player_num = 1
            st.rerun()

    with col2:
        st.subheader("⚔️ Host Multiplayer")
        p1_name = st.text_input("Your Name", value="Player 1", key="c_name")
        new_code = st.text_input("Room Code", value="DRAGON", key="c_code").upper().strip()
        if st.button("Create Room", use_container_width=True):
            if new_code in rooms:
                st.error("Room code already exists! Pick another or join it.")
            elif new_code and p1_name:
                init_room(new_code, p1_name, vs_bot=False)
                st.session_state.room_code = new_code
                st.session_state.player_num = 1
                st.rerun()

    with col3:
        st.subheader("🤝 Join Friend")
        p2_name = st.text_input("Your Name", value="Player 2", key="j_name")
        join_code = st.text_input("Enter Room Code", key="j_code").upper().strip()
        if st.button("Join Room", use_container_width=True):
            if join_code not in rooms:
                st.error("Room not found! Check the code.")
            elif rooms[join_code]["players"][2] is not None:
                st.error("That room is already full!")
            elif p2_name:
                join_room(join_code, p2_name)
                st.session_state.room_code = join_code
                st.session_state.player_num = 2
                st.rerun()
    st.stop()


# 2. ACTIVE GAME ARENA
def render_arena():
    room_code = st.session_state.room_code
    p_num = st.session_state.player_num
    opp_num = 2 if p_num == 1 else 1

    room = rooms.get(room_code)
    if not room:
        st.warning("Room closed.")
        return

    me = room["players"][p_num]
    opp = room["players"][opp_num]

    top_c1, top_c2 = st.columns([4, 1])
    mode_label = "Solo vs. Bot" if room["vs_bot"] else f"Room Code: **{room_code}**"
    top_c1.caption(f"{mode_label} | Turn {room['turn_count']}")
    if top_c2.button("Leave Game"):
        if room["vs_bot"] and room_code in rooms:
            del rooms[room_code]
        st.session_state.room_code = None
        st.session_state.player_num = None
        st.rerun()

    if opp is None:
        st.info(f"⏳ Waiting for a friend to join using room code: **{room_code}**")
        return

    if room["winner"]:
        if room["winner"] == me.name:
            st.success(f"🎉 VICTORY! {me.name} won the match!")
            st.balloons()
        else:
            st.error(f"💀 DEFEAT! {opp.name} won the match!")
        if st.button("Back to Lobby"):
            if room_code in rooms:
                del rooms[room_code]
            st.session_state.room_code = None
            st.rerun()
        return

    is_my_turn = room["turn"] == p_num

    # --- OPPONENT AREA ---
    st.markdown(
        f"### 😈 {opp.name} — ❤️ {opp.health} HP | 💎 {opp.mana}/{opp.max_mana} Mana | 🃏 {len(opp.hand)} cards"
    )
    if opp.board:
        cols = st.columns(len(opp.board))
        for idx, card in enumerate(opp.board):
            with cols[idx]:
                taunt_badge = " 🛡️ TAUNT" if card.taunt else ""
                st.info(f"**{card.name}**{taunt_badge}\n\n⚔️ {card.attack} | ❤️ {card.health}")
    else:
        st.caption("*Opponent's board is empty*")

    st.divider()

    # --- BATTLE LOG ---
    with st.expander("📜 Battle Log", expanded=True):
        for entry in reversed(room["logs"][-6:]):
            st.write(entry)

    st.divider()

    # --- YOUR BOARD ---
    st.markdown(
        f"### 🛡️ {me.name} (You) — ❤️ {me.health} HP | 💎 {me.mana}/{me.max_mana} Mana"
    )
    if me.board:
        cols = st.columns(len(me.board))
        for idx, card in enumerate(me.board):
            with cols[idx]:
                taunt_badge = " 🛡️ TAUNT" if card.taunt else ""
                st.success(f"**{card.name}**{taunt_badge}\n\n⚔️ {card.attack} | ❤️ {card.health}")
    else:
        st.caption("*Your board is empty*")

    # --- YOUR HAND & CONTROLS ---
    st.markdown("#### Your Hand")
    if is_my_turn:
        st.write("🟢 **Your Turn!** Summon cards or end your turn to attack.")
        if p_num == 2 and not me.bonus_mana_used and me.mana < 10:
            if st.button("✨ Spend +1 Bonus Mana (One-Time Catch-Up)"):
                use_bonus_mana(room, p_num)
                st.rerun()
    else:
        st.write(f"⏳ **Waiting for {opp.name} to finish their turn...**")

    if me.hand:
        hand_cols = st.columns(len(me.hand))
        for i, card in enumerate(me.hand):
            with hand_cols[i]:
                with st.container(border=True):
                    st.markdown(f"**{card.name}**")
                    st.caption(card.role)
                    st.write(f"💎 Cost: {card.mana}")
                    st.write(f"⚔️ {card.attack} / ❤️ {card.health}")
                    if card.taunt:
                        st.write("🛡️ **Taunt**")
                    can_play = is_my_turn and (me.mana >= card.mana)
                    if st.button(
                        "Summon",
                        key=f"play_{i}_{len(me.hand)}_{card.name}",
                        disabled=not can_play,
                        use_container_width=True,
                    ):
                        play_card(room, p_num, i)
                        st.rerun()

    st.write("")
    if st.button(
        "⚔️ End Turn & Attack",
        type="primary",
        disabled=not is_my_turn,
        use_container_width=True,
    ):
        end_turn(room, p_num)
        st.rerun()


if rooms.get(st.session_state.room_code, {}).get("vs_bot"):
    render_arena()
else:
    @st.fragment(run_every=2)
    def live_multiplayer_arena():
        render_arena()

    live_multiplayer_arena()