from mancala import Mancala
from simulator import simulate_ab_vs_random

game = Mancala(6,4)
game.board =  [7,7,1,0,2,0,5,0,9,9,1,1,2,4]

print(simulate_ab_vs_random(game, depth_limit=1))