import tkinter as tk
from tkinter import messagebox
from Bot.bot import Bot

class Teeko:
    def __init__(self):
        # Définition des dimensions constantes
        self.WINDOW_WIDTH = 600
        self.WINDOW_HEIGHT = 700
        self.BUTTON_SIZE = 80  # Taille fixe pour les boutons du plateau
        self.window = tk.Tk()
        self.window.withdraw()  # Cache la fenêtre principale au démarrage

        # Initialisation du jeu
        self.board = [[' ' for _ in range(5)] for _ in range(5)]
        self.current_player = 'X'
        self.phase = 'placement'
        self.pieces = {'X': [], 'O': []}
        self.selected_piece = None
        self.player_names = {}

        # Indicateur de chargement
        self.loading_label = None
        self.loading_dots = 0
        self.loading_after_id = None

        # Initialisation des paramètres de jeu
        self.gamemode = self.choose_gamemode()
        if self.gamemode == "bot":
            self.difficulty = self.choose_difficulty()
            self.get_player_name_bot()  # Demande le nom du joueur en mode bot
            self.player_names['O'] = "Bot"  # Le joueur O est toujours le bot
            self.bot = Bot('O', self.board, self.pieces, self.difficulty)
        else:
            self.difficulty = None
            self.bot = None
            self.get_player_names_1v1()  # Demande les noms des deux joueurs en mode 1v1

        self.window.deiconify()  # Réaffiche la fenêtre principale
        self.window.title("Teeko")

        # Centre la fenêtre sur l'écran
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = (screen_width - self.WINDOW_WIDTH) // 2
        y = (screen_height - self.WINDOW_HEIGHT) // 2
        self.window.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}+{x}+{y}")

        # Couleurs pour les joueurs
        self.colors = {
            'X': '#FF6B6B',  # Rouge pour joueur X
            'O': '#4ECDC4'  # Bleu pour joueur O
        }
        # Couleurs pour la sélection
        self.selected_colors = {
            'X': '#FF9999',  # Rouge plus clair pour la sélection
            'O': '#7EDCD4'  # Bleu plus clair pour la sélection
        }

        # Création du cadre principal
        self.main_frame = tk.Frame(self.window, width=self.WINDOW_WIDTH, height=self.WINDOW_HEIGHT)
        self.main_frame.pack_propagate(False)  # Empêche le redimensionnement automatique
        self.main_frame.pack(expand=True)

        # Création de la barre de menu
        self.menu_bar = tk.Menu(self.window)
        self.window.config(menu=self.menu_bar)
        self.menu_bar.add_command(label="Règles du jeu", command=self.show_rules)

        # Étiquette pour le statut du jeu dans un cadre fixe
        self.status_frame = tk.Frame(self.main_frame, height=50)
        self.status_frame.pack(fill=tk.X, pady=(20, 10))
        self.status_frame.pack_propagate(False)  # Maintient la hauteur fixe

        initial_player_name = self.player_names[self.current_player]
        self.status_label = tk.Label(
            self.status_frame,
            text=f"Tour de {initial_player_name} - Phase de placement",
            font=('Arial', 14)
        )
        self.status_label.pack(side=tk.LEFT, padx=20)

        # Création du label de chargement
        self.loading_label = tk.Label(
            self.status_frame,
            text="",
            font=('Arial', 12),
            fg='#666666'
        )
        self.loading_label.pack(side=tk.RIGHT, padx=20)

        # Création du plateau de jeu dans un cadre fixe
        self.board_frame = tk.Frame(self.main_frame)
        self.board_frame.pack(pady=20)

        # Création des boutons avec taille fixe
        self.buttons = []
        for i in range(5):
            row = []
            for j in range(5):
                button = tk.Button(
                    self.board_frame,
                    width=4,  # Largeur en caractères
                    height=2,  # Hauteur en caractères
                    command=lambda x=i, y=j: self.handle_click(x, y)
                )
                button.grid(row=i, column=j, padx=2, pady=2)
                # Force la taille en pixels
                button.config(width=8, height=4)  # Ajusté pour une meilleure apparence
                row.append(button)
            self.buttons.append(row)

        # Bouton pour recommencer dans un cadre fixe
        self.restart_frame = tk.Frame(self.main_frame, height=50)
        self.restart_frame.pack(fill=tk.X, pady=20)
        self.restart_frame.pack_propagate(False)

        self.restart_button = tk.Button(
            self.restart_frame,
            text="Nouvelle Partie",
            command=self.restart_game,
            font=('Arial', 12)
        )
        self.restart_button.pack()

    def show_loading(self):
        """Affiche l'animation de chargement"""
        if self.loading_after_id:  # Annule l'animation précédente si elle existe
            self.window.after_cancel(self.loading_after_id)
        
        self.loading_dots = (self.loading_dots % 3) + 1
        dots = "." * self.loading_dots
        self.loading_label.config(text=f"Bot réfléchit{dots}")
        self.loading_after_id = self.window.after(500, self.show_loading)

    def hide_loading(self):
        """Cache l'animation de chargement"""
        if self.loading_after_id:
            self.window.after_cancel(self.loading_after_id)
            self.loading_after_id = None
        self.loading_label.config(text="")

    def get_player_name_bot(self):
        """Demande le nom du joueur en mode bot"""
        name = tk.StringVar()

        def set_name():
            if name.get().strip():  # Vérifie que le nom n'est pas vide
                self.player_names['X'] = name.get().strip()
                name_window.destroy()
            else:
                messagebox.showwarning("Attention", "Veuillez entrer un nom.")

        name_window = tk.Toplevel()
        name_window.title("Nom du joueur")
        name_window.geometry("600x500")

        # Centre la fenêtre
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = (screen_width - self.WINDOW_WIDTH) // 2
        y = (screen_height - self.WINDOW_HEIGHT) // 2
        self.window.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}+{x}+{y}")

        label = tk.Label(
            name_window,
            text="Entrez votre nom :",
            font=("Arial", 12)
        )
        label.pack(pady=10)

        entry = tk.Entry(name_window, textvariable=name)
        entry.pack(pady=10)

        button = tk.Button(
            name_window,
            text="Valider",
            command=set_name
        )
        button.pack(pady=10)

        self.window.wait_window(name_window)
    
    def get_player_names_1v1(self):
        """Demande les noms des deux joueurs en mode 1v1"""
        names = {'X': tk.StringVar(), 'O': tk.StringVar()}

        def set_names():
            if names['X'].get().strip() and names['O'].get().strip():
                self.player_names['X'] = names['X'].get().strip()
                self.player_names['O'] = names['O'].get().strip()
                names_window.destroy()
            else:
                messagebox.showwarning("Attention", "Veuillez entrer les deux noms.")

        names_window = tk.Toplevel()
        names_window.title("Noms des joueurs")
        names_window.geometry("600x500")

        # Centre la fenêtre
        screen_width = names_window.winfo_screenwidth()
        screen_height = names_window.winfo_screenheight()
        x = (screen_width - 600) // 2
        y = (screen_height - 500) // 2
        names_window.geometry(f"+{x}+{y}")

        # Joueur X
        label_x = tk.Label(
            names_window,
            text="Nom du Joueur 1 (Rouge) :",
            font=("Arial", 12)
        )
        label_x.pack(pady=5)

        entry_x = tk.Entry(names_window, textvariable=names['X'])
        entry_x.pack(pady=5)

        # Joueur O
        label_o = tk.Label(
            names_window,
            text="Nom du Joueur 2 (Bleu) :",
            font=("Arial", 12)
        )
        label_o.pack(pady=5)

        entry_o = tk.Entry(names_window, textvariable=names['O'])
        entry_o.pack(pady=5)

        button = tk.Button(
            names_window,
            text="Valider",
            command=set_names
        )
        button.pack(pady=10)

        self.window.wait_window(names_window)

    def update_status_label(self):
        """Met à jour l'étiquette de statut avec les noms des joueurs"""
        phase_text = "déplacement" if self.phase == 'deplacement' else "placement"
        current_player_name = self.player_names[self.current_player]
        self.status_label.configure(
            text=f"Tour de {current_player_name} - Phase de {phase_text}"
        )

    def declare_winner(self, winner):
        """Affiche un message pour le gagnant avec son nom"""
        winner_name = self.player_names[winner]
        answer = messagebox.askyesno(
            "Fin de la partie",
            f"{winner_name} a gagné !\nVoulez-vous recommencer une nouvelle partie ?"
        )
        if answer:
            self.restart_game()
        else:
            self.window.quit()

    def choose_gamemode(self):
        """Affiche une fenêtre pour choisir le mode de jeu."""
        gamemode = tk.StringVar()
        
        def set_mode(mode):
            gamemode.set(mode)
            mode_window.destroy()

        mode_window = tk.Toplevel()
        mode_window.title("Choix du mode de jeu")
        # Taille fixe pour la fenêtre de choix
        mode_window.geometry("600x500")
        mode_window.resizable(False, False)
        
        # Centre la fenêtre
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = (screen_width - self.WINDOW_WIDTH) // 2
        y = (screen_height - self.WINDOW_HEIGHT) // 2
        self.window.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}+{x}+{y}")

        label = tk.Label(
            mode_window,
            text="Choisissez un mode de jeu :",
            font=("Arial", 14),
            pady=20
        )
        label.pack()

        button_1v1 = tk.Button(
            mode_window,
            text="1v1",
            font=("Arial", 12),
            command=lambda: set_mode("1v1"),
            width=15,  # Largeur fixe
            height=2   # Hauteur fixe
        )
        button_1v1.pack(pady=10)

        button_bot = tk.Button(
            mode_window,
            text="Contre un bot",
            font=("Arial", 12),
            command=lambda: set_mode("bot"),
            width=15,  # Largeur fixe
            height=2   # Hauteur fixe
        )
        button_bot.pack(pady=10)

        self.window.wait_window(mode_window)
        return gamemode.get()

    def choose_difficulty(self):
        """Affiche une fenêtre pour choisir la difficulté du bot."""
        difficulty = tk.StringVar()

        def set_difficulty(level):
            difficulty.set(level)
            difficulty_window.destroy()

        difficulty_window = tk.Toplevel()
        difficulty_window.title("Choix de la difficulté")
        difficulty_window.geometry("600x500")

        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = (screen_width - self.WINDOW_WIDTH) // 2
        y = (screen_height - self.WINDOW_HEIGHT) // 2
        self.window.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}+{x}+{y}")

        label = tk.Label(
            difficulty_window,
            text="Choisissez la difficulté du bot :",
            font=("Arial", 14),
            pady=20
        )
        label.pack()

        for level in ["facile", "intermédiaire", "difficile"]:
            button = tk.Button(
                difficulty_window,
                text=level.capitalize(),
                font=("Arial", 12),
                command=lambda l=level: set_difficulty(l)
            )
            button.pack(pady=5)

        self.window.wait_window(difficulty_window)
        return difficulty.get()


    def show_rules(self):
        """Affiche les règles du jeu"""
        rules_text = """Bienvenue dans le jeu Teeko !

OBJECTIF :
Alignez 4 pions de votre couleur (horizontalement, verticalement ou en diagonale) 
OU formez un carré 2x2 avec vos pions pour gagner.

PHASES DE JEU :

1. Phase de placement :
   - Chaque joueur place à tour de rôle ses 4 pions sur le plateau
   - Cliquez sur une case vide pour placer un pion
   - Les joueurs X sont en rouge, les joueurs O en bleu

2. Phase de déplacement :
   - Une fois tous les pions placés, déplacez-les un par un
   - Cliquez sur votre pion pour le sélectionner (il deviendra plus clair)
   - Cliquez sur une case adjacente vide pour le déplacer
   - Les déplacements sont possibles horizontalement, verticalement et en diagonale

CONSEILS :
- Pendant la phase de placement, pensez à la fois à l'attaque et à la défense
- En phase de déplacement, observez bien les possibilités de votre adversaire
- Le bouton '?' est toujours disponible pour revoir ces règles

Bonne partie !"""

        rules_window = tk.Toplevel(self.window)
        rules_window.title("Règles du Teeko")
        rules_window.geometry("600x500")

        # Centre la fenêtre
        screen_width = rules_window.winfo_screenwidth()
        screen_height = rules_window.winfo_screenheight()
        x = (screen_width - 600) // 2
        y = (screen_height - 500) // 2
        rules_window.geometry(f"+{x}+{y}")

        text_widget = tk.Text(rules_window, wrap=tk.WORD, padx=20, pady=20)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(tk.END, rules_text)
        text_widget.config(state=tk.DISABLED)

        ok_button = tk.Button(
            rules_window,
            text="J'ai compris",
            command=rules_window.destroy,
            pady=10
        )
        ok_button.pack(pady=10)

    def handle_click(self, x, y):
        """Gère les clics sur le plateau"""
        if self.gamemode == "1v1":
            self.handle_1v1_click(x, y)
        elif self.gamemode == "bot":
            self.handle_bot_click(x, y)

    def handle_1v1_click(self, x, y):
        """Gère les clics dans le mode 1v1"""
        if self.phase == 'placement':
            self.handle_placement(x, y)
            self.check_win()
        else:
            self.handle_movement(x, y)
            self.check_win()


    def handle_bot_click(self, x, y):
        """Gère les clics dans le mode contre le bot"""
        if self.phase == 'placement':
            self.handle_placement(x, y)
            self.check_win()

            # Si c'est au bot de jouer, jouer après un délai
            if self.current_player == 'O':
                self.show_loading()
                self.window.after(500, self.bot_placement)
        else:
            self.handle_movement(x, y)
            self.check_win()

            # Si c'est au bot de jouer, jouer après un délai
            if self.current_player == 'O':
                self.show_loading()
                self.window.after(500, self.bot_movement)

    def handle_placement(self, x, y):
        """Gère la phase de placement"""
        if self.board[x][y] == ' ' and len(self.pieces[self.current_player]) < 4:
            # Le joueur place un pion
            self.board[x][y] = self.current_player
            self.pieces[self.current_player].append((x, y))
            self.buttons[x][y].configure(
                bg=self.colors[self.current_player],
                activebackground=self.colors[self.current_player]
            )

            # Vérifie si la phase de placement est terminée
            if len(self.pieces['X']) == 4 and len(self.pieces['O']) == 4:
                self.phase = 'deplacement'
                messagebox.showinfo(
                    "Changement de phase",
                    "Tous les pions sont placés. Passez à la phase de déplacement !\n\n"
                    "Sélectionnez un de vos pions, puis cliquez sur une case adjacente pour le déplacer."
                )
                self.current_player = 'O' if self.current_player == 'X' else 'X'
                self.update_status_label()
                return

            # Passe au bot si c'est son tour
            self.current_player = 'O' if self.current_player == 'X' else 'X'
            self.update_status_label()

            if self.gamemode == 'bot' and self.current_player == 'O':
                self.disable_buttons()  # Désactive les clics

    def handle_movement(self, x, y):
        """Gère la phase de déplacement."""
        if self.selected_piece is None:
            # Sélection d'une pièce
            if self.board[x][y] == self.current_player:
                self.selected_piece = (x, y)
                self.buttons[x][y].configure(
                    bg=self.selected_colors[self.current_player],
                    activebackground=self.selected_colors[self.current_player]
                )
                self.highlight_possible_moves(x, y)
        else:
            # Si une autre case est sélectionnée, désélectionner l'ancienne pièce
            x1, y1 = self.selected_piece
            if self.selected_piece != (x, y) and self.board[x][y] == self.current_player:
                # Désélection de l'ancienne pièce
                self.buttons[x1][y1].configure(
                    bg=self.colors[self.current_player],
                    activebackground=self.colors[self.current_player]
                )
                self.remove_highlights()

                # Sélection de la nouvelle pièce
                self.selected_piece = (x, y)
                self.buttons[x][y].configure(
                    bg=self.selected_colors[self.current_player],
                    activebackground=self.selected_colors[self.current_player]
                )
                self.highlight_possible_moves(x, y)
                return

            # Si l'utilisateur clique sur la pièce déjà sélectionnée, désélectionner
            if self.selected_piece == (x, y):
                self.selected_piece = None
                self.remove_highlights()
                self.buttons[x][y].configure(
                    bg=self.colors[self.current_player],
                    activebackground=self.colors[self.current_player]
                )
                return

            # Déplacement de la pièce
            if self.is_valid_move(x1, y1, x, y):
                # Effectue le déplacement
                self.board[x][y] = self.current_player
                self.board[x1][y1] = ' '
                self.pieces[self.current_player].remove((x1, y1))
                self.pieces[self.current_player].append((x, y))
                self.buttons[x][y].configure(
                    bg=self.colors[self.current_player],
                    activebackground=self.colors[self.current_player]
                )
                self.buttons[x1][y1].configure(
                    bg='SystemButtonFace',
                    activebackground='SystemButtonFace'
                )
                self.remove_highlights()

                # Passe au bot si c'est son tour
                self.current_player = 'O' if self.current_player == 'X' else 'X'
                self.update_status_label()

            # Réinitialise la sélection et les surbrillances
            self.selected_piece = None

            if self.gamemode == 'bot' and self.current_player == 'O':
                self.disable_buttons()  # Désactive les clics

    def bot_placement(self):
        """Tour du bot en phase de placement"""
        if len(self.pieces['O']) < 4:
            bot_move = self.bot.placement_bot()
            self.board[bot_move[0]][bot_move[1]] = 'O'
            self.pieces['O'].append(bot_move)
            self.buttons[bot_move[0]][bot_move[1]].configure(
                bg=self.colors['O'],
                activebackground=self.colors['O']
            )
        

        # Passe au joueur humain
        self.current_player = 'X'    
        self.hide_loading()
        self.update_status_label()
        self.enable_buttons()  # Réactive les clics
        # Vérifie si la phase de placement est terminée
        if len(self.pieces['X']) == 4 and len(self.pieces['O']) == 4:
            self.phase = 'deplacement'
            messagebox.showinfo(
                "Changement de phase",
                "Tous les pions sont placés. Passez à la phase de déplacement !\n\n"
                "Sélectionnez un de vos pions, puis cliquez sur une case adjacente pour le déplacer."
            )
            self.check_win()
            self.update_status_label()

    def bot_movement(self):
        """Tour du bot en phase de déplacement"""
        bot_move = self.bot.movement_bot()
        start_x, start_y, end_x, end_y = bot_move

        # Effectue le déplacement du bot
        self.board[end_x][end_y] = 'O'
        self.board[start_x][start_y] = ' '
        self.pieces['O'].remove((start_x, start_y))
        self.pieces['O'].append((end_x, end_y))
        self.buttons[start_x][start_y].configure(
            bg='SystemButtonFace',
            activebackground='SystemButtonFace'
        )
        self.buttons[end_x][end_y].configure(
            bg=self.colors['O'],
            activebackground=self.colors['O']
        )

        # Passe au joueur humain
        self.current_player = 'X'
        self.hide_loading()
        self.check_win()
        self.update_status_label()
        self.enable_buttons()  # Réactive les clics

        # Vérifie s'il y a un gagnant

    def highlight_possible_moves(self, x, y):
        """Met en surbrillance les mouvements possibles"""
        for i in range(max(0, x - 1), min(5, x + 2)):
            for j in range(max(0, y - 1), min(5, y + 2)):
                if self.board[i][j] == ' ':
                    self.buttons[i][j].configure(bg='#C0C0C0')  # Gris clair

    def remove_highlights(self):
        """Supprime toutes les surbrillances"""
        for i in range(5):
            for j in range(5):
                if self.board[i][j] == ' ':
                    self.buttons[i][j].configure(
                        bg='SystemButtonFace',
                        activebackground='SystemButtonFace'
                    )
                else:
                    player = self.board[i][j]
                    self.buttons[i][j].configure(
                        bg=self.colors[player],
                        activebackground=self.colors[player]
                    )

    def is_valid_move(self, x1, y1, x2, y2):
        """Vérifie si un déplacement est valide"""
        if self.board[x2][y2] != ' ':
            return False
        return abs(x2 - x1) <= 1 and abs(y2 - y1) <= 1

    def check_win(self):
        """Vérifie s'il y a un gagnant et affiche un message."""
        # Vérifie les lignes et colonnes
        for i in range(5):
            for j in range(2):
                # Horizontal
                if (self.board[i][j] != ' ' and
                        self.board[i][j] == self.board[i][j + 1] ==
                        self.board[i][j + 2] == self.board[i][j + 3]):
                    self.declare_winner(self.board[i][j])
                    return self.board[i][j]
                # Vertical
                if (self.board[j][i] != ' ' and
                        self.board[j][i] == self.board[j + 1][i] ==
                        self.board[j + 2][i] == self.board[j + 3][i]):
                    self.declare_winner(self.board[j][i])
                    return self.board[j][i]

        # Vérifie les diagonales
        for i in range(2):
            for j in range(2):
                # Diagonale descendante
                if (self.board[i][j] != ' ' and
                        self.board[i][j] == self.board[i + 1][j + 1] ==
                        self.board[i + 2][j + 2] == self.board[i + 3][j + 3]):
                    self.declare_winner(self.board[i][j])
                    return self.board[i][j]
                # Diagonale montante
                if (self.board[i + 3][j] != ' ' and
                        self.board[i + 3][j] == self.board[i + 2][j + 1] ==
                        self.board[i + 1][j + 2] == self.board[i][j + 3]):
                    self.declare_winner(self.board[i + 3][j])
                    return self.board[i + 3][j]

        # Vérifie le carré 2x2
        for i in range(4):
            for j in range(4):
                if (self.board[i][j] != ' ' and
                        self.board[i][j] == self.board[i + 1][j] ==
                        self.board[i][j + 1] == self.board[i + 1][j + 1]):
                    self.declare_winner(self.board[i][j])
                    return self.board[i][j]

        return None

    def disable_buttons(self):
        """Désactive tous les boutons du plateau."""
        for i in range(5):
            for j in range(5):
                self.buttons[i][j].configure(state=tk.DISABLED)

    def enable_buttons(self):
        """Réactive tous les boutons du plateau."""
        for i in range(5):
            for j in range(5):
                self.buttons[i][j].configure(state=tk.NORMAL)

    def restart_game(self):
        """Réinitialise le jeu et ramène au choix initial des modes de jeu."""
        # Cache la fenêtre principale
        self.window.withdraw()

        # Réinitialise les paramètres du jeu
        self.board = [[' ' for _ in range(5)] for _ in range(5)]
        self.current_player = 'X'
        self.phase = 'placement'
        self.pieces = {'X': [], 'O': []}
        self.selected_piece = None
        self.hide_loading()

        # Réinitialise les choix du mode de jeu et de la difficulté
        self.gamemode = self.choose_gamemode()
        if self.gamemode == "bot":
            self.difficulty = self.choose_difficulty()
            self.bot = Bot('O', self.board, self.pieces, self.difficulty)  # Création d'un nouveau bot
        else:
            self.difficulty = None
            self.bot = None

        # Réinitialise l'interface des boutons du plateau
        for i in range(5):
            for j in range(5):
                self.buttons[i][j].configure(
                    bg='SystemButtonFace',
                    activebackground='SystemButtonFace',
                    relief=tk.RAISED,
                    state=tk.NORMAL
                )

        # Réaffiche la fenêtre principale et met à jour le statut
        self.window.deiconify()
        self.update_status_label()

    def run(self):
        """Lance le jeu"""
        self.window.mainloop()


if __name__ == "__main__":
    game = Teeko()
    game.run()