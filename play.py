import asyncio

# create a player user and a simple bot over a random singles battle
from poke_env.player import ForfeitBattleOrder, Player, SimpleHeuristicsPlayer

from coach import ask_llm, build_prompt, game_summary
from voice import speak

class TerminalPlayer(Player):
    """
    Class to let user play game through interacting with the coach via terminal
    """
    async def choose_move(self, battle):
        """
        Show the battle, display advice, prompt user to enter a move

        Args:
            battle: The poke-env object

        Returns:
            The move (or 'forfeit' if forfeiting the game)
        """
        # delay for 5 seconds to let the animation play out, then the tts will play
        await asyncio.sleep(5)

        if battle.turn <= 1:
            print(f"\nSpectate battle at: http://localhost:8000/{battle.battle_tag}")

        print("\n" + "-" * 50)
        print(game_summary(battle))

        # list every option for the user
        options = []
        labels = []
        for move in battle.available_moves:
            options.append(move)
            labels.append(move.id)
        for p in battle.available_switches:
            options.append(p)
            labels.append("switch to " + p.species)

        for i in range(len(labels)):
            print(f"    {i + 1}. {labels[i]}")

        # respond to the user until an action is chosen through inputting a number or entering 'forfeit'
        question = "What should I do this turn?"
        while True:
            prompt = build_prompt(battle, question)
            answer = await asyncio.to_thread(ask_llm, prompt)
            print("\nCOACH:", answer)
            await asyncio.to_thread(speak, answer)

            pick = await asyncio.to_thread(input, "\nUser: ")

            # user enters a valid digit
            if pick.isdigit() and 1 <= int(pick) <= len(options):
                choice = options[int(pick) - 1]
                return self.create_order(choice)

            # forfeit the game and close
            if pick == "forfeit":
                return ForfeitBattleOrder()

            # anything else is a question for the coach
            question = pick


async def main():
    me = TerminalPlayer(battle_format="gen9randombattle")
    await me.battle_against(SimpleHeuristicsPlayer(battle_format="gen9randombattle"))
    print("\nYou won!" if me.n_won_battles else "\nYou lost.")


asyncio.run(main())
