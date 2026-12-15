import random
import streamlit as st

st.set_page_config(page_title="NEXUS RUIN", page_icon="🔥", layout="wide")


# --- DECK & HAND CONSTANTS ---
DECK_SIZE = 20
MAX_COPIES = 2
MAX_HAND_SIZE = 10
MAX_BOARD_SIZE = 6
TAUNT_CHANCE = 0.25          # Taunt only holds 25% of the time (re-rolled each enemy turn)
TAUNT_PRICE_INCREASE = 2    # Every Taunt card costs +2 Mana


CARD_CATALOG = [
    {
        "id": "sprout", "name": "Healing Sprout", "mana": 0, "type": "spell",
        "atk": 0, "hp": 0, "taunt": False, "rush": False,
        "heal": 2, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Restore 2 HP to your hero",
    },
    {
        "id": "wisp", "name": "Wisp", "mana": 0, "type": "minion",
        "atk": 1, "hp": 1, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Zero-cost swarm minion",
    },
    {
        "id": "spark_orb", "name": "Spark Orb", "mana": 0, "type": "spell",
        "atk": 0, "hp": 0, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": {"name": "Mana Spark", "kind": "mana_discount_hand", "val": 1, "desc": "Reduce a random card in hand by 1 Mana"},
        "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Special Move: Mana Spark (-1 random card cost)",
    },
    {
        "id": "skeleton_guard", "name": "Skeleton Guard", "mana": 2, "type": "minion",
        "atk": 3, "hp": 3, "taunt": True, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": False, "role": "Summoned token with Taunt",
    },
    {
        "id": "potion", "name": "Rejuvenation Potion", "mana": 1, "type": "spell",
        "atk": 0, "hp": 0, "taunt": False, "rush": False,
        "heal": 5, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Restore 5 HP to your hero",
    },
    {
        "id": "cleric", "name": "Life Cleric", "mana": 1, "type": "minion",
        "atk": 1, "hp": 2, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None,
        "battlecry": {"kind": "heal_hero", "val": 3, "text": "Restore 3 HP"},
        "deathrattle": None, "collectible": True, "role": "Battlecry: Restore 3 HP to your hero",
    },
    {
        "id": "sprite", "name": "Water Sprite", "mana": 1, "type": "minion",
        "atk": 1, "hp": 2, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Early tempo minion",
    },
    {
        "id": "bolt", "name": "Arcane Bolt", "mana": 1, "type": "spell",
        "atk": 0, "hp": 0, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 2, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Deal 2 damage to any enemy",
    },
    {
        "id": "scout_hound", "name": "Ruin Hound", "mana": 1, "type": "minion",
        "atk": 2, "hp": 1, "taunt": False, "rush": True,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": {"name": "Pounce", "kind": "pounce_hero_if_empty", "val": 1, "desc": "Deal 1 bonus hero dmg if enemy board is empty"},
        "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Rush + Special Move: Pounce",
    },
    {
        "id": "imp", "name": "Ember Imp", "mana": 2, "type": "minion",
        "atk": 2, "hp": 2, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None,
        "battlecry": {"kind": "dmg_enemy_hero", "val": 2, "text": "Deal 2 dmg to enemy hero"},
        "deathrattle": None, "collectible": True, "role": "Battlecry: Deal 2 damage to enemy hero",
    },
    {
        "id": "hoarder", "name": "Loot Hoarder", "mana": 2, "type": "minion",
        "atk": 2, "hp": 1, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None,
        "deathrattle": {"kind": "draw", "val": 1, "text": "Draw 1 card"},
        "collectible": True, "role": "Deathrattle: Draw 1 card",
    },
    {
        "id": "wolf", "name": "Swift Wolf", "mana": 2, "type": "minion",
        "atk": 3, "hp": 2, "taunt": False, "rush": True,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Rush: Can attack minions immediately",
    },
    {
        "id": "nova", "name": "Cinder Nova", "mana": 2, "type": "spell",
        "atk": 0, "hp": 0, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 1, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Deal 1 damage to all enemy minions",
    },
    {
        "id": "drummer", "name": "War Drummer", "mana": 3, "type": "minion",
        "atk": 2, "hp": 3, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": {"name": "Rallying Cry", "kind": "rally_taunt", "val": 1, "desc": "Grant Taunt to lowest-HP ally minion"},
        "battlecry": {"kind": "buff_board", "atk": 1, "hp": 1, "text": "Give friendly minions +1/+1"},
        "deathrattle": None, "collectible": True,
        "role": "Battlecry +1/+1 & Special: Rallying Cry",
    },
    {
        "id": "bomber", "name": "Blight Bomber", "mana": 3, "type": "minion",
        "atk": 3, "hp": 2, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None,
        "deathrattle": {"kind": "aoe_all_minions", "val": 2, "text": "Deal 2 dmg to ALL minions"},
        "collectible": True, "role": "Deathrattle: Deal 2 damage to ALL minions",
    },
    {
        "id": "strike", "name": "Shatter Strike", "mana": 3, "type": "spell",
        "atk": 0, "hp": 0, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 4, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Deal 4 damage to any enemy",
    },
    {
        "id": "intellect", "name": "Arcane Intellect", "mana": 3, "type": "spell",
        "atk": 0, "hp": 0, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 2,
        "special_move": {"name": "Arcane Surge", "kind": "mana_discount_hand", "val": 1, "desc": "Reduce a random card in hand by 1 Mana"},
        "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Draw 2 + Special: Arcane Surge",
    },
    {
        "id": "magus", "name": "Frost Magus", "mana": 4, "type": "minion",
        "atk": 3, "hp": 4, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None,
        "battlecry": {"kind": "aoe_enemy_minions", "val": 2, "text": "Deal 2 dmg to enemy minions"},
        "deathrattle": None, "collectible": True,
        "role": "Battlecry: Deal 2 damage to all enemy minions",
    },
    {
        "id": "harvester", "name": "Soul Harvester", "mana": 4, "type": "minion",
        "atk": 4, "hp": 3, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": {"name": "Soul Harvest", "kind": "buff_strongest_ally", "val": 1, "desc": "On death, grant +1 ATK to strongest ally"},
        "battlecry": None,
        "deathrattle": {"kind": "heal_and_summon", "val": 4, "token": "wisp", "text": "+4 HP & summon a 1/1 Wisp"},
        "collectible": True, "role": "Deathrattle + Special: Soul Harvest",
    },
    {
        "id": "golem", "name": "Stone Golem", "mana": 4, "type": "minion",
        "atk": 3, "hp": 8, "taunt": True, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Taunt: Enemies must attack this first",
    },
    {
        "id": "dragon", "name": "Fire Dragon", "mana": 5, "type": "minion",
        "atk": 7, "hp": 7, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Heavy threat minion",
    },
    {
        "id": "lich", "name": "Dread Lich", "mana": 6, "type": "minion",
        "atk": 5, "hp": 5, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None,
        "deathrattle": {"kind": "summon_token", "token": "skeleton_guard", "text": "Summon a 3/3 Taunt Guard"},
        "collectible": True, "role": "Deathrattle: Summon a 3/3 Skeleton Guard with Taunt",
    },
    {
        "id": "meteor", "name": "Meteor Storm", "mana": 6, "type": "spell",
        "atk": 0, "hp": 0, "taunt": False, "rush": False,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 3, "aoe_h": 2, "draw": 0,
        "special_move": {"name": "Inferno Nova", "kind": "bonus_hero_if_heavy", "val": 2, "desc": "+2 hero dmg if you have a 5+ ATK minion"},
        "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "AoE blast + Special: Inferno Nova",
    },
    {
        "id": "aegis_overlord", "name": "Aegis Overlord", "mana": 7, "type": "minion",
        "atk": 7, "hp": 9, "taunt": True, "rush": False,
        "heal": 10, "max_hp_gain": 10, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": {"name": "Aegis Bastion", "kind": "raise_max_hp", "val": 10, "desc": "+10 Max HP & heal +10 HP"},
        "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Taunt: +10 Max HP & +10 Heal",
    },
    {
        "id": "titan", "name": "Titan Colossal", "mana": 7, "type": "minion",
        "atk": 8, "hp": 10, "taunt": True, "rush": True,
        "heal": 0, "max_hp_gain": 0, "dmg": 0, "aoe_m": 0, "aoe_h": 0, "draw": 0,
        "special_move": None, "battlecry": None, "deathrattle": None,
        "collectible": True, "role": "Taunt + Rush finisher",
    },
]

def make_card(cid, name, mana, ctype, atk=0, hp=0, taunt=False, rush=False,
              heal=0, max_hp_gain=0, dmg=0, aoe_m=0, aoe_h=0, draw=0,
              special_move=None, battlecry=None, deathrattle=None, role=""):
    return {
        "id": cid, "name": name, "mana": mana, "type": ctype,
        "atk": atk, "hp": hp, "taunt": taunt, "rush": rush,
        "heal": heal, "max_hp_gain": max_hp_gain, "dmg": dmg,
        "aoe_m": aoe_m, "aoe_h": aoe_h, "draw": draw,
        "special_move": special_move, "battlecry": battlecry, "deathrattle": deathrattle,
        "collectible": True, "role": role,
    }


NEW_CARDS = [
    make_card("shield_squire", "Shield Squire", 1, "minion", atk=1, hp=3, taunt=True,
              role="Taunt: cheap early wall"),
    make_card("quick_study", "Quick Study", 1, "spell", draw=1,
              role="Draw 1 card"),
    make_card("ashen_scout", "Ashen Scout", 2, "minion", atk=2, hp=3,
              role="Sturdy early minion"),
    make_card("bone_archer", "Bone Archer", 2, "minion", atk=2, hp=2,
              battlecry={"kind": "dmg_enemy_hero", "val": 1, "text": "Deal 1 dmg to enemy hero"},
              role="Battlecry: Deal 1 damage to enemy hero"),
    make_card("mender_monk", "Mender Monk", 2, "minion", atk=1, hp=4,
              battlecry={"kind": "heal_hero", "val": 2, "text": "Restore 2 HP"},
              role="Battlecry: Restore 2 HP to your hero"),
    make_card("plague_rat", "Plague Rat", 2, "minion", atk=2, hp=1,
              deathrattle={"kind": "aoe_all_minions", "val": 1, "text": "Deal 1 dmg to ALL minions"},
              role="Deathrattle: Deal 1 damage to ALL minions"),
    make_card("flame_lance", "Flame Lance", 2, "spell", dmg=3,
              role="Deal 3 damage to any enemy"),
    make_card("scholar", "Scholar of Ruin", 3, "minion", atk=2, hp=3,
              battlecry={"kind": "draw", "val": 1, "text": "Draw 1 card"},
              role="Battlecry: Draw 1 card"),
    make_card("thorn_guardian", "Thorn Guardian", 3, "minion", atk=2, hp=5, taunt=True,
              role="Taunt: durable defender"),
    make_card("raven_rider", "Raven Rider", 3, "minion", atk=4, hp=2, rush=True,
              role="Rush: fast glass cannon"),
    make_card("grave_caller", "Grave Caller", 3, "minion", atk=2, hp=2,
              deathrattle={"kind": "summon_token", "token": "skeleton_guard", "text": "Summon a 3/3 Taunt Guard"},
              role="Deathrattle: Summon a 3/3 Skeleton Guard"),
    make_card("vitality_surge", "Vitality Surge", 3, "spell", heal=4, max_hp_gain=4,
              role="+4 Max HP & restore 4 HP"),
    make_card("flame_warden", "Flame Warden", 4, "minion", atk=4, hp=4,
              battlecry={"kind": "dmg_enemy_hero", "val": 2, "text": "Deal 2 dmg to enemy hero"},
              role="Battlecry: Deal 2 damage to enemy hero"),
    make_card("banner_knight", "Banner Knight", 4, "minion", atk=3, hp=4,
              battlecry={"kind": "buff_board", "atk": 2, "hp": 0, "text": "Give friendly minions +2/+0"},
              role="Battlecry: Give friendly minions +2 ATK"),
    make_card("chain_frost", "Chain Frost", 4, "spell", aoe_m=2,
              role="Deal 2 damage to all enemy minions"),
    make_card("crypt_warden", "Crypt Warden", 5, "minion", atk=4, hp=6, taunt=True,
              deathrattle={"kind": "heal_hero", "val": 3, "text": "Restore 3 HP"},
              role="Taunt + Deathrattle: Restore 3 HP"),
    make_card("storm_elemental", "Storm Elemental", 5, "minion", atk=5, hp=4, rush=True,
              role="Rush: heavy striker"),
    make_card("obliteration_beam", "Obliteration Beam", 5, "spell", dmg=6,
              role="Deal 6 damage to any enemy"),
    make_card("sky_leviathan", "Sky Leviathan", 6, "minion", atk=6, hp=7,
              battlecry={"kind": "aoe_enemy_minions", "val": 1, "text": "Deal 1 dmg to enemy minions"},
              role="Battlecry: Deal 1 damage to all enemy minions"),
    make_card("doom_herald", "Doom Herald", 8, "minion", atk=8, hp=8,
              battlecry={"kind": "dmg_enemy_hero", "val": 4, "text": "Deal 4 dmg to enemy hero"},
              deathrattle={"kind": "dmg_enemy_hero", "val": 3, "text": "Deal 3 dmg to enemy hero"},
              role="Battlecry: 4 dmg to enemy hero. Deathrattle: 3 dmg"),
]
CARD_CATALOG.extend(NEW_CARDS)

# Taunt tax: every card with Taunt costs +2 Mana
for _c in CARD_CATALOG:
    if _c["taunt"]:
        _c["mana"] += TAUNT_PRICE_INCREASE


CARD_BY_ID = {c["id"]: c for c in CARD_CATALOG}
COLLECTIBLE_CARDS = [c for c in CARD_CATALOG if c["collectible"]]


class CardInstance:
    def __init__(self, card_id):
        data = CARD_BY_ID[card_id]
        self.uid = f"{card_id}_{random.randint(100000, 999999)}"
        self.card_id = data["id"]
        self.name = data["name"]
        self.mana = data["mana"]
        self.card_type = data["type"]
        self.attack = data["atk"]
        self.health = data["hp"]
        self.max_health = data["hp"]
        self.taunt = data["taunt"]
        self.rush = data["rush"]
        self.heal_amount = data["heal"]
        self.max_hp_gain = data["max_hp_gain"]
        self.damage_amount = data["dmg"]
        self.aoe_minion_dmg = data["aoe_m"]
        self.aoe_hero_dmg = data["aoe_h"]
        self.draw_count = data["draw"]
        self.special_move = data["special_move"]
        self.battlecry = data["battlecry"]
        self.deathrattle = data["deathrattle"]
        self.role = data["role"]
        self.taunt_active = bool(self.taunt) and random.random() < TAUNT_CHANCE
        self.can_attack = False
        self.rush_only_minions = False


class Player:
    def __init__(self, name, deck_ids, is_bot=False, difficulty="Normal"):
        self.name = name
        self.is_bot = is_bot
        self.difficulty = difficulty
        self.health = 30
        self.max_health = 30
        self.mana = 1
        self.max_mana = 1
        self.bonus_mana_used = False
        self.deck_ids = list(deck_ids)
        self.deck = []
        self.refill_deck()
        self.hand = []
        self.board = []

    def refill_deck(self):
        """Infinite bag: rebuild a fresh, shuffled copy of the full deck."""
        self.deck = [CardInstance(cid) for cid in self.deck_ids]
        random.shuffle(self.deck)


def generate_random_deck():
    pool = [c["id"] for c in COLLECTIBLE_CARDS]
    deck = []
    while len(deck) < DECK_SIZE:
        cid = random.choice(pool)
        if deck.count(cid) < MAX_COPIES:
            deck.append(cid)
    return deck


def preset_balanced_deck():
    return [
        "sprout", "potion",
        "cleric", "cleric",
        "bolt", "bolt",
        "scout_hound", "hoarder",
        "wolf", "wolf",
        "drummer", "bomber",
        "strike", "intellect",
        "magus", "harvester",
        "golem", "dragon",
        "aegis_overlord", "titan",
    ]


def preset_control_max_hp_deck():
    return [
        "sprout", "sprout",
        "potion", "potion",
        "cleric", "cleric",
        "nova", "nova",
        "drummer", "bomber",
        "intellect", "intellect",
        "magus", "harvester",
        "golem", "golem",
        "lich", "meteor",
        "aegis_overlord", "aegis_overlord",
    ]


@st.cache_resource
def get_game_rooms():
    return {}


rooms = get_game_rooms()


def draw_cards(room, player_num, count):
    player = room["players"][player_num]
    for _ in range(count):
        if len(player.hand) >= MAX_HAND_SIZE:
            room["logs"].append(f"{player.name}'s hand is full (max {MAX_HAND_SIZE} cards)!")
            break
        if not player.deck:
            player.refill_deck()
            room["logs"].append(f"🔄 {player.name}'s deck ran out and was reshuffled!")
        drawn = player.deck.pop()
        player.hand.append(drawn)
        room["logs"].append(f"{player.name} drew {drawn.name}.")


def apply_max_hp_and_heal(player, max_hp_gain, heal_amount, logs, source_name):
    if max_hp_gain > 0:
        player.max_health += max_hp_gain
        logs.append(
            f"❤️‍🔥 {source_name} increased {player.name}'s Max Health by +{max_hp_gain} (now {player.max_health})!"
        )
    if heal_amount > 0:
        old_hp = player.health
        player.health = min(player.max_health, player.health + heal_amount)
        healed = player.health - old_hp
        logs.append(f"💚 {player.name} healed +{healed} HP ({player.health}/{player.max_health}).")


def trigger_special_move(room, player_num, card, timing="on_play"):
    sm = card.special_move
    if not sm:
        return

    player = room["players"][player_num]
    opp_num = 2 if player_num == 1 else 1
    opp = room["players"][opp_num]
    kind = sm["kind"]

    if timing == "on_play":
        if kind == "mana_discount_hand":
            if player.hand:
                target_card = random.choice(player.hand)
                old_cost = target_card.mana
                target_card.mana = max(0, target_card.mana - sm["val"])
                saved = old_cost - target_card.mana
                room["logs"].append(
                    f"⚡ Special Move ({sm['name']}): {target_card.name} cost reduced by {saved} (now {target_card.mana} Mana)!"
                )
        elif kind == "pounce_hero_if_empty":
            if not opp.board:
                opp.health -= sm["val"]
                room["logs"].append(
                    f"⚡ Special Move ({sm['name']}): {card.name} dealt {sm['val']} bonus damage to {opp.name}!"
                )
        elif kind == "rally_taunt":
            allies = [m for m in player.board if m.uid != card.uid]
            if allies:
                weakest = min(allies, key=lambda m: m.health)
                weakest.taunt = True
                weakest.taunt_active = random.random() < TAUNT_CHANCE
                room["logs"].append(
                    f"⚡ Special Move ({sm['name']}): {weakest.name} gained TAUNT!"
                )
        elif kind == "bonus_hero_if_heavy":
            if any(m.attack >= 5 for m in player.board):
                opp.health -= sm["val"]
                room["logs"].append(
                    f"⚡ Special Move ({sm['name']}): Heavy ally fueled +{sm['val']} extra damage to {opp.name}!"
                )
        elif kind == "raise_max_hp":
            apply_max_hp_and_heal(player, sm["val"], 0, room["logs"], sm["name"])

    elif timing == "on_death":
        if kind == "buff_strongest_ally" and player.board:
            strongest = max(player.board, key=lambda m: m.attack)
            strongest.attack += sm["val"]
            room["logs"].append(
                f"⚡ Special Move ({sm['name']}): {strongest.name} gained +{sm['val']} ATK (now {strongest.attack})!"
            )


def trigger_battlecry(room, player_num, minion):
    bc = minion.battlecry
    if not bc:
        return

    player = room["players"][player_num]
    opp_num = 2 if player_num == 1 else 1
    opp = room["players"][opp_num]
    kind = bc["kind"]

    if kind == "heal_hero":
        apply_max_hp_and_heal(player, 0, bc["val"], room["logs"], f"Battlecry ({minion.name})")
    elif kind == "dmg_enemy_hero":
        opp.health -= bc["val"]
        room["logs"].append(
            f"📣 Battlecry ({minion.name}): Dealt {bc['val']} damage to {opp.name}!"
        )
    elif kind == "buff_board":
        buffed = 0
        for m in player.board:
            if m.uid != minion.uid:
                m.attack += bc["atk"]
                m.health += bc["hp"]
                m.max_health += bc["hp"]
                buffed += 1
        if buffed > 0:
            room["logs"].append(
                f"📣 Battlecry ({minion.name}): Gave {buffed} friendly minion(s) +{bc['atk']}/+{bc['hp']}!"
            )
    elif kind == "draw":
        room["logs"].append(f"📣 Battlecry ({minion.name}): {player.name} draws {bc['val']} card(s)!")
        draw_cards(room, player_num, bc["val"])
    elif kind == "aoe_enemy_minions":
        for m in opp.board:
            m.health -= bc["val"]
        room["logs"].append(
            f"📣 Battlecry ({minion.name}): Dealt {bc['val']} damage to all {opp.name} minions!"
        )
        cleanup_dead_minions(room)


def trigger_deathrattle(room, owner_num, minion):
    dr = minion.deathrattle
    if not dr:
        return

    owner = room["players"][owner_num]
    opp_num = 2 if owner_num == 1 else 1
    opp = room["players"][opp_num]
    kind = dr["kind"]

    if kind == "draw":
        room["logs"].append(f"💀 Deathrattle ({minion.name}): {owner.name} draws {dr['val']} card(s)!")
        draw_cards(room, owner_num, dr["val"])
    elif kind == "aoe_all_minions":
        room["logs"].append(
            f"💀 Deathrattle ({minion.name}): Exploded for {dr['val']} damage to ALL minions!"
        )
        for p in (owner, opp):
            for m in p.board:
                m.health -= dr["val"]
        cleanup_dead_minions(room)
    elif kind == "heal_and_summon":
        apply_max_hp_and_heal(owner, 0, dr["val"], room["logs"], f"Deathrattle ({minion.name})")
        if len(owner.board) < MAX_BOARD_SIZE:
            token = CardInstance(dr["token"])
            owner.board.append(token)
            room["logs"].append(f"✨ {owner.name} summoned a {token.name}!")
    elif kind == "heal_hero":
        apply_max_hp_and_heal(owner, 0, dr["val"], room["logs"], f"Deathrattle ({minion.name})")
    elif kind == "dmg_enemy_hero":
        opp.health -= dr["val"]
        room["logs"].append(
            f"💀 Deathrattle ({minion.name}): Dealt {dr['val']} damage to {opp.name}!"
        )
        check_winner(room)
    elif kind == "summon_token":
        if len(owner.board) < MAX_BOARD_SIZE:
            token = CardInstance(dr["token"])
            owner.board.append(token)
            room["logs"].append(
                f"💀 Deathrattle ({minion.name}): Summoned a {token.name} ({token.attack}/{token.health})!"
            )


def cleanup_dead_minions(room):
    dead_queue = []
    for p_num in (1, 2):
        player = room["players"][p_num]
        if not player:
            continue
        alive = []
        for m in player.board:
            if m.health <= 0:
                room["logs"].append(f"⚰️ {m.name} ({player.name}) was destroyed.")
                dead_queue.append((p_num, m))
            else:
                alive.append(m)
        player.board = alive

    for owner_num, dead_minion in dead_queue:
        trigger_deathrattle(room, owner_num, dead_minion)
        trigger_special_move(room, owner_num, dead_minion, timing="on_death")


def start_turn(room, player_num):
    player = room["players"][player_num]
    if room["turn_count"] > 1:
        player.max_mana = min(10, player.max_mana + 1)
    player.mana = player.max_mana

    for minion in player.board:
        minion.can_attack = True
        minion.rush_only_minions = False

    # Taunt roll: each enemy Taunt only blocks attacks this turn with TAUNT_CHANCE
    opp = room["players"][2 if player_num == 1 else 1]
    if opp:
        for m in opp.board:
            if m.taunt:
                m.taunt_active = random.random() < TAUNT_CHANCE
                state = "HOLDS 🛡️" if m.taunt_active else "fails 💤"
                room["logs"].append(f"🛡️ {opp.name}'s {m.name} Taunt {state} this turn.")

    draw_cards(room, player_num, 1)


def use_bonus_mana(room, player_num):
    player = room["players"][player_num]
    if player_num == 2 and not player.bonus_mana_used and player.mana < 10:
        player.mana += 1
        player.bonus_mana_used = True
        room["logs"].append(f"✨ {player.name} activated +1 Bonus Mana!")


def check_winner(room):
    p1 = room["players"][1]
    p2 = room["players"][2]
    if p1 and p1.health <= 0 and p2 and p2.health <= 0:
        room["winner"] = "Draw"
        room["logs"].append("⚖️ Double knockout! Match ended in a draw.")
    elif p1 and p1.health <= 0:
        room["winner"] = p2.name
        room["logs"].append(f"🏆 {p2.name} wins NEXUS RUIN!")
    elif p2 and p2.health <= 0:
        room["winner"] = p1.name
        room["logs"].append(f"🏆 {p1.name} wins NEXUS RUIN!")


def play_card(room, player_num, card_idx, target_spec=None):
    player = room["players"][player_num]
    opp_num = 2 if player_num == 1 else 1
    opp = room["players"][opp_num]

    if card_idx < 0 or card_idx >= len(player.hand):
        return
    card = player.hand[card_idx]
    if card.mana > player.mana:
        return

    player.mana -= card.mana
    player.hand.pop(card_idx)

    if card.max_hp_gain > 0 and not (card.special_move and card.special_move["kind"] == "raise_max_hp"):
        apply_max_hp_and_heal(player, card.max_hp_gain, card.heal_amount, room["logs"], card.name)
    elif card.heal_amount > 0:
        apply_max_hp_and_heal(player, 0, card.heal_amount, room["logs"], card.name)

    if card.draw_count > 0:
        room["logs"].append(f"📚 {player.name} cast {card.name}!")
        draw_cards(room, player_num, card.draw_count)

    if card.aoe_minion_dmg > 0 or card.aoe_hero_dmg > 0:
        room["logs"].append(f"☄️ {player.name} cast {card.name}!")
        if card.aoe_minion_dmg > 0:
            for m in opp.board:
                m.health -= card.aoe_minion_dmg
            room["logs"].append(
                f"💥 {card.name} dealt {card.aoe_minion_dmg} damage to all {opp.name} minions!"
            )
            cleanup_dead_minions(room)
        if card.aoe_hero_dmg > 0:
            opp.health -= card.aoe_hero_dmg
            room["logs"].append(
                f"🔥 {card.name} dealt {card.aoe_hero_dmg} damage to {opp.name}!"
            )

    if card.damage_amount > 0 and target_spec:
        kind = target_spec[0]
        if kind == "hero":
            t_player = room["players"][target_spec[1]]
            t_player.health -= card.damage_amount
            room["logs"].append(
                f"⚡ {player.name}'s {card.name} hit {t_player.name} for {card.damage_amount} damage!"
            )
        elif kind == "minion":
            t_player = room["players"][target_spec[1]]
            t_uid = target_spec[2]
            for m in t_player.board:
                if m.uid == t_uid:
                    m.health -= card.damage_amount
                    room["logs"].append(
                        f"⚡ {player.name}'s {card.name} hit {m.name} for {card.damage_amount} damage!"
                    )
                    break
            cleanup_dead_minions(room)

    if card.card_type == "minion":
        if len(player.board) >= MAX_BOARD_SIZE:
            room["logs"].append(f"⚠️ {player.name}'s board is full (max {MAX_BOARD_SIZE} minions)!")
        else:
            card.can_attack = bool(card.rush)
            card.rush_only_minions = bool(card.rush)
            player.board.append(card)
            tags = []
            if card.taunt:
                tags.append("TAUNT")
            if card.rush:
                tags.append("RUSH")
            if card.battlecry:
                tags.append("BATTLECRY")
            if card.deathrattle:
                tags.append("DEATHRATTLE")
            if card.special_move:
                tags.append("SPECIAL")
            tag_str = f" [{' / '.join(tags)}]" if tags else ""
            room["logs"].append(f"🃏 {player.name} summoned {card.name}{tag_str}!")
            trigger_battlecry(room, player_num, card)
            trigger_special_move(room, player_num, card, timing="on_play")
    else:
        trigger_special_move(room, player_num, card, timing="on_play")

    check_winner(room)


def get_legal_attack_targets(attacker_minion, defender_player):
    if not attacker_minion.can_attack or attacker_minion.attack <= 0:
        return []

    enemy_taunts = [m for m in defender_player.board if m.taunt and m.taunt_active and m.health > 0]
    targets = []

    if enemy_taunts:
        for t in enemy_taunts:
            targets.append(("minion", t.uid))
        return targets

    for m in defender_player.board:
        targets.append(("minion", m.uid))

    if not attacker_minion.rush_only_minions:
        targets.append(("hero", None))

    return targets


def execute_attack(room, attacker_num, attacker_uid, target_type, target_uid=None):
    if room["winner"]:
        return

    defender_num = 2 if attacker_num == 1 else 1
    attacker = room["players"][attacker_num]
    defender = room["players"][defender_num]

    atk_minion = next((m for m in attacker.board if m.uid == attacker_uid), None)
    if not atk_minion or not atk_minion.can_attack:
        return

    legal = get_legal_attack_targets(atk_minion, defender)
    if (target_type, target_uid) not in legal:
        room["logs"].append("⚠️ Invalid target (check Taunt or Rush rules)!")
        return

    atk_minion.can_attack = False

    if target_type == "hero":
        defender.health -= atk_minion.attack
        room["logs"].append(
            f"⚔️ {atk_minion.name} attacked {defender.name} for {atk_minion.attack} damage!"
        )
    elif target_type == "minion":
        def_minion = next((m for m in defender.board if m.uid == target_uid), None)
        if not def_minion:
            return
        def_minion.health -= atk_minion.attack
        atk_minion.health -= def_minion.attack
        room["logs"].append(
            f"⚔️ {atk_minion.name} ({atk_minion.attack} ATK) clashed with {def_minion.name} ({def_minion.attack} ATK)!"
        )
        cleanup_dead_minions(room)

    check_winner(room)


def take_bot_turn(room):
    if room["winner"]:
        return

    bot = room["players"][2]
    opp = room["players"][1]
    diff = bot.difficulty

    if not bot.bonus_mana_used and bot.mana < 10:
        if diff == "Hard" and (bot.health <= 16 or sum(m.attack for m in opp.board) >= 6):
            use_bonus_mana(room, 2)
        elif diff == "Normal" and bot.health <= 14 and random.random() < 0.45:
            use_bonus_mana(room, 2)

    max_plays = {"Easy": 1, "Normal": 2, "Hard": 5}[diff]
    plays = 0

    while plays < max_plays and not room["winner"]:
        playable = [i for i, c in enumerate(bot.hand) if c.mana <= bot.mana]
        if not playable:
            break

        if diff == "Easy":
            idx = random.choice(playable)
            card = bot.hand[idx]
            target = None
            if card.damage_amount > 0:
                if opp.board:
                    m = random.choice(opp.board)
                    target = ("minion", 1, m.uid)
                else:
                    target = ("hero", 1)
            play_card(room, 2, idx, target)
            plays += 1
            if random.random() < 0.45:
                break
            continue

        smart_playable = [
            i
            for i in playable
            if not (bot.hand[i].heal_amount > 0 and bot.hand[i].card_type == "spell" and bot.health > bot.max_health - 5)
        ]
        pool = smart_playable if smart_playable else playable

        def score_card(c):
            score = c.attack + c.health + c.damage_amount * 2 + c.max_hp_gain
            score += c.aoe_minion_dmg * len(opp.board)
            if c.battlecry:
                if c.battlecry["kind"] == "buff_board":
                    score += len(bot.board) * 2
                elif c.battlecry["kind"] == "aoe_enemy_minions":
                    score += len(opp.board) * 2
                else:
                    score += 2
            if c.deathrattle:
                score += 2
            if c.special_move:
                score += 2
            if c.heal_amount and bot.health < bot.max_health - 6:
                score += c.heal_amount
            if c.draw_count > 0 and len(bot.hand) <= 5:
                score += 2
            return score

        if diff == "Normal" and random.random() < 0.35:
            idx = random.choice(pool)
        else:
            idx = max(pool, key=lambda i: score_card(bot.hand[i]))

        card = bot.hand[idx]
        target = None
        if card.damage_amount > 0:
            killable = [m for m in opp.board if m.health <= card.damage_amount]
            if killable and diff == "Hard":
                best_m = max(killable, key=lambda m: m.attack)
                target = ("minion", 1, best_m.uid)
            elif opp.board and diff == "Normal":
                m = random.choice(opp.board)
                target = ("minion", 1, m.uid)
            else:
                target = ("hero", 1)

        play_card(room, 2, idx, target)
        plays += 1

        if diff == "Normal" and random.random() < 0.25:
            break

    for minion in list(bot.board):
        if room["winner"]:
            break
        if minion not in bot.board or not minion.can_attack:
            continue
        if diff == "Easy" and random.random() < 0.4:
            continue

        targets = get_legal_attack_targets(minion, opp)
        if not targets:
            continue

        if diff == "Easy":
            t_type, t_uid = random.choice(targets)
            execute_attack(room, 2, minion.uid, t_type, t_uid)
            continue

        minion_targets = [
            next(m for m in opp.board if m.uid == uid)
            for t_type, uid in targets
            if t_type == "minion"
        ]
        can_hit_hero = ("hero", None) in targets

        if minion_targets:
            safe_targets = [
                m
                for m in minion_targets
                if not (
                    m.deathrattle
                    and m.deathrattle["kind"] == "aoe_all_minions"
                    and sum(1 for bm in bot.board if bm.health <= 2) >= 2
                )
            ]
            cand = safe_targets if (safe_targets and diff == "Hard") else minion_targets
            favorable = [
                m for m in cand if m.health <= minion.attack and minion.health > m.attack
            ]
            if favorable and diff == "Hard":
                chosen = max(favorable, key=lambda m: m.attack)
                execute_attack(room, 2, minion.uid, "minion", chosen.uid)
            elif can_hit_hero and opp.health <= minion.attack * len(bot.board):
                execute_attack(room, 2, minion.uid, "hero", None)
            else:
                chosen = max(cand, key=lambda m: m.attack)
                execute_attack(room, 2, minion.uid, "minion", chosen.uid)
        elif can_hit_hero:
            execute_attack(room, 2, minion.uid, "hero", None)


def switch_turn(room, to_num):
    """Give the turn to a player: bump turn counter, refresh mana, ready minions, draw."""
    room["turn"] = to_num
    if to_num == 1:
        room["turn_count"] += 1
    start_turn(room, to_num)


def end_turn(room, player_num):
    if room["winner"]:
        return
    defender_num = 2 if player_num == 1 else 1
    defender = room["players"][defender_num]

    switch_turn(room, defender_num)

    # Bot plays its whole turn immediately, then the turn goes BACK to the human.
    if defender.is_bot and not room["winner"]:
        take_bot_turn(room)
        if not room["winner"]:
            switch_turn(room, 1)


def init_room(room_code, p1_name, p1_deck, vs_bot=False, difficulty="Normal"):
    p1 = Player(p1_name, p1_deck, is_bot=False)
    draw_cards({"players": {1: p1, 2: None}, "logs": []}, 1, 3)

    p2 = None
    logs = [f"Room '{room_code}' created by {p1_name}. Waiting for Player 2..."]

    if vs_bot:
        p2 = Player(
            f"Bot ({difficulty}) 🤖",
            generate_random_deck() if difficulty != "Easy" else preset_balanced_deck(),
            is_bot=True,
            difficulty=difficulty,
        )
        draw_cards({"players": {1: p1, 2: p2}, "logs": []}, 2, 3)
        logs = [f"NEXUS RUIN started! {p1_name} vs. Bot ({difficulty}) 🤖."]

    rooms[room_code] = {
        "players": {1: p1, 2: p2},
        "turn": 1,
        "turn_count": 1,
        "logs": logs,
        "winner": None,
        "vs_bot": vs_bot,
        "difficulty": difficulty,
    }
    start_turn(rooms[room_code], 1)


def join_room(room_code, p2_name, p2_deck):
    room = rooms[room_code]
    p2 = Player(p2_name, p2_deck, is_bot=False)
    room["players"][2] = p2
    draw_cards(room, 2, 4)
    room["logs"].append(
        f"{p2_name} joined with 4 opening cards + 1 Bonus Mana! {room['players'][1].name} goes first."
    )


# --- SESSION STATE INIT ---
if "selected_deck" not in st.session_state:
    st.session_state.selected_deck = preset_balanced_deck()
if "room_code" not in st.session_state:
    st.session_state.room_code = None
if "player_num" not in st.session_state:
    st.session_state.player_num = None
if "selected_attacker_uid" not in st.session_state:
    st.session_state.selected_attacker_uid = None
if "lobby_view" not in st.session_state:
    st.session_state.lobby_view = "lobby"
if "show_in_game_deck_builder" not in st.session_state:
    st.session_state.show_in_game_deck_builder = False
if "saved_decks" not in st.session_state:
    st.session_state.saved_decks = {}


def deck_to_code(deck):
    return ",".join(deck)


def code_to_deck(code):
    """Turns a pasted deck code into a list of card ids. Returns (deck, error)."""
    ids = [x.strip() for x in code.replace("\n", ",").split(",") if x.strip()]
    if not ids:
        return None, "That deck code is empty."
    valid = {c["id"] for c in COLLECTIBLE_CARDS}
    bad = sorted({i for i in ids if i not in valid})
    if bad:
        return None, f"Unknown card id(s): {', '.join(bad)}"
    if len(ids) > DECK_SIZE:
        return None, f"A deck can have at most {DECK_SIZE} cards (code has {len(ids)})."
    too_many = sorted({i for i in ids if ids.count(i) > MAX_COPIES})
    if too_many:
        return None, f"Max {MAX_COPIES} copies per card. Too many of: {', '.join(too_many)}"
    return ids, None


def render_saved_decks(in_match=False):
    saved = st.session_state.saved_decks
    deck = st.session_state.selected_deck

    with st.expander(f"💾 Saved Decks ({len(saved)})", expanded=False):
        # --- Save current deck ---
        c_name, c_save = st.columns([3, 1])
        name = c_name.text_input(
            "Deck name",
            key=f"save_name_{in_match}",
            placeholder="Name your deck (e.g. Control Deck)",
            label_visibility="collapsed",
        )
        if c_save.button(
            "💾 Save Deck",
            key=f"save_btn_{in_match}",
            use_container_width=True,
            disabled=not deck,
        ):
            clean = name.strip()
            if not clean:
                st.warning("Give your deck a name first.")
            else:
                existed = clean in saved
                saved[clean] = list(deck)
                st.toast(f"{'Updated' if existed else 'Saved'} deck '{clean}' ({len(deck)}/{DECK_SIZE}).", icon="💾")

        # --- Saved decks list ---
        if not saved:
            st.caption("No saved decks yet. Build a deck, name it, and press Save.")
        for deck_name, deck_ids in list(saved.items()):
            col_txt, col_load, col_del = st.columns([4, 1, 1])
            status = "✅" if len(deck_ids) == DECK_SIZE else "⚠️"
            col_txt.write(f"{status} **{deck_name}** — {len(deck_ids)}/{DECK_SIZE} cards")
            if col_load.button("Load", key=f"load_{deck_name}_{in_match}", use_container_width=True):
                st.session_state.selected_deck = list(deck_ids)
                st.toast(f"Loaded '{deck_name}'.", icon="📂")
                st.rerun()
            if col_del.button("Delete", key=f"del_{deck_name}_{in_match}", use_container_width=True):
                del saved[deck_name]
                st.rerun()

        # --- Deck code: copy to keep a deck after closing the page ---
        st.divider()
        st.caption("**Deck code** — copy it to keep a deck forever (saved decks reset if you refresh the page).")
        if deck:
            st.code(deck_to_code(deck), language=None)
        code_in = st.text_input(
            "Paste a deck code",
            key=f"code_in_{in_match}",
            placeholder="Paste a deck code here",
            label_visibility="collapsed",
        )
        if st.button("📥 Load From Code", key=f"code_btn_{in_match}"):
            new_deck, err = code_to_deck(code_in)
            if err:
                st.error(err)
            else:
                st.session_state.selected_deck = new_deck
                st.toast(f"Loaded deck from code ({len(new_deck)}/{DECK_SIZE}).", icon="📥")
                st.rerun()


def render_deck_builder(in_match=False):
    st.header("🃏 Card Selection — Build Your 20-Card Deck")
    st.caption(f"🛡️ Taunt only works {int(TAUNT_CHANCE * 100)}% of the time (re-rolled every turn), and Taunt cards cost +{TAUNT_PRICE_INCREASE} Mana.")
    if in_match:
        st.info("Changes you make here save to your deck for your next match.")
    deck = st.session_state.selected_deck
    count = len(deck)

    top_a, top_b, top_c, top_d = st.columns([2, 1, 1, 1])
    top_a.progress(
        min(1.0, count / DECK_SIZE),
        text=f"Deck Size: {count} / {DECK_SIZE} cards (Max Hand: {MAX_HAND_SIZE})",
    )
    if top_b.button("⚖️ Balanced", key=f"pre_bal_{in_match}", use_container_width=True):
        st.session_state.selected_deck = preset_balanced_deck()
        st.rerun()
    if top_c.button("🛡️ Max HP", key=f"pre_hp_{in_match}", use_container_width=True):
        st.session_state.selected_deck = preset_control_max_hp_deck()
        st.rerun()
    if top_d.button("🎲 Random", key=f"pre_rnd_{in_match}", use_container_width=True):
        st.session_state.selected_deck = generate_random_deck()
        st.rerun()

    if st.button("🧹 Clear Deck", key=f"clr_dk_{in_match}"):
        st.session_state.selected_deck = []
        st.rerun()

    render_saved_decks(in_match)

    if count < DECK_SIZE:
        st.warning(
            f"Add **{DECK_SIZE - count}** more card(s) to lock in a legal deck (max {MAX_COPIES} copies per card)."
        )
    else:
        st.success("✅ Deck complete (20/20)!")

    with st.expander(f"📋 Your Current Deck ({count}/{DECK_SIZE})", expanded=False):
        if not deck:
            st.write("No cards selected yet.")
        else:
            unique_ids = sorted(set(deck), key=lambda cid: CARD_BY_ID[cid]["mana"])
            for cid in unique_ids:
                c_info = CARD_BY_ID[cid]
                copies = deck.count(cid)
                col_txt, col_rm = st.columns([5, 1])
                col_txt.write(f"**{c_info['name']}** ({c_info['mana']} Mana) × {copies}")
                if col_rm.button("Remove", key=f"rm_{cid}_{in_match}"):
                    st.session_state.selected_deck.remove(cid)
                    st.rerun()

    st.subheader("Card Library")
    for row_start in range(0, len(COLLECTIBLE_CARDS), 3):
        cols = st.columns(3)
        for offset in range(3):
            idx = row_start + offset
            if idx >= len(COLLECTIBLE_CARDS):
                continue
            card = COLLECTIBLE_CARDS[idx]
            cid = card["id"]
            in_deck = deck.count(cid)
            with cols[offset]:
                with st.container(border=True):
                    badge = "✨ Spell" if card["type"] == "spell" else "⚔️ Minion"
                    st.markdown(f"**{card['name']}** — 💎 {card['mana']}")
                    st.caption(f"{badge} • {card['role']}")
                    if card["type"] == "minion":
                        kw = []
                        if card["taunt"]:
                            kw.append("🛡️ Taunt")
                        if card["rush"]:
                            kw.append("⚡ Rush")
                        if card["battlecry"]:
                            kw.append("📣 Battlecry")
                        if card["deathrattle"]:
                            kw.append("💀 Deathrattle")
                        if card["special_move"]:
                            kw.append(f"⚡ {card['special_move']['name']}")
                        kw_txt = f" | {' • '.join(kw)}" if kw else ""
                        st.write(f"⚔️ {card['atk']} / ❤️ {card['hp']}{kw_txt}")
                    else:
                        effects = []
                        if card["max_hp_gain"]:
                            effects.append(f"+{card['max_hp_gain']} Max HP")
                        if card["heal"]:
                            effects.append(f"+{card['heal']} HP")
                        if card["dmg"]:
                            effects.append(f"{card['dmg']} Target Dmg")
                        if card["aoe_m"]:
                            effects.append(f"{card['aoe_m']} AoE Minion Dmg")
                        if card["aoe_h"]:
                            effects.append(f"{card['aoe_h']} AoE Hero Dmg")
                        if card["draw"]:
                            effects.append(f"Draw {card['draw']}")
                        if card["special_move"]:
                            effects.append(f"Special: {card['special_move']['name']}")
                        st.write(" • ".join(effects) if effects else "Spell")

                    if card["special_move"]:
                        st.caption(f"⚡ Move: {card['special_move']['desc']}")

                    can_add = len(deck) < DECK_SIZE and in_deck < MAX_COPIES
                    if st.button(
                        f"+ Add ({in_deck}/{MAX_COPIES})",
                        key=f"add_{cid}_{in_match}",
                        disabled=not can_add,
                        use_container_width=True,
                    ):
                        st.session_state.selected_deck.append(cid)
                        st.rerun()


def render_deck_screen():
    """Full-page deck screen opened from the match top bar."""
    top_a, top_b = st.columns([4, 1])
    top_a.title("🃏 Your Deck")
    if top_b.button("⬅️ Back to Match", type="primary", use_container_width=True):
        st.session_state.show_in_game_deck_builder = False
        st.rerun()
    render_deck_builder(in_match=True)


def render_lobby():
    st.title("🔥 NEXUS RUIN")
    deck_ready = len(st.session_state.selected_deck) == DECK_SIZE

    nav1, nav2 = st.columns(2)
    with nav1:
        if st.button(
            "⚔️ Arena Lobby",
            type="primary" if st.session_state.lobby_view == "lobby" else "secondary",
            use_container_width=True,
        ):
            st.session_state.lobby_view = "lobby"
            st.rerun()
    with nav2:
        if st.button(
            f"🃏 Card Selection ({len(st.session_state.selected_deck)}/{DECK_SIZE})",
            type="primary" if st.session_state.lobby_view == "deck" else "secondary",
            use_container_width=True,
        ):
            st.session_state.lobby_view = "deck"
            st.rerun()

    st.divider()

    if st.session_state.lobby_view == "deck":
        render_deck_builder(in_match=False)
        return

    if not deck_ready:
        st.error(
            f"Your deck has {len(st.session_state.selected_deck)}/{DECK_SIZE} cards. Click **🃏 Card Selection** above or load a starter deck below."
        )
        if st.button("⚖️ Load Balanced 20-Card Deck"):
            st.session_state.selected_deck = preset_balanced_deck()
            st.rerun()
        return

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("🤖 Solo vs. Bot")
        solo_name = st.text_input("Your Name", value="Player 1", key="s_name")
        difficulty = st.selectbox("Bot Difficulty", ["Easy", "Normal", "Hard"], index=1)
        if st.button("Start Bot Match", type="primary", use_container_width=True):
            code = f"NR_BOT_{random.randint(1000, 9999)}"
            init_room(
                code,
                solo_name or "Player 1",
                st.session_state.selected_deck,
                vs_bot=True,
                difficulty=difficulty,
            )
            st.session_state.room_code = code
            st.session_state.player_num = 1
            st.session_state.selected_attacker_uid = None
            st.session_state.show_in_game_deck_builder = False
            st.rerun()

    with col2:
        st.subheader("🌐 Host Multiplayer")
        p1_name = st.text_input("Your Name", value="Player 1", key="c_name")
        new_code = st.text_input("Room Code", value="NEXUS", key="c_code").upper().strip()
        if st.button("Create Room", use_container_width=True):
            if new_code in rooms:
                st.error("Room code already exists!")
            elif new_code and p1_name:
                init_room(
                    new_code,
                    p1_name,
                    st.session_state.selected_deck,
                    vs_bot=False,
                )
                st.session_state.room_code = new_code
                st.session_state.player_num = 1
                st.session_state.selected_attacker_uid = None
                st.session_state.show_in_game_deck_builder = False
                st.rerun()

    with col3:
        st.subheader("🤝 Join Friend")
        p2_name = st.text_input("Your Name", value="Player 2", key="j_name")
        join_code = st.text_input("Enter Room Code", key="j_code").upper().strip()
        if st.button("Join Room", use_container_width=True):
            if join_code not in rooms:
                st.error("Room not found!")
            elif rooms[join_code]["players"][2] is not None:
                st.error("That room is already full!")
            elif p2_name:
                join_room(join_code, p2_name, st.session_state.selected_deck)
                st.session_state.room_code = join_code
                st.session_state.player_num = 2
                st.session_state.selected_attacker_uid = None
                st.session_state.show_in_game_deck_builder = False
                st.rerun()


def format_minion_keywords(m, show_taunt_state=False):
    kw = []
    if m.taunt:
        if show_taunt_state:
            kw.append("🛡️ TAUNT (ACTIVE)" if m.taunt_active else "💤 TAUNT (inactive)")
        else:
            kw.append("🛡️ TAUNT")
    if m.rush:
        kw.append("⚡ RUSH")
    if m.battlecry:
        kw.append("📣 BATTLECRY")
    if m.deathrattle:
        kw.append("💀 DEATHRATTLE")
    if m.special_move:
        kw.append(f"⚡ {m.special_move['name'].upper()}")
    return " • ".join(kw)


def render_arena_body(room_code, p_num, opp_num, room, me, opp):
    if opp is None:
        st.info(f"⏳ Waiting for a friend to join room code: **{room_code}**")
        return

    if room["winner"]:
        if room["winner"] == "Draw":
            st.warning("⚖️ Match ended in a Draw!")
        elif room["winner"] == me.name:
            st.success(f"🏆 VICTORY! {me.name} conquered NEXUS RUIN!")
            if st.session_state.get("balloons_room") != room_code:
                st.session_state.balloons_room = room_code
                st.balloons()
        else:
            st.error(f"💀 DEFEAT! {opp.name} won the match.")
        if st.button("Return to Lobby", type="primary"):
            if room_code in rooms:
                del rooms[room_code]
            st.session_state.room_code = None
            st.session_state.player_num = None
            st.session_state.selected_attacker_uid = None
            st.session_state.show_in_game_deck_builder = False
            st.session_state.lobby_view = "lobby"
            st.rerun()
        return

    is_my_turn = room["turn"] == p_num

    st.markdown(
        f"### 😈 {opp.name} — ❤️ {opp.health}/{opp.max_health} HP | 💎 {opp.mana}/{opp.max_mana} Mana | 🃏 {len(opp.hand)}/{MAX_HAND_SIZE} cards | 📚 {len(opp.deck)} deck"
    )

    selected_atk = next(
        (m for m in me.board if m.uid == st.session_state.selected_attacker_uid and m.can_attack),
        None,
    )
    legal_targets = (
        get_legal_attack_targets(selected_atk, opp) if (is_my_turn and selected_atk) else []
    )

    if is_my_turn and selected_atk and ("hero", None) in legal_targets:
        if st.button(f"🎯 Attack {opp.name} Hero with {selected_atk.name} ({selected_atk.attack} ATK)"):
            execute_attack(room, p_num, selected_atk.uid, "hero", None)
            st.session_state.selected_attacker_uid = None
            st.rerun()

    if opp.board:
        cols = st.columns(len(opp.board))
        for idx, m in enumerate(opp.board):
            with cols[idx]:
                with st.container(border=True):
                    st.markdown(f"**{m.name}**")
                    kw_str = format_minion_keywords(m, show_taunt_state=True)
                    if kw_str:
                        st.caption(kw_str)
                    if m.deathrattle:
                        st.caption(f"💀 {m.deathrattle['text']}")
                    st.write(f"⚔️ {m.attack} | ❤️ {m.health}")
                    if is_my_turn and selected_atk and ("minion", m.uid) in legal_targets:
                        if st.button(
                            f"⚔️ Attack {m.name}",
                            key=f"atk_m_{m.uid}",
                            use_container_width=True,
                        ):
                            execute_attack(room, p_num, selected_atk.uid, "minion", m.uid)
                            st.session_state.selected_attacker_uid = None
                            st.rerun()
    else:
        st.caption("*Opponent board is empty*")

    st.divider()

    with st.expander("📜 Battle Log", expanded=True):
        for entry in reversed(room["logs"][-6:]):
            st.write(entry)

    st.divider()

    st.markdown(
        f"### 🛡️ {me.name} (You) — ❤️ {me.health}/{me.max_health} HP | 💎 {me.mana}/{me.max_mana} Mana | 🃏 {len(me.hand)}/{MAX_HAND_SIZE} hand | 📚 {len(me.deck)} deck"
    )
    if me.board:
        cols = st.columns(len(me.board))
        for idx, m in enumerate(me.board):
            with cols[idx]:
                with st.container(border=True):
                    st.markdown(f"**{m.name}**")
                    kw_str = format_minion_keywords(m)
                    if kw_str:
                        st.caption(kw_str)
                    if m.deathrattle:
                        st.caption(f"💀 {m.deathrattle['text']}")
                    st.write(f"⚔️ {m.attack} | ❤️ {m.health}")
                    if is_my_turn and m.can_attack:
                        is_sel = st.session_state.selected_attacker_uid == m.uid
                        btn_txt = "✅ Selected" if is_sel else "🎯 Select to Attack"
                        if st.button(btn_txt, key=f"sel_{m.uid}", use_container_width=True):
                            st.session_state.selected_attacker_uid = None if is_sel else m.uid
                            st.rerun()
                    elif is_my_turn:
                        st.caption("💤 Ready next turn" if not m.rush else "⚡ Rush used")
    else:
        st.caption("*Your board is empty*")

    st.markdown(f"#### Your Hand ({len(me.hand)}/{MAX_HAND_SIZE})")
    if is_my_turn:
        st.write("🟢 **Your Turn!** Play cards, command ready minions to attack, then end your turn.")
        if p_num == 2 and not me.bonus_mana_used and me.mana < 10:
            if st.button("✨ Spend +1 Bonus Mana (One-Time Catch-Up)"):
                use_bonus_mana(room, p_num)
                st.rerun()
    else:
        st.write(f"⏳ **Waiting for {opp.name}...**")

    if me.hand:
        hand_cols = st.columns(min(4, len(me.hand)))
        for i, card in enumerate(me.hand):
            col = hand_cols[i % min(4, len(me.hand))]
            with col:
                with st.container(border=True):
                    badge = "✨ Spell" if card.card_type == "spell" else "⚔️ Minion"
                    st.markdown(f"**{card.name}** — 💎 {card.mana}")
                    st.caption(f"{badge} • {card.role}")
                    if card.card_type == "minion":
                        st.write(f"⚔️ {card.attack} / ❤️ {card.health}")
                    else:
                        if card.heal_amount:
                            st.write(f"💚 Heal: +{card.heal_amount} HP")
                        if card.damage_amount:
                            st.write(f"⚡ Damage: {card.damage_amount}")
                        if card.aoe_minion_dmg or card.aoe_hero_dmg:
                            st.write(f"☄️ AoE: {card.aoe_minion_dmg} minion / {card.aoe_hero_dmg} hero")
                        if card.draw_count:
                            st.write(f"📚 Draw: {card.draw_count}")
                    if card.special_move:
                        st.caption(f"⚡ {card.special_move['name']}: {card.special_move['desc']}")

                    can_afford = is_my_turn and (me.mana >= card.mana)
                    if card.damage_amount > 0 and can_afford:
                        target_choices = [f"Enemy Hero ({opp.name})"] + [
                            f"Minion: {m.name} ({m.attack}/{m.health})" for m in opp.board
                        ]
                        picked = st.selectbox(
                            "Target",
                            target_choices,
                            key=f"tgt_{card.uid}",
                            label_visibility="collapsed",
                        )
                        if st.button(
                            "Cast on Target",
                            key=f"play_{card.uid}",
                            use_container_width=True,
                        ):
                            if picked.startswith("Enemy Hero"):
                                play_card(room, p_num, i, ("hero", opp_num))
                            else:
                                m_idx = target_choices.index(picked) - 1
                                play_card(room, p_num, i, ("minion", opp_num, opp.board[m_idx].uid))
                            st.rerun()
                    else:
                        label = "Cast" if card.card_type == "spell" else "Summon"
                        if st.button(
                            label,
                            key=f"play_{card.uid}",
                            disabled=not can_afford,
                            use_container_width=True,
                        ):
                            play_card(room, p_num, i, None)
                            st.rerun()


def arena_view(room_code, p_num):
    """Draws the whole match screen. Re-reads the live room on EVERY call so that
    multiplayer auto-refresh sees the opponent joining, turn changes, etc."""
    room = rooms.get(room_code)
    if not room:
        st.rerun()
        return

    opp_num = 2 if p_num == 1 else 1
    me = room["players"][p_num]
    opp = room["players"][opp_num]
    is_my_turn = room["turn"] == p_num if opp else False

    top_a, top_b, top_c = st.columns([3, 1, 1])
    mode_str = (
        f"Solo vs. Bot ({room['difficulty']})"
        if room["vs_bot"]
        else f"Room: **{room_code}**"
    )
    top_a.caption(f"🔥 **NEXUS RUIN** | {mode_str} | Turn {room['turn_count']}")
    if top_b.button(
        f"🃏 Deck ({len(st.session_state.selected_deck)}/{DECK_SIZE})",
        key="btn_open_deck",
        use_container_width=True,
    ):
        st.session_state.show_in_game_deck_builder = True
        st.rerun()
    if top_c.button("Leave Match", use_container_width=True):
        # Remove the room for bot matches, or if the host leaves before anyone joined
        if room_code in rooms and (room["vs_bot"] or (p_num == 1 and opp is None)):
            del rooms[room_code]
        st.session_state.room_code = None
        st.session_state.player_num = None
        st.session_state.selected_attacker_uid = None
        st.session_state.show_in_game_deck_builder = False
        st.rerun()

    render_arena_body(room_code, p_num, opp_num, room, me, opp)

    if opp is not None and not room["winner"]:
        st.write("")
        act_c1, act_c2 = st.columns([2, 1])
        with act_c1:
            if st.button(
                "⏭️ End Turn & Attack",
                type="primary",
                disabled=not is_my_turn,
                use_container_width=True,
            ):
                st.session_state.selected_attacker_uid = None
                end_turn(room, p_num)
                st.rerun()
        with act_c2:
            if st.button(
                f"🃏 Open Deck Screen ({len(st.session_state.selected_deck)}/{DECK_SIZE})",
                key="btn_open_deck_bottom",
                use_container_width=True,
            ):
                st.session_state.show_in_game_deck_builder = True
                st.rerun()


def render_arena():
    room_code = st.session_state.room_code
    p_num = st.session_state.player_num

    room = rooms.get(room_code)
    if not room:
        st.warning("Room closed.")
        return

    # Separate deck screen replaces the arena while open
    if st.session_state.show_in_game_deck_builder:
        render_deck_screen()
        return

    if room.get("vs_bot"):
        arena_view(room_code, p_num)
    else:
        # The ENTIRE arena lives in the fragment so both players see live updates
        @st.fragment(run_every=2)
        def live_arena():
            arena_view(room_code, p_num)

        live_arena()


# --- ENTRY ROUTING ---
if not st.session_state.room_code or st.session_state.room_code not in rooms:
    render_lobby()
else:
    render_arena()
