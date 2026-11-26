from simulator import simulate_ab_vs_random, simulate_minimax_vs_random, simulate_random_vs_random
from mancala import Mancala

game_rr = Mancala(6,4)
wins_rr, ties_rr, turns_rr, continuations_rr, game_times_rr = simulate_random_vs_random(game_rr)

game_mr = Mancala(6,4)
wins_rr, ties_rr, turns_rr, continuations_rr, game_times_rr = simulate_random_vs_random(game_rr)