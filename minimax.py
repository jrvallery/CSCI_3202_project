from mancala import Mancala


def heuristic(game: Mancala, maximizer: int) -> int:
    p1_score = game.board[game.p1_mancala_index]
    p2_score = game.board[game.p2_mancala_index]

    if maximizer == 1:
        return p1_score - p2_score
    return p2_score - p1_score


def terminal(game: Mancala, maximizer: int) -> int | None:
    p1_pits = game.board[game.p1_pits_index[0] : game.p1_pits_index[1] + 1]
    p2_pits = game.board[game.p2_pits_index[0] : game.p2_pits_index[1] + 1]

    p1_pit_sum = sum(p1_pits)
    p2_pit_sum = sum(p2_pits)

    # Game isn't over if both sides still have stones
    if p1_pit_sum != 0 and p2_pit_sum != 0:
        return None

    # Game over: each player banks their remaining stones
    p1_score = game.board[game.p1_mancala_index] + p1_pit_sum
    p2_score = game.board[game.p2_mancala_index] + p2_pit_sum

    if p1_score == p2_score:
        return 0
    winner = 1 if p1_score > p2_score else 2
    return 100 if winner == maximizer else -100


def minimax(game: Mancala, depth_limit: int, depth: int = 0, alpha: int = -100000, beta: int = 100000, prune: bool = False, maximizer: int = 1) -> int:
    #Base Case
    score = terminal(game, maximizer)
    if score != None: return score
    if depth >= depth_limit: return heuristic(game, maximizer)

    #Maximizer turn
    if game.current_player == maximizer:
        bestScore = -1000000
        i = 1
        while i <= game.pits_per_player:
            if not game.valid_move(i):
                i+= 1
                continue
            
            state = game.save_state()
            try:
                game.play(i)
                score = minimax(game, depth_limit, depth=depth + 1, alpha=alpha, beta=beta, prune=prune, maximizer=maximizer)
            finally:
                game.restore_state(state)
            bestScore = max(score, bestScore)

            alpha = max(alpha, bestScore)
            if prune and beta <= alpha: 
                break

            i += 1
        return bestScore
    
    #Minimizer turn
    else:
        bestScore = 1000000
        i = 1
        while i <= game.pits_per_player:
            if not game.valid_move(i):
                i += 1
                continue

            state = game.save_state()
            try:
                game.play(i)
                score = minimax(game, depth_limit, depth=depth + 1, alpha=alpha, beta=beta, prune=prune, maximizer=maximizer)
            finally:
                game.restore_state(state)
            bestScore = min(score, bestScore)

            beta = min(beta,bestScore)
            if prune and beta <= alpha:
                break

            i += 1
        return bestScore