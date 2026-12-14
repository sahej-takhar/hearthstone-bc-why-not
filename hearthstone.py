import random
import streamlit as st

st.set_page_config(page_title="Card Duel", page_icon="🃏", layout="wide")


# --- GAME LOGIC CLASSES ---
class Card:
    def __init__(
        self,
        name,
        attack,
        health,
        mana,
        taunt=False,
        role="",
        card_type="minion",
        heal_amount=0,
    ):
        self.name = name
        self.attack = attack
        self.health = health
        self.mana = mana
        self.taunt = taunt
        self.role = role
        self.card_type = card_type  # "minion" or "spell"
        self.heal_amount = heal_amount


class Player:
    def __init__(self, name, is_bot=False):
        self.name = name
        self.is_bot = is_bot
        self.health = 30
        self.max_health = 30
        self.mana = 1
        self.max_mana = 1
        self.bonus_mana_used = False
        self.deck = []
        self.hand = []
        self.board = []


def create_deck():
    # (name, attack, health, mana, taunt, role, card_type, heal_amount)
    card_templates = [
        ("Healing Sprout", 0, 0, 0, False, "Restore 2 HP", "spell", 2),
        ("Rejuvenation Potion", 0, 0, 1, False, "Restore 5 HP", "spell", 5),
        ("Life Cleric", 1, 2, 1, False, "Summon: +3 HP", "minion", 3),
        ("Water Sprite", 1, 2, 1, False, "Fast opener", "minion", 0),
        ("Forest Elf", 2, 3, 2, False, "Steady value", "minion", 0),
        ("Flame Wizard", 4, 4, 3, False, "Glass cannon", "minion", 0),
        ("Stone Golem", 3, 8, 4, True, "Taunt wall", "minion", 0),
        ("Dark Knight", 5, 6, 4, False, "Midgame bruiser", "minion", 0),
        ("Fire Dragon", 7, 7, 5, False, "Heavy finisher", "minion", 0),
        ("Ancient Warden", 5, 9, 5, True, "Heavy Taunt", "minion", 0),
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
        # Bot starts with 3 cards just like Player 1 for a fairer solo duel
        for _ in range(3):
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
    for _ in range(4):
        p2.hand.append(p2.deck.pop())

    room["players"][2] = p2
    room["logs"].append(
        f"{p2_name} joined with 4 opening cards + 1 Bonus Mana charge! {room['players'][1].name} goes first."
    )
    start_turn(room, 1)


def start_turn(room, player_num):
    player = room["players"][player_num]
    if room["turn_count"] > 1:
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
    if card.mana > player.mana:
        return

    player.mana -= card.mana
    player.hand.pop(card_idx)

    heal_msg = ""
    if card.heal_amount > 0:
        old_hp = player.health
        player.health = min(player.max_health, player.health + card.heal_amount)
        actual_healed = player.health - old_hp
        heal_msg = f" (+{actual_healed} HP)"

    if card.card_type == "spell":
        room["logs"].append(f"💚 {player.name} cast {card.name}{heal_msg}!")
    else:
        player.board.append(card)
        taunt_tag = " [TAUNT]" if card.taunt else ""
        room["logs"].append(
            f"🃏 {player.name} summoned {card.name}{taunt_tag}{heal_msg}!"
        )


def resolve_combat(attacker, defender, logs):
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
        first_attacker = attacker.board[0]
        first_attacker.health -= target.attack
        logs.append(
            f"⚔️ {target.name} struck back for {target.attack} damage to {first_attacker.name}!"
        )

        defender.board = [c for c in defender.board if c.health > 0]
        attacker.board = [c for c in attacker.board if c.health > 0]
    else:
        damage = sum(c.attack for c in attacker.board)
        defender.health -= damage
        logs.append(
            f"⚔️ {attacker.name}'s board dealt {damage} damage to {defender.name}!"
        )


def take_bot_turn(room):
    """Balanced bot turn: makes imperfect plays and avoids dumping full mana every turn."""
    bot = room["players"][2]
    player = room["players"][1]

    # Bot only considers Bonus Mana when under pressure, and only 50% of the time
    player_threat = sum(c.attack for c in player.board)
    under_pressure = bot.health <= 18 or player_threat >= 7
    if (
        not bot.bonus_mana_used
        and under_pressure
        and bot.mana < 10
        and random.random() < 0.5
    ):
        use_bonus_mana(room, 2)

    # Cap how many cards the bot plays per turn so it doesn't swarm effortlessly
    plays_this_turn = 0
    max_plays = random.choice([1, 2, 2])

    while plays_this_turn < max_plays:
        playable = [
            i
            for i, c in enumerate(bot.hand)
            if c.mana <= bot.mana
            # Bot waits until it actually takes noticeable damage before casting heals
            and not (c.card_type == "spell" and c.heal_amount > 0 and bot.health >= 24)
        ]
        if not playable:
            break

        # 65% of the time pick a solid play; 35% of the time pick a random affordable play
        if random.random() < 0.65:
            chosen_idx = max(
                playable,
                key=lambda i: (
                    bot.hand[i].attack + bot.hand[i].health + bot.hand[i].heal_amount
                    - bot.hand[i].mana
                ),
            )
        else:
            chosen_idx = random.choice(playable)

        play_card(room, 2, chosen_idx)
        plays_this_turn += 1

        # 30% chance the bot stops early and leaves some mana unused
        if random.random() < 0.30:
            break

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
        f"### 😈 {opp.name} — ❤️ {opp.health}/{opp.max_health} HP | 💎 {opp.mana}/{opp.max_mana} Mana | 🃏 {len(opp.hand)} cards"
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
        f"### 🛡️ {me.name} (You) — ❤️ {me.health}/{me.max_health} HP | 💎 {me.mana}/{me.max_mana} Mana"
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
        st.write("🟢 **Your Turn!** Play cards or end your turn to attack.")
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
                    badge = "✨ Spell" if card.card_type == "spell" else "⚔️ Minion"
                    st.markdown(f"**{card.name}**")
                    st.caption(f"{badge} • {card.role}")
                    st.write(f"💎 Cost: {card.mana}")
                    if card.card_type == "spell":
                        st.write(f"💚 Heal: +{card.heal_amount} HP")
                    else:
                        st.write(f"⚔️ {card.attack} / ❤️ {card.health}")
                        if card.taunt:
                            st.write("🛡️ **Taunt**")
                    can_play = is_my_turn and (me.mana >= card.mana)
                    btn_label = "Cast" if card.card_type == "spell" else "Summon"
                    if st.button(
                        btn_label,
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
