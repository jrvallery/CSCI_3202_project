import argparse
import random

from mancala import Mancala
from simulator import choose_move


def read_human_move(game: Mancala) -> int | None:
    valid_moves = [
        pit
        for pit in range(1, game.pits_per_player + 1)
        if game.valid_move(pit)
    ]

    while True:
        try:
            choice = input(
                f"Choose a pit {valid_moves} (or enter q to quit): "
            ).strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return None

        if choice in {"q", "quit", "exit"}:
            return None

        try:
            pit = int(choice)
        except ValueError:
            print("Please enter a pit number or q.")
            continue

        if pit in valid_moves:
            return pit

        print(f"Pit {pit} is not available. Choose one of {valid_moves}.")


def announce_result(game: Mancala, human_player: int) -> None:
    human_score_index = (
        game.p1_mancala_index if human_player == 1 else game.p2_mancala_index
    )
    ai_score_index = (
        game.p2_mancala_index if human_player == 1 else game.p1_mancala_index
    )
    human_score = game.board[human_score_index]
    ai_score = game.board[ai_score_index]

    print(f"Final score — You: {human_score}, Minimax: {ai_score}")
    if human_score > ai_score:
        print("You win!")
    elif ai_score > human_score:
        print("Minimax wins.")
    else:
        print("It's a tie.")


def play_human_vs_minimax(
    human_player: int = 1,
    depth_limit: int = 4,
    seed: int = 109,
) -> None:
    random.seed(seed)
    game = Mancala(6, 4)
    ai_player = 2 if human_player == 1 else 1

    print("Mancala: Human vs. Minimax")
    print(f"You are Player {human_player}; minimax is Player {ai_player}.")
    print("Pit numbers are shown beside each row of the board.")

    while not game.winning_eval():
        game.display_board()
        player = game.current_player

        if player == human_player:
            pit = read_human_move(game)
            if pit is None:
                print("Game ended by player.")
                return
            print(f"You chose pit {pit}.")
        else:
            print("Minimax is thinking...")
            pit = choose_move(game, depth_limit, ai_player, prune=False)
            if pit is None:
                raise RuntimeError("Minimax found no legal move in a non-terminal game")
            print(f"Minimax chose pit {pit}.")

        game.play(pit)
        if not game.winning_eval() and game.current_player == player:
            who = "You get" if player == human_player else "Minimax gets"
            print(f"{who} another turn!")

    print("\nGame over!")
    game.display_board()
    announce_result(game, human_player)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Play Mancala against a depth-limited minimax opponent."
    )
    parser.add_argument(
        "--player",
        type=int,
        choices=(1, 2),
        default=1,
        help="human player number (default: 1)",
    )
    parser.add_argument(
        "--depth",
        type=int,
        default=4,
        help="minimax search depth (default: 4)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=109,
        help="random seed used for reproducibility (default: 109)",
    )
    args = parser.parse_args()
    if args.depth < 1:
        parser.error("--depth must be at least 1")
    return args


if __name__ == "__main__":
    arguments = parse_args()
    play_human_vs_minimax(
        human_player=arguments.player,
        depth_limit=arguments.depth,
        seed=arguments.seed,
    )
