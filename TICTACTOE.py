# tic_tac_toe_ai.py
import tkinter as tk
from tkinter import messagebox, font
import random
import math
import time
from typing import Self

# ==========================================
# THEME COLORS (kept from original style)
# ==========================================
COLORS = {
    "bg": "#282a36", "menu_bg": "#282a36", "panel": "#44475a",
    "grid_1": "#6272a4", "grid_2": "#44475a", "text": "#f8f8f2",
    "easy": "#50fa7b", "med": "#8be9fd", "hard": "#ffb86c", "expert": "#ff5555",
    "token_p1": "#8be9fd", "token_p2": "#ff79c6"
}

# ==========================================
# PART 1: AGENT BRAIN (adapted for Tic-Tac-Toe)
# ==========================================
class AgentBrain:
    """
    difficulty: "Easy" / "Medium" / "Hard" / "Expert"
    engine: reference to GameEngine (used for utility helpers)
    """
    def __init__(self, difficulty, engine):
        self.difficulty = difficulty
        self.engine = engine
        self.analysis_log = ""

    def decide_move(self, board):
        """Return index (0..8) for AI move (AI uses 'O')."""
        if self.difficulty == "Easy":
            return self.algo_random(board)
        elif self.difficulty == "Medium":
            return self.algo_greedy_block_win(board)
        elif self.difficulty == "Hard":
            return self.algo_minimax(board)
        else:
            return self.algo_minimax_ab(board)

    # EASY: random empty cell (keeps the 'random coin flip' spirit)
    def algo_random(self, board):
        empties = [i for i, v in enumerate(board) if v == ' ']
        choice = random.choice(empties) if empties else None
        self.analysis_log = "--- LEVEL: EASY (Random) ---\nStrategy: pick any empty cell uniformly."
        return choice

    # MEDIUM: greedy check: win if possible, else block opponent's immediate win, else center/corner/random
    def algo_greedy_block_win(self, board):
        self.analysis_log = "--- LEVEL: MEDIUM (Greedy) ---\nStrategy: Win immediate -> Block immediate -> Heuristic."
        # 1) Win if possible
        for i in range(9):
            if board[i] == ' ':
                nb = board.copy(); nb[i] = 'O'
                if self.engine.check_winner(nb) == 'O':
                    self.analysis_log += "\nFound immediate winning move at index " + str(i)
                    return i
        # 2) Block opponent immediate win
        for i in range(9):
            if board[i] == ' ':
                nb = board.copy(); nb[i] = 'X'
                if self.engine.check_winner(nb) == 'X':
                    self.analysis_log += "\nBlocking opponent at index " + str(i)
                    return i
        # 3) Prefer center -> corners -> sides
        preferred = [4, 0, 2, 6, 8, 1, 3, 5, 7]
        for p in preferred:
            if board[p] == ' ':
                self.analysis_log += "\nSelecting preferred index " + str(p)
                return p
        # fallback
        empties = [i for i, v in enumerate(board) if v == ' ']
        return random.choice(empties) if empties else None

    # HARD: classical minimax (complete search). AI is 'O' (maximizer), opponent 'X' (minimizer)
    def algo_minimax(self, board):
        self.analysis_log = "--- LEVEL: HARD (Minimax) ---\nStrategy: Minimax full search."
        best_val = -math.inf
        best_move = None
        start = time.time()
        for i in range(9):
            if board[i] == ' ':
                nb = board.copy(); nb[i] = 'O'
                val = self.minimax(nb, False)
                self.analysis_log += f"\nMove {i} => score {val}"
                if val > best_val:
                    best_val = val; best_move = i
        elapsed = time.time() - start
        self.analysis_log += f"\nSelected {best_move} with score {best_val} (computed in {elapsed:.4f}s)"
        return best_move

    def minimax(self, board, is_maximizing):
        winner = self.engine.check_winner(board)
        if winner or self.engine.is_full(board):
            return self.engine.utility(board, winner)

        if is_maximizing:
            best = -math.inf
            for i in range(9):
                if board[i] == ' ':
                    board[i] = 'O'
                    val = self.minimax(board, False)
                    board[i] = ' '
                    best = max(best, val)
            return best
        else:
            best = math.inf
            for i in range(9):
                if board[i] == ' ':
                    board[i] = 'X'
                    val = self.minimax(board, True)
                    board[i] = ' '
                    best = min(best, val)
            return best

    # EXPERT: minimax with alpha-beta pruning + move ordering (faster, effectively 'stronger' similar to expert)
    def algo_minimax_ab(self, board):
        self.analysis_log = "--- LEVEL: EXPERT (Alpha-Beta) ---\nStrategy: Minimax with Alpha-Beta pruning & move ordering."
        best_val = -math.inf
        best_move = None
        start = time.time()
        moves_scores = []
        # move ordering: center, corners, sides
        order = [4,0,2,6,8,1,3,5,7]
        for i in order:
            if board[i] == ' ':
                nb = board.copy(); nb[i] = 'O'
                val = self.minimax_ab(nb, -math.inf, math.inf, False)
                moves_scores.append((i, val))
                if val > best_val:
                    best_val = val; best_move = i
        for m, s in moves_scores:
            self.analysis_log += f"\nMove {m} => score {s}"
        elapsed = time.time() - start
        self.analysis_log += f"\nSelected {best_move} with score {best_val} (computed in {elapsed:.4f}s)"
        return best_move

    def minimax_ab(self, board, alpha, beta, is_maximizing):
        winner = self.engine.check_winner(board)
        if winner or self.engine.is_full(board):
            return self.engine.utility(board, winner)

        if is_maximizing:
            value = -math.inf
            for i in range(9):
                if board[i] == ' ':
                    board[i] = 'O'
                    value = max(value, self.minimax_ab(board, alpha, beta, False))
                    board[i] = ' '
                    alpha = max(alpha, value)
                    if alpha >= beta:
                        break
            return value
        else:
            value = math.inf
            for i in range(9):
                if board[i] == ' ':
                    board[i] = 'X'
                    value = min(value, self.minimax_ab(board, alpha, beta, True))
                    board[i] = ' '
                    beta = min(beta, value)
                    if beta <= alpha:
                        break
            return value

# ==========================================
# PART 2: GAME ENGINE (Tic-Tac-Toe helpers)
# ==========================================
class GameEngine:
    WIN_LINES = [
        (0,1,2), (3,4,5), (6,7,8), # rows
        (0,3,6), (1,4,7), (2,5,8), # cols
        (0,4,8), (2,4,6)           # diags
    ]

    def check_winner(self, board):
        """Return 'X' or 'O' if someone won, else None."""
        for a,b,c in self.WIN_LINES:
            if board[a] == board[b] == board[c] and board[a] != ' ':
                return board[a]
        return None

    def is_full(self, board):
        return all(cell != ' ' for cell in board)

    def utility(self, board, winner):
        """Utility from AI perspective (O): +1 win, -1 loss, 0 draw."""
        if winner == 'O':
            return 1
        elif winner == 'X':
            return -1
        else:
            return 0

# ==========================================
# PART 3: GUI (Tkinter) â similar layout to original
# ==========================================
class TicTacToeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AI Tic-Tac-Toe (XO)")
        self.geometry("900x600")
        self.configure(bg=COLORS["bg"])
        self.resizable(False, False)
        self.engine = GameEngine()
        self.agent = None
        self.board = [' '] * 9  # 0..8
        self.turn = "Human"     # Human plays 'X', AI 'O'
        self.f_head = font.Font(family="Segoe UI", size=36, weight="bold")
        self.f_btn = font.Font(family="Segoe UI", size=11, weight="bold")

        self.container = tk.Frame(self, bg=COLORS["bg"])
        self.container.pack(fill="both", expand=True)
        self.show_main_menu()

    def show_main_menu(self):
        self.clear_screen()

        # Wrapper
        wrapper = tk.Frame(self.container, bg=COLORS["bg"])
        wrapper.pack(fill="both", expand=True)

        # Menu panel
        menu = tk.Frame(wrapper, bg=COLORS["panel"], padx=40, pady=40)
        menu.place(relx=0.5, rely=0.5, anchor="center")

        # Title
        tk.Label(
            menu,
            text="TIC TAC TOE",
            font=self.f_head,
            fg=COLORS["med"],
            bg=COLORS["panel"]
        ).pack(pady=(0, 10))

        # Subtitle
        tk.Label(
            menu,
            text="Play against AI",
            font=("Segoe UI", 12),
            fg=COLORS["text"],
            bg=COLORS["panel"]
        ).pack(pady=(0, 25))

        # Buttons
        buttons = [
            ("LEVEL 1 - EASY (Random)", "Easy", COLORS["easy"]),
            ("LEVEL 2 - MEDIUM (Greedy)", "Medium", COLORS["med"]),
            ("LEVEL 3 - HARD (Minimax)", "Hard", COLORS["hard"]),
            ("LEVEL 4 - EXPERT (Alpha-Beta)", "Expert", COLORS["expert"]),
        ]

        for text, mode, color in buttons:
            tk.Button(
                menu,
                text=text,
                font=self.f_btn,
                bg=color,
                fg="#282a36",
                width=30,
                height=2,
                relief="flat",
                command=lambda m=mode: self.start_game(m)
            ).pack(pady=6)

        # Footer text
        tk.Label(
            menu,
            text="Select difficulty to start",
            font=("Segoe UI", 9),
            fg="#aaaaaa",
            bg=COLORS["panel"]
        ).pack(pady=(20, 0))

    def start_game(self, difficulty):
        self.clear_screen()
        self.agent = AgentBrain(difficulty, self.engine)
        self.board = [' '] * 9
        self.turn = "Human"
        # Left: board
        bf = tk.Frame(self.container, bg=COLORS["bg"], padx=20, pady=20)
        bf.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(bf, width=420, height=420, bg=COLORS["bg"], highlightthickness=0)
        self.canvas.place(relx=0.5, rely=0.5, anchor="center")
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        # Right: panel
        panel = tk.Frame(self.container, bg=COLORS["panel"], width=350)
        panel.pack(side="right", fill="y"); panel.pack_propagate(False)

        self.draw_board_graphics()

        tk.Label(panel, text=f"MODE: {difficulty.upper()}", font=("Segoe UI", 16, "bold"),
                 fg=COLORS["text"], bg=COLORS["panel"]).pack(pady=20)
        self.lbl_status = tk.Label(panel, text="Your Turn (X)", font=("Segoe UI", 14),
                                   fg=COLORS["easy"], bg=COLORS["panel"]); self.lbl_status.pack(pady=10)

        self.lbl_info = tk.Label(panel, text="Click a cell to place X", font=self.f_btn,
                                 fg=COLORS["token_p1"], bg=COLORS["panel"]); self.lbl_info.pack(anchor="w", padx=40)

        self.btn_explain = tk.Button(panel, text="â AI Logic", font=("Segoe UI", 10), bg="#333", fg="#ccc",
                                     state="disabled", command=lambda: messagebox.showinfo("Log", self.agent.analysis_log))
        self.btn_explain.pack(fill="x", padx=40, pady=20)

        self.log_box = tk.Text(panel, height=8, bg="#282a36", fg="#f8f8f2", font=("Consolas", 9), relief="flat")
        self.log_box.pack(fill="x", padx=40, pady=10)

        tk.Button(panel, text="Main Menu", bg="#444", fg="white", command=self.show_main_menu).pack(side="bottom", fill="x", pady=20, padx=40)

        self.update_graphics()

    # Draw 3x3 grid & placeholders for X/O
    def draw_board_graphics(self):
        self.cells_coords = {}
        size = 420
        cell = size // 3
        for r in range(3):
            for c in range(3):
                x1, y1 = c*cell, r*cell
                col = COLORS["grid_1"] if (r+c)%2==0 else COLORS["grid_2"]
                self.canvas.create_rectangle(x1, y1, x1+cell, y1+cell, fill=col, outline="")
                idx = r*3 + c
                self.cells_coords[idx] = (x1 + cell//2, y1 + cell//2)
        # initialize text items
        self.text_items = {}
        for i in range(9):
            x, y = self.cells_coords[i]
            self.text_items[i] = self.canvas.create_text(x, y, text="", font=("Arial", 80, "bold"), fill=COLORS["text"])

    def update_graphics(self):
        for i, v in enumerate(self.board):
            self.canvas.itemconfig(self.text_items[i], text=v)
        self.update_idletasks()

    def on_canvas_click(self, event):
        if self.turn != "Human": return
        # compute cell index
        x, y = event.x, event.y
        cell = 420 // 3
        c = x // cell; r = y // cell
        if c < 0 or c > 2 or r < 0 or r > 2: return
        idx = r*3 + c
        if self.board[idx] != ' ': return
        # place human move
        self.board[idx] = 'X'
        self.log(f"You placed X at {idx}")
        self.update_graphics()
        winner = self.engine.check_winner(self.board)
        if winner or self.engine.is_full(self.board):
            self.end_game(winner)
            return
        # AI turn
        self.turn = "AI"
        self.lbl_status.config(text="AI Thinking...", fg=COLORS["expert"])
        self.btn_explain.config(state="disabled", bg="#333")
        # small delay to simulate thinking
        self.after(150, self.ai_move)

    def ai_move(self):
        move = self.agent.decide_move(self.board.copy())
        if move is None:
            self.end_game(None); return
        self.board[move] = 'O'
        self.log(f"AI placed O at {move}")
        self.update_graphics()
        self.btn_explain.config(state="normal", bg=COLORS["med"], fg="#282a36")
        winner = self.engine.check_winner(self.board)
        if winner or self.engine.is_full(self.board):
            self.end_game(winner)
            return
        self.turn = "Human"
        self.lbl_status.config(text="Your Turn (X)", fg=COLORS["easy"])

    def log(self, t):
        self.log_box.insert(tk.END, "> " + t + "\n"); self.log_box.see(tk.END)

    def end_game(self, winner):
        if winner == 'X':
            messagebox.showinfo("Game Over", "You (X) Win!")
        elif winner == 'O':
            messagebox.showinfo("Game Over", "AI (O) Wins!")
        else:
            messagebox.showinfo("Game Over", "Draw!")
        self.show_main_menu()

    def clear_screen(self):
        for w in self.container.winfo_children(): w.destroy()

if __name__ == "__main__":
    app = TicTacToeApp()
    app.mainloop()