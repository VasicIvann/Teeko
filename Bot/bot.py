import random

class Bot:
    def __init__(self, player, board, pieces, difficulty):
        self.player = player  # 'O' (joueur contrôlé par le bot)
        self.board = board
        self.pieces = pieces
        self.difficulty = difficulty
        self.opponent = 'X'

    def placement_bot(self):
        if self.difficulty == "facile":
            return self.placement_easy()
        elif self.difficulty == "intermédiaire":
            return self.placement_intermediate()
        elif self.difficulty == "difficile":
            return self.placement_hard()

    def placement_easy(self):
        empty_positions = [(i, j) for i in range(5) for j in range(5) if self.board[i][j] == ' ']
        return random.choice(empty_positions) if empty_positions else None

    def placement_intermediate(self):
        return self.best_move(depth=1)

    def placement_hard(self):
        return self.best_move(depth=4)

    def movement_bot(self):
        if self.difficulty == "facile":
            return self.movement_easy()
        elif self.difficulty == "intermédiaire":
            return self.movement_intermediate()
        elif self.difficulty == "difficile":
            return self.movement_hard()

    def movement_easy(self):
        possible_moves = [
            (x, y, i, j)
            for x, y in self.pieces[self.player]
            for i in range(max(0, x - 1), min(5, x + 2))
            for j in range(max(0, y - 1), min(5, y + 2))
            if self.board[i][j] == ' '
        ]
        return random.choice(possible_moves) if possible_moves else None

    def movement_intermediate(self):
        return self.best_move(depth=1, move_type="movement")

    def movement_hard(self):
        return self.best_move(depth=3, move_type="movement")

    def best_move(self, depth, move_type="placement"):
        best_score = float('-inf')
        best_action = None

        # Generate possible actions
        actions = (
            [(i, j) for i in range(5) for j in range(5) if self.board[i][j] == ' ']
            if move_type == "placement" else
            [
                (x, y, i, j)
                for x, y in self.pieces[self.player]
                for i in range(max(0, x - 1), min(5, x + 2))
                for j in range(max(0, y - 1), min(5, y + 2))
                if self.board[i][j] == ' '
            ]
        )

        # Check for immediate winning move
        for action in actions:
            if move_type == "placement":
                x, y = action
                self.board[x][y] = self.player
            else:
                x, y, i, j = action
                self.board[x][y], self.board[i][j] = ' ', self.player
                self.pieces[self.player].remove((x, y))
                self.pieces[self.player].append((i, j))

            if self.check_win() == self.player:
                # Undo changes and immediately return the winning move
                if move_type == "placement":
                    self.board[x][y] = ' '
                else:
                    self.board[x][y], self.board[i][j] = self.player, ' '
                    self.pieces[self.player].remove((i, j))
                    self.pieces[self.player].append((x, y))
                return action

            # Undo changes
            if move_type == "placement":
                self.board[x][y] = ' '
            else:
                self.board[x][y], self.board[i][j] = self.player, ' '
                self.pieces[self.player].remove((i, j))
                self.pieces[self.player].append((x, y))

        # Explore moves using minimax
        for action in actions:
            if move_type == "placement":
                x, y = action
                self.board[x][y] = self.player
            else:
                x, y, i, j = action
                self.board[x][y], self.board[i][j] = ' ', self.player
                self.pieces[self.player].remove((x, y))
                self.pieces[self.player].append((i, j))

            # Evaluate the board state using minimax
            score = self.minimax(depth - 1, is_maximizing=False, alpha=float('-inf'), beta=float('inf'))

            # Undo changes
            if move_type == "placement":
                self.board[x][y] = ' '
            else:
                self.board[x][y], self.board[i][j] = self.player, ' '
                self.pieces[self.player].remove((i, j))
                self.pieces[self.player].append((x, y))

            # Update the best action if a better score is found
            if score > best_score:
                best_score = score
                best_action = action

        return best_action

    def minimax(self, depth, is_maximizing, alpha, beta):
        winner = self.check_win()
        if winner:
            return 1000 if winner == self.player else -1000  # Augmentation de la valeur de victoire
        if depth == 0:
            return self.evaluate_board()

        if is_maximizing:
            max_eval = float('-inf')
            # Simuler les placements ET les mouvements
            if len(self.pieces[self.player]) < 4:  # Phase de placement
                moves = [(i, j) for i in range(5) for j in range(5) if self.board[i][j] == ' ']
                for x, y in moves:
                    self.board[x][y] = self.player
                    self.pieces[self.player].append((x, y))
                    eval = self.minimax(depth - 1, False, alpha, beta)
                    self.board[x][y] = ' '
                    self.pieces[self.player].remove((x, y))
                    max_eval = max(max_eval, eval)
                    alpha = max(alpha, eval)
                    if beta <= alpha:
                        break
            else:  # Phase de mouvement
                for x, y in self.pieces[self.player]:
                    for i in range(max(0, x - 1), min(5, x + 2)):
                        for j in range(max(0, y - 1), min(5, y + 2)):
                            if self.board[i][j] == ' ':
                                self.board[x][y], self.board[i][j] = ' ', self.player
                                self.pieces[self.player].remove((x, y))
                                self.pieces[self.player].append((i, j))
                                eval = self.minimax(depth - 1, False, alpha, beta)
                                self.board[x][y], self.board[i][j] = self.player, ' '
                                self.pieces[self.player].remove((i, j))
                                self.pieces[self.player].append((x, y))
                                max_eval = max(max_eval, eval)
                                alpha = max(alpha, eval)
                                if beta <= alpha:
                                    break
            return max_eval
        else:
            min_eval = float('inf')
            # Même chose pour l'adversaire
            if len(self.pieces[self.opponent]) < 4:
                moves = [(i, j) for i in range(5) for j in range(5) if self.board[i][j] == ' ']
                for x, y in moves:
                    self.board[x][y] = self.opponent
                    self.pieces[self.opponent].append((x, y))
                    eval = self.minimax(depth - 1, True, alpha, beta)
                    self.board[x][y] = ' '
                    self.pieces[self.opponent].remove((x, y))
                    min_eval = min(min_eval, eval)
                    beta = min(beta, eval)
                    if beta <= alpha:
                        break
            else:
                for x, y in self.pieces[self.opponent]:
                    for i in range(max(0, x - 1), min(5, x + 2)):
                        for j in range(max(0, y - 1), min(5, y + 2)):
                            if self.board[i][j] == ' ':
                                self.board[x][y], self.board[i][j] = ' ', self.opponent
                                self.pieces[self.opponent].remove((x, y))
                                self.pieces[self.opponent].append((i, j))
                                eval = self.minimax(depth - 1, True, alpha, beta)
                                self.board[x][y], self.board[i][j] = self.opponent, ' '
                                self.pieces[self.opponent].remove((i, j))
                                self.pieces[self.opponent].append((x, y))
                                min_eval = min(min_eval, eval)
                                beta = min(beta, eval)
                                if beta <= alpha:
                                    break
            return min_eval

    def evaluate_board(self):
        score = 0
        score += self.evaluate_alignments(self.player) 
        score -= self.evaluate_alignments(self.opponent)
        for x in range(5):
            for y in range(5):
                if self.board[x][y] == self.player and 1 <= x <= 3 and 1 <= y <= 3:
                    score += 2
        return score

    def evaluate_alignments(self, player):
        points = 0
        for i in range(5):
            for j in range(2):
                points += self.score_line([self.board[i][j + k] for k in range(4)], player)
                points += self.score_line([self.board[j + k][i] for k in range(4)], player)
        for i in range(2):
            for j in range(2):
                points += self.score_line([self.board[i + k][j + k] for k in range(4)], player)
                points += self.score_line([self.board[i + 3 - k][j + k] for k in range(4)], player)
        for i in range(4):
            for j in range(4):
                square = [
                    self.board[i][j], self.board[i + 1][j],
                    self.board[i][j + 1], self.board[i + 1][j + 1]
                ]
                if square.count(player) == 4:
                    points += 50
        return points

    def score_line(self, line, player):
        count = line.count(player)
        if count == 4:
            return 100
        elif count == 3 and line.count(' ') == 1:
            return 20
        elif count == 2 and line.count(' ') == 2:
            return 5
        return 0

    def check_win(self):
        for i in range(5):
            for j in range(2):
                if (
                    self.board[i][j] != ' ' and
                    self.board[i][j] == self.board[i][j + 1] == self.board[i][j + 2] == self.board[i][j + 3]
                ):
                    return self.board[i][j]
                if (
                    self.board[j][i] != ' ' and
                    self.board[j][i] == self.board[j + 1][i] == self.board[j + 2][i] == self.board[j + 3][i]
                ):
                    return self.board[j][i]
        for i in range(2):
            for j in range(2):
                if (
                    self.board[i][j] != ' ' and
                    self.board[i][j] == self.board[i + 1][j + 1] == self.board[i + 2][j + 2] == self.board[i + 3][j + 3]
                ):
                    return self.board[i][j]
                if (
                    self.board[i + 3][j] != ' ' and
                    self.board[i + 3][j] == self.board[i + 2][j + 1] == self.board[i + 1][j + 2] == self.board[i][j + 3]
                ):
                    return self.board[i + 3][j]
        for i in range(4):
            for j in range(4):
                if (
                    self.board[i][j] != ' ' and
                    self.board[i][j] == self.board[i + 1][j] == self.board[i][j + 1] == self.board[i + 1][j + 1]
                ):
                    return self.board[i][j]
        return None
