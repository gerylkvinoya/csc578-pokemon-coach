# necessary functionality for the coach
from dotenv import load_dotenv

# import groq and load the API key from the .env file
from groq import Groq
load_dotenv()

def _mon(p, show_moves=False):
    """
    Describe a single pokemon in one line of text for the coach

    Args:
        pokemon: The poke-env Pokemon object
        show_moves: If the pokemon's moves should be included

    Returns:
        A string with the pokemon's species, types, HP, status, item, ability, and moves
    """
    if p is None:
        return "(empty)"

    # types
    if len(p.types) == 1:
        types = p.types[0].name.title()
    else:
        types = f"{p.types[0].name.title()}/{p.types[1].name.title()}"

    # status (burn, poisoned, paralyzed, etc.)
    if p.status:
        status = f", {p.status.name}"
    else:
        status = ""

    # item, if any
    if p.item and p.item != "unknown_item":
        item = f", item: {p.item}"
    else:
        item = ""

    # ability
    if p.ability:
        ability = f", ability: {p.ability}"
    else:
        ability = ""

    # list pokemon's moves
    if show_moves and p.moves:
        moves = ", moves: " + " ".join(p.moves)
    else:
        moves = ""

    return f"{p.species} [{types}] ({round(p.current_hp_fraction * 100)}%{status}{item}{ability}{moves})"


def game_summary(battle):
    """
    Summarize the current state of the battle

    Args:
        battle: The poke-env object

    Returns:
        A string with an entire summary of the battle state
    """
    # user bench of every pokemon that isn't active and hasn't fainted
    user_bench = []
    for p in battle.team.values():
        if not p.active and not p.fainted:
            user_bench.append(_mon(p, show_moves=True))

    # opponent bench of only the pokemon they have revealed so far
    opponent_bench = []
    for p in battle.opponent_team.values():
        if not p.active and not p.fainted:
            opponent_bench.append(_mon(p))

    # valid moves the user's active pokemon can use this turn
    moves = []
    for move in battle.available_moves:
        moves.append(move.id)

    lines = [
        f"Turn {battle.turn}",
        "My active: " + _mon(battle.active_pokemon),
        "Opponent active: " + _mon(battle.opponent_active_pokemon),
        "My bench: " + ("; ".join(user_bench) or "none"),
        "Opponent bench (revealed): " + ("; ".join(opponent_bench) or "none"),
        "Can use: " + (", ".join(moves) or "none (must switch)"),
    ]

    return "\n\n".join(lines)

def battle_history(battle):
    """
    List move/switch/faint that has happened

    Args:
        battle: The poke-env object

    Returns:
        A string with the play-by-play of the battle
    """
    
    def owner(ident):
        """
        Label a pokemon as the user's or the opponent's
        """
        side, name = ident.split(": ")

        if battle.player_role in side:
            return "My " + name
        
        return "Opponent's " + name

    
    lines = ["Battle events:"]
    for message in battle._replay_data:
        # skip if no msg type
        if len(message) < 2:
            continue

        msg_type = message[1]

        # turn number
        if msg_type == "turn":
            lines.append(f"Turn {message[2]}:")

        # pokemon using a move
        elif msg_type == "move":
            lines.append(f"  {owner(message[2])} used {message[3]}")

        # swapping in a pokemon
        elif msg_type == "switch" or msg_type == "drag":
            lines.append(f"  {owner(message[2])} switched in")

        # pokemon faint
        elif msg_type == "faint":
            lines.append(f"  {owner(message[2])} fainted")
    return "\n".join(lines)



def build_prompt(battle, question="What should I do this turn?"):
    """
    Build the prompt that's sent to the llm

    Args:
        battle: The poke-env object
        question: The player's default "question" for the coach (defaulted to "What should I do this turn?")

    Returns:
        The full prompt with the coach instructions, battle information, and question
    """
    history = battle_history(battle)
    summary = game_summary(battle)

    # instructions for how the coach should answer
    instructions = (
        "You are a competitive Pokemon battle coach, answer in 1-3 short sentences. "
        "Only the moves under 'Can use' are possible this turn (a Choice item locks the Pokemon into one move). "
        "Only recommend moves and switches listed below."
    )

    return f"{instructions}\n\n{history}\n\n{summary}\n\nPlayer asks: {question}"


def ask_llm(prompt):
    """
    Send a prompt to gpt-oss-120b on Groq

    Args:
        prompt: The prompt to send

    Returns:
        The model's response
    """
    reply = Groq().chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        reasoning_effort="low",
    )

    return reply.choices[0].message.content
