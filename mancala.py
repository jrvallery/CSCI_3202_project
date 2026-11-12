import random

random.seed(109)

class Mancala:
    def __init__(self, pits_per_player: int = 6, stones_per_pit: int = 4) -> None:
        """
        The constructor for the Mancala class defines several instance variables:

        pits_per_player: This variable stores the number of pits each player has.
        stones_per_pit: It represents the number of stones each pit contains at the start of any game.
        board: This data structure is responsible for managing the Mancala board.
        current_player: This variable takes the value 1 or 2, as it's a two-player game, indicating which player's turn it is.
        moves: This is a list used to store the moves made by each player. It's structured in the format (current_player, chosen_pit).
        p1_pits_index: A list containing two elements representing the start and end indices of player 1's pits in the board data structure.
        p2_pits_index: Similar to p1_pits_index, it contains the start and end indices for player 2's pits on the board.
        p1_mancala_index and p2_mancala_index: These variables hold the indices of the Mancala pits on the board for players 1 and 2, respectively.
        """
        self.pits_per_player = pits_per_player
        self.board = [stones_per_pit] * ((pits_per_player+1) * 2)  # Initialize each pit with stones_per_pit number of stones 
        self.players = 2
        self.current_player = 1
        self.moves = []
        self.p1_pits_index = [0, self.pits_per_player-1]
        self.p1_mancala_index = self.pits_per_player
        self.p2_pits_index = [self.pits_per_player+1, len(self.board)-1-1]
        self.p2_mancala_index = len(self.board)-1
        
        # Zeroing the Mancala for both players
        self.board[self.p1_mancala_index] = 0
        self.board[self.p2_mancala_index] = 0


    def save_state(self) -> tuple[list[int], int, list[tuple[int, int]]]:
        return self.board.copy(), self.current_player, self.moves.copy()


    def restore_state(self, state: tuple[list[int], int, list[tuple[int, int]]]) -> None:
        board, current_player, moves = state
        self.board = board
        self.current_player = current_player
        self.moves = moves


    def display_board(self) -> None:
        """
        Displays the board in a user-friendly format
        """
        player_1_pits = self.board[self.p1_pits_index[0]: self.p1_pits_index[1]+1]
        player_1_mancala = self.board[self.p1_mancala_index]
        player_2_pits = self.board[self.p2_pits_index[0]: self.p2_pits_index[1]+1]
        player_2_mancala = self.board[self.p2_mancala_index]

        print('P1               P2')
        print(f'     ____{player_2_mancala}____     ')
        for i in range(self.pits_per_player):
            if i == self.pits_per_player - 1:
                print(
                    f'{i + 1} -> |_{player_1_pits[i]}_|_'
                    f'{player_2_pits[-(i + 1)]}_| <- {self.pits_per_player - i}'
                )
            else:
                print(
                    f'{i + 1} -> | {player_1_pits[i]} | '
                    f'{player_2_pits[-(i + 1)]} | <- {self.pits_per_player - i}'
                )
            
        print(f'         {player_1_mancala}         ')
        
        turn = 'P1' if self.current_player == 1 else 'P2'
        print('Turn: ' + turn)
        print()  # blank line between boards


    def get_idx(self, pit: int) -> int:
        if self.current_player == 1:
            idx = pit - 1
        else:
            idx = self.p2_pits_index[0] + pit - 1
        return idx
    
    def valid_move(self, pit: int) -> bool:
        """
        Function to check if the pit chosen by the current_player is a valid move.
        """
        if pit < 1 or pit > self.pits_per_player:
            return False

        idx = self.get_idx(pit)

        return self.board[idx] != 0
        
    def random_move_generator(self) -> int | None:
        """
        Function to generate random valid moves with non-empty pits for the random player
        """
        
        valid_moves = []

        for pit in range(1, self.pits_per_player + 1):
            if self.valid_move(pit):
                valid_moves.append(pit)

        if len(valid_moves) == 0:
            return None

        return random.choice(valid_moves)

    
    def on_mancala(self, idx: int) -> bool:
        return (
            self.current_player == 1 and idx == self.p1_mancala_index
        ) or (
            self.current_player == 2 and idx == self.p2_mancala_index
        )
        
    def play(self, pit: int) -> list[int]:
        """
        This function simulates a single move made by the current player using their selected pit (1-indexed).
        Do these checks in this order:
            1. If the game is already over (winning_eval() returns True), print "GAME OVER" and take no further action.
            2. Otherwise, if the chosen pit is not a valid move for the current player, print "INVALID MOVE" and take no action.
               The current player stays the same.
            3. Otherwise, distribute the stones according to the Mancala rules, including captures, and add
               (current_player, pit) to self.moves.
    
            Finally, apply the continuation rule: if the last stone landed in the current player's own mancala,
            the same player moves again; otherwise switch the current player so the other player takes their turn.
            If the move ends the game, there is no extra turn.
    
        Returns the board (self.board).
        """

        if self.winning_eval() == True:
            print("GAME OVER")  
            return self.board

        if not self.valid_move(pit):
            print("INVALID MOVE")
            return self.board

        idx = self.get_idx(pit)
        next_player = 2 if self.current_player == 1 else 1

        # Save player before the move is made
        player = self.current_player

        # Add move to move history
        self.moves.append((self.current_player, pit))

        count = self.board[idx]

        self.board[idx] = 0
        idx += 1

        while count > 0:

            if idx >= len(self.board):
                idx = 0

            # Player 1 skips Player 2's Mancala
            if self.current_player == 1 and idx == self.p2_mancala_index:
                idx += 1

                if idx >= len(self.board):
                    idx = 0

                continue

            # Player 2 skips Player 1's Mancala
            if self.current_player == 2 and idx == self.p1_mancala_index:
                idx += 1

                if idx >= len(self.board):
                    idx = 0

                continue
        
            self.board[idx] += 1
            count -= 1

            if count == 0:
                break

            idx += 1


        # Capture rule for Player 1
        if (
            player == 1
            and self.p1_pits_index[0] <= idx <= self.p1_pits_index[1]
            and self.board[idx] == 1
        ):
            opposite_idx = 2 * self.pits_per_player - idx

            self.board[self.p1_mancala_index] += self.board[idx]
            self.board[self.p1_mancala_index] += self.board[opposite_idx]

            self.board[idx] = 0
            self.board[opposite_idx] = 0

        # Capture rule for Player 2
        if (
            player == 2
            and self.p2_pits_index[0] <= idx <= self.p2_pits_index[1]
            and self.board[idx] == 1
        ):
            opposite_idx = 2 * self.pits_per_player - idx

            self.board[self.p2_mancala_index] += self.board[idx]
            self.board[self.p2_mancala_index] += self.board[opposite_idx]

            self.board[idx] = 0
            self.board[opposite_idx] = 0


        # Check if the move ended the game
        if self.winning_eval() == True:
            return self.board


        # Current player gets another turn if the last stone landed in their Mancala
        if self.on_mancala(idx):
            return self.board

        self.current_player = next_player

        return self.board



    def winning_eval(self) -> bool:
        """
        Function to verify if the game board has reached the winning state.
        Hint: If either of the players' pits are all empty, then it is considered a winning state.
        When the game is over, move any stones left on a player's side into that player's mancala.

        Returns True if the game is over and False otherwise (always a bool, never None or the winner).
        To report the winner, compare the two mancalas after winning_eval() returns True.
        """
        player_1_pits = self.board[self.p1_pits_index[0]: self.p1_pits_index[1]+1]
        player_2_pits = self.board[self.p2_pits_index[0]: self.p2_pits_index[1]+1]

        p1_pit_sum = 0
        p2_pit_sum = 0

        for i in range(self.pits_per_player): 
            p1_pit_sum += player_1_pits[i]

        for i in range(self.pits_per_player): 
            p2_pit_sum += player_2_pits[i]

        if p1_pit_sum == 0:

            self.board[self.p2_mancala_index] += p2_pit_sum

            for i in range(self.p2_pits_index[0], self.p2_pits_index[1] + 1):
                self.board[i] = 0

            return True
    
        if p2_pit_sum == 0:

            self.board[self.p1_mancala_index] += p1_pit_sum

            for i in range(self.p1_pits_index[0], self.p1_pits_index[1] + 1):
                self.board[i] = 0

            return True
         
        return False