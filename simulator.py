import random
import time

from mancala import Mancala
from minimax import minimax


def choose_move(game: Mancala, depth_limit: int, maximizer: int, prune: bool) -> int | None:
    best_move = None
    best_score = -100000
    alpha = -100000

    for i in range(1, game.pits_per_player + 1):
        if not game.valid_move(i):
            continue

        state = game.save_state()
        try:
            game.play(i)
            score = minimax(game, depth_limit, prune=prune, alpha=alpha, maximizer=maximizer)
        finally:
            game.restore_state(state)
        if score > best_score: 
            best_score = score
            best_move = i
        alpha = max(alpha, best_score)
    return best_move

 
def simulate_random_vs_random(
        game: Mancala, 
        number_of_games: int = 100, 
        seed: int = 109
    ) -> tuple[dict[int, int], int, dict[int, int], dict[int, int], list[int]]:
    
    random.seed(seed)
    wins = {1: 0, 2: 0}
    ties = 0
    turns = {1: 0, 2: 0}
    continuations = {1: 0, 2: 0}
    game_times = []
    for game_number in range(number_of_games):
        start = time.perf_counter()
        safety_counter = 0
        while not game.winning_eval():
            safety_counter += 1
            if safety_counter > 10000:
                raise RuntimeError(f'Game {game_number + 1} did not terminate')

            player = game.current_player
            pit = game.random_move_generator()
            if pit is None:
                raise RuntimeError('No valid move in a non-terminal game')
            moves_before = len(game.moves)
            game.play(pit)

            if len(game.moves) > moves_before:
                turns[player] += 1
                if not game.winning_eval() and game.current_player == player:
                    continuations[player] += 1

        p1_score = game.board[game.p1_mancala_index]
        p2_score = game.board[game.p2_mancala_index]
        if p1_score > p2_score:
            wins[1] += 1
        elif p2_score > p1_score:
            wins[2] += 1
        else:
            ties += 1
        end = time.perf_counter()
        game_times.append(end - start)
    return wins, ties, turns, continuations, game_times


def simulate_minimax_vs_random(
        game: Mancala, 
        number_of_games: int = 100, 
        seed: int = 109, 
        depth_limit: int = 2, 
        maximizer: int = 1
    ) -> tuple[dict[int, int], int, dict[int, int], dict[int, int], list[int]]:

    random.seed(seed)
    wins = {1: 0, 2: 0}
    ties = 0
    turns = {1: 0, 2: 0}
    continuations = {1: 0, 2: 0}
    game_times = []
    for game_number in range(number_of_games):
        start = time.perf_counter()
        safety_counter = 0
        while not game.winning_eval():
            safety_counter += 1
            if safety_counter > 10000:
                raise RuntimeError(f'Game {game_number + 1} did not terminate')

            player = game.current_player
            if player == maximizer: 
                pit = choose_move(game=game, depth_limit=depth_limit, maximizer=maximizer, prune=False)
            else:
                pit = game.random_move_generator()

            if pit is None:
                raise RuntimeError('No valid move in a non-terminal game')
            moves_before = len(game.moves)
            game.play(pit)

            if len(game.moves) > moves_before:
                turns[player] += 1
                if not game.winning_eval() and game.current_player == player:
                    continuations[player] += 1

        p1_score = game.board[game.p1_mancala_index]
        p2_score = game.board[game.p2_mancala_index]
        if p1_score > p2_score:
            wins[1] += 1
        elif p2_score > p1_score:
            wins[2] += 1
        else:
            ties += 1
        end = time.perf_counter()
        game_times.append(end - start)

    return wins, ties, turns, continuations, game_times


def simulate_ab_vs_random(
        game: Mancala, 
        number_of_games: int = 100, 
        seed: int = 109, 
        depth_limit: int = 2, 
        maximizer: int = 1
    ) -> tuple[dict[int, int], int, dict[int, int], dict[int, int], list[int]]:

    random.seed(seed)
    wins = {1: 0, 2: 0}
    ties = 0
    turns = {1: 0, 2: 0}
    continuations = {1: 0, 2: 0}
    game_times = []
    for game_number in range(number_of_games):
        start = time.perf_counter()
        safety_counter = 0
        while not game.winning_eval():
            safety_counter += 1
            if safety_counter > 10000:
                raise RuntimeError(f'Game {game_number + 1} did not terminate')

            player = game.current_player
            if player == maximizer: 
                pit = choose_move(game=game, depth_limit=depth_limit, maximizer=maximizer, prune=True)
            else:
                pit = game.random_move_generator()

            if pit is None:
                raise RuntimeError('No valid move in a non-terminal game')
            moves_before = len(game.moves)
            game.play(pit)

            if len(game.moves) > moves_before:
                turns[player] += 1
                if not game.winning_eval() and game.current_player == player:
                    continuations[player] += 1

        p1_score = game.board[game.p1_mancala_index]
        p2_score = game.board[game.p2_mancala_index]
        if p1_score > p2_score:
            wins[1] += 1
        elif p2_score > p1_score:
            wins[2] += 1
        else:
            ties += 1

        end = time.perf_counter()
        game_times.append(end - start)

    return wins, ties, turns, continuations, game_times