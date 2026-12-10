"""Connect 4 oyunu: Tkinter əsaslı masaüstü tətbiqi."""

import tkinter as tk
from tkinter import messagebox, simpledialog
import math
import random
import time

# CONNECT 4 - Tkinter desktop version
# Run with: python connect4.py

ROWS = 6
COLS = 7
CELL = 82
RADIUS = 31
TIME_LIMIT = 240

BG = "#101a25"
BAR = "#1b2838"
BOARD = "#2d3e50"
LINE = "#2f4157"
P1 = "#1abc9c"
P2 = "#ef6479"
TEXT = "#e6edf5"
MUTED = "#8aa0b6"


class Connect4:
    """Tkinter pəncərəsində Connect 4 oyununu idarə edir."""
    def __init__(self, root):
        """Oyun pəncərəsini və ilkin dəyişənləri hazırlayır."""
        self.root = root
        self.root.title("Connect 4")
        self.root.geometry("760x790")
        self.root.minsize(570, 650)
        self.root.configure(bg=BG)

        self.mode = "2p"
        self.difficulty = "medium"
        self.names = ["", "Player 1", "Player 2"]
        self.scores = {1: 0, 2: 0, "draw": 0}
        self.starter = 1
        self.paused = False
        self.game_over = False
        self.busy = False
        self.history = []
        self.redo_history = []
        self.last_time = time.time()
        self.remaining = [0, TIME_LIMIT, TIME_LIMIT]
        self.hover_col = None
        self.ai_job = None
        self.timer_job = None

        self.show_menu()
        self.tick()

    def clear(self):
        """Pəncərədəki bütün widget-ları silir."""
        for widget in self.root.winfo_children():
            widget.destroy()

    def make_button(self, parent, text, command, color=None):
        """Verilmiş parametrlərlə oyun düyməsi yaradır."""
        return tk.Button(
            parent, text=text, command=command,
            bg=color or BAR, fg=TEXT, activebackground=BOARD,
            activeforeground=TEXT, relief="flat", bd=0,
            font=("Segoe UI", 11, "bold"), padx=13, pady=10,
            cursor="hand2"
        )

    def show_menu(self):
        """Başlanğıc menyusunu göstərir."""
        self.clear()
        self.root.configure(bg=BG)

        card = tk.Frame(self.root, bg=BAR, padx=35, pady=32,
                        highlightbackground=LINE, highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=390)

        tk.Label(card, text="Connect 4", bg=BAR, fg=P1,
                 font=("Segoe UI", 30, "bold")).pack(pady=(0, 7))
        tk.Label(card, text="Oyun rejimini seç", bg=BAR, fg=MUTED,
                 font=("Segoe UI", 11)).pack(pady=(0, 22))

        self.menu_content = tk.Frame(card, bg=BAR)
        self.menu_content.pack(fill="x")
        self.menu_card = card
        self.menu_main()

    def menu_main(self):
        """Oyun rejiminin seçildiyi əsas menyunu yaradır."""
        for w in self.menu_content.winfo_children():
            w.destroy()
        self.make_button(self.menu_content, "👥  2 nəfərlik oyun",
                         self.menu_2p, P1).pack(fill="x", pady=7)
        self.make_button(self.menu_content, "🤖  AI ilə oyun",
                         self.menu_ai, P2).pack(fill="x", pady=7)

    def menu_2p(self):
        """İki oyunçunun adlarını daxil etmək üçün menyu yaradır."""
        for w in self.menu_content.winfo_children():
            w.destroy()
        tk.Label(self.menu_content, text="Oyunçu 1 adı", bg=BAR,
                 fg=P1).pack(anchor="w")
        self.name1 = tk.Entry(self.menu_content, font=("Segoe UI", 12))
        self.name1.insert(0, "Player 1")
        self.name1.pack(fill="x", pady=(4, 13))
        tk.Label(self.menu_content, text="Oyunçu 2 adı", bg=BAR,
                 fg=P2).pack(anchor="w")
        self.name2 = tk.Entry(self.menu_content, font=("Segoe UI", 12))
        self.name2.insert(0, "Player 2")
        self.name2.pack(fill="x", pady=(4, 17))
        self.make_button(self.menu_content, "▶  Başla",
                         lambda: self.start_game("2p"), P1).pack(fill="x")
        self.make_button(self.menu_content, "← Geri",
                         self.menu_main).pack(fill="x", pady=(8, 0))

    def menu_ai(self):
        """AI rejimi və çətinlik səviyyəsi menyusunu yaradır."""
        for w in self.menu_content.winfo_children():
            w.destroy()
        tk.Label(self.menu_content, text="Sənin adın", bg=BAR,
                 fg=P1).pack(anchor="w")
        self.name_ai = tk.Entry(self.menu_content, font=("Segoe UI", 12))
        self.name_ai.insert(0, "Player 1")
        self.name_ai.pack(fill="x", pady=(4, 15))
        tk.Label(self.menu_content, text="Bot səviyyəsi", bg=BAR,
                 fg=MUTED).pack(anchor="w")
        self.diff_var = tk.StringVar(value="Orta")
        tk.OptionMenu(self.menu_content, self.diff_var,
                      "Asan", "Orta", "Çətin").pack(fill="x", pady=(4, 17))
        self.make_button(self.menu_content, "▶  Başla",
                         lambda: self.start_game("ai"), P2).pack(fill="x")
        self.make_button(self.menu_content, "← Geri",
                         self.menu_main).pack(fill="x", pady=(8, 0))

    def start_game(self, mode):
        """Seçilmiş rejimdə yeni oyunu başladır."""
        self.mode = mode
        if mode == "2p":
            self.names = ["", self.name1.get().strip() or "Player 1",
                          self.name2.get().strip() or "Player 2"]
        else:
            self.names = ["", self.name_ai.get().strip() or "Player 1",
                          "Paper Man"]
            self.difficulty = {"Asan": "easy", "Orta": "medium",
                               "Çətin": "hard"}[self.diff_var.get()]

        self.scores = {1: 0, 2: 0, "draw": 0}
        self.starter = 1
        self.show_game()
        self.new_round()

    def show_game(self):
        """Oyun lövhəsini və idarəetmə düymələrini göstərir."""
        self.clear()
        top = tk.Frame(self.root, bg=BAR, pady=13)
        top.pack(fill="x")

        self.player1_label = tk.Label(top, bg=BAR, fg=P1,
                                      font=("Segoe UI", 11, "bold"))
        self.player1_label.pack(side="left", expand=True)
        self.score_label = tk.Label(top, bg=BAR, fg=TEXT,
                                    font=("Segoe UI", 19, "bold"))
        self.score_label.pack(side="left", padx=12)
        self.player2_label = tk.Label(top, bg=BAR, fg=P2,
                                      font=("Segoe UI", 11, "bold"))
        self.player2_label.pack(side="right", expand=True)

        self.status = tk.Label(self.root, bg=BG, fg=MUTED,
                               font=("Segoe UI", 11))
        self.status.pack(pady=8)

        self.canvas = tk.Canvas(
            self.root, width=COLS * CELL + 20,
            height=ROWS * CELL + 20, bg=BOARD,
            highlightthickness=0
        )
        self.canvas.pack(expand=True, pady=8)
        self.canvas.bind("<Motion>", self.mouse_move)
        self.canvas.bind("<Leave>", lambda e: self.draw_board())
        self.canvas.bind("<Button-1>", self.mouse_click)

        self.clock_label = tk.Label(self.root, bg=BG, fg=MUTED,
                                    font=("Consolas", 12))
        self.clock_label.pack(pady=4)

        controls = tk.Frame(self.root, bg=BAR, pady=12)
        controls.pack(fill="x", side="bottom")
        buttons = [
            ("🏳 Təslim ol", self.resign),
            ("⚙ Ayarlar", self.settings),
            ("↶ Geri", self.undo),
            ("↷ İrəli", self.redo),
            ("💡 İpucu", self.hint),
            ("Ⅱ Pauza", self.pause),
            ("🚪 Çıx", self.quit_game)
        ]
        for text, command in buttons:
            self.make_button(controls, text, command).pack(
                side="left", expand=True, padx=3
            )
        self.update_header()

    def new_round(self):
        """Lövhəni sıfırlayaraq növbəti raundu başladır."""
        self.board = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.history = []
        self.redo_history = []
        self.turn = self.starter
        self.game_over = False
        self.paused = False
        self.busy = False
        self.remaining = [0, TIME_LIMIT, TIME_LIMIT]
        self.last_time = time.time()
        self.hover_col = None
        self.draw_board()
        self.update_header()
        if self.mode == "ai" and self.turn == 2:
            self.root.after(500, self.ai_move)

    def update_header(self):
        """Oyunçuların adlarını, xallarını və növbəni yeniləyir."""
        self.player1_label.config(
            text=f"🟢 {self.names[1]}  {self.format_time(self.remaining[1])}"
        )
        self.player2_label.config(
            text=f"{self.names[2]}  {self.format_time(self.remaining[2])}  🔴"
        )
        self.score_label.config(
            text=f"{self.scores[1]} : {self.scores[2]}"
        )
        if not self.game_over:
            self.status.config(text=f"İndi oynayır: {self.names[self.turn]}")

    def format_time(self, seconds):
        """Saniyə göstəricisini dəqiqə:saniyə formatına çevirir."""
        seconds = max(0, math.ceil(seconds))
        return f"{seconds // 60:02d}:{seconds % 60:02d}"

    def draw_board(self):
        """Oyun lövhəsini və üzərindəki fişləri çəkir."""
        if not hasattr(self, "canvas"):
            return
        self.canvas.delete("all")
        self.canvas.create_rectangle(
            0, 0, COLS * CELL + 20, ROWS * CELL + 20,
            fill=BOARD, outline=BOARD
        )

        if self.hover_col is not None and not self.game_over and not self.paused:
            if self.mode == "2p" or self.turn == 1:
                x = 10 + self.hover_col * CELL + CELL / 2
                color = P1 if self.turn == 1 else P2
                self.canvas.create_oval(
                    x - RADIUS, 0, x + RADIUS, RADIUS * 2,
                    fill=color, outline=""
                )

        for r in range(ROWS):
            for c in range(COLS):
                x = 10 + c * CELL + CELL / 2
                y = 10 + r * CELL + CELL / 2
                p = self.board[r][c]
                color = P1 if p == 1 else P2 if p == 2 else BG
                self.canvas.create_oval(
                    x - RADIUS, y - RADIUS, x + RADIUS, y + RADIUS,
                    fill=color, outline="#203044", width=2
                )
                if p:
                    self.canvas.create_oval(
                        x - 10, y - 10, x + 10, y + 10,
                        fill="#ffffff", outline=""
                    )

        if self.paused:
            self.canvas.create_rectangle(
                0, 0, COLS * CELL + 20, ROWS * CELL + 20,
                fill=BG, stipple="gray50", outline=""
            )
            self.canvas.create_text(
                COLS * CELL / 2 + 10, ROWS * CELL / 2 + 10,
                text="⏸ Oyun dayandırılıb",
                fill=TEXT, font=("Segoe UI", 22, "bold")
            )

    def mouse_move(self, event):
        """Siçanın lövhədəki sütununu müəyyən edir."""
        col = int((event.x - 10) // CELL)
        self.hover_col = col if 0 <= col < COLS else None
        self.draw_board()

    def mouse_click(self, event):
        """Klik edilən sütuna fiş yerləşdirməyə çalışır."""
        col = int((event.x - 10) // CELL)
        if 0 <= col < COLS:
            self.play(col)

    def drop_row(self, col, board=None):
        """Sütunda fişin düşəcəyi boş sətri qaytarır."""
        b = board if board is not None else self.board
        for r in range(ROWS - 1, -1, -1):
            if b[r][col] == 0:
                return r
        return None

    def play(self, col, from_ai=False):
        """Cari oyunçunun seçilmiş sütunda gedişini icra edir."""
        if self.game_over or self.paused or self.busy:
            return
        if self.mode == "ai" and self.turn == 2 and not from_ai:
            return
        row = self.drop_row(col)
        if row is None:
            self.status.config(text="Bu sütun doludur!")
            return

        player = self.turn
        self.board[row][col] = player
        self.history.append((row, col, player))
        self.redo_history.clear()
        self.draw_board()

        if self.winning_line(row, col, player):
            self.finish(player)
            return
        if all(self.board[0][c] for c in range(COLS)):
            self.finish(0)
            return

        self.turn = 3 - player
        self.last_time = time.time()
        self.update_header()
        if self.mode == "ai" and self.turn == 2:
            self.busy = True
            self.root.after(450, self.ai_move)

    def winning_line(self, row, col, player, board=None):
        """Son gedişdən sonra oyunçunun dörd fiş düzərək udmasını yoxlayır."""
        b = board if board is not None else self.board
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            count = 1
            for sign in (1, -1):
                r, c = row + dr * sign, col + dc * sign
                while (0 <= r < ROWS and 0 <= c < COLS
                       and b[r][c] == player):
                    count += 1
                    r += dr * sign
                    c += dc * sign
            if count >= 4:
                return True
        return False

    def finish(self, winner):
        """Raundu bitirir, nəticəni və xalı göstərir."""
        self.game_over = True
        self.busy = False
        if winner:
            self.scores[winner] += 1
            title = f"🏆 {self.names[winner]} qazandı!"
            message = "4 top ardıcıl düzülüb."
        else:
            self.scores["draw"] += 1
            title = "🤝 Heç-heçə!"
            message = "Lövhə doldu, qalib yoxdur."
        self.update_header()
        again = messagebox.askyesno(
            title, message + "\n\nYenidən oynamaq istəyirsən?"
        )
        if again:
            self.starter = 3 - self.starter
            self.new_round()
        else:
            self.show_menu()

    def legal_moves(self, board=None):
        """Hələ dolmamış sütunların indekslərini qaytarır."""
        b = board if board is not None else self.board
        return [c for c in range(COLS) if b[0][c] == 0]

    def evaluate_window(self, window, player):
        """Dörd xanadan ibarət hissənin AI üçün xalını hesablayır."""
        opponent = 3 - player
        score = 0
        if window.count(player) == 4:
            score += 100
        elif window.count(player) == 3 and window.count(0) == 1:
            score += 8
        elif window.count(player) == 2 and window.count(0) == 2:
            score += 3
        if window.count(opponent) == 3 and window.count(0) == 1:
            score -= 10
        return score

    def evaluate(self, board, player):
        """Lövhənin AI baxımından mövqeyini qiymətləndirir."""
        score = 0
        center = [board[r][COLS // 2] for r in range(ROWS)]
        score += center.count(player) * 6

        for r in range(ROWS):
            for c in range(COLS - 3):
                score += self.evaluate_window(
                    [board[r][c + i] for i in range(4)], player
                )
        for c in range(COLS):
            for r in range(ROWS - 3):
                score += self.evaluate_window(
                    [board[r + i][c] for i in range(4)], player
                )
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                score += self.evaluate_window(
                    [board[r + i][c + i] for i in range(4)], player
                )
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                score += self.evaluate_window(
                    [board[r - i][c + i] for i in range(4)], player
                )
        return score

    def minimax(self, board, depth, alpha, beta, maximizing):
        """Alpha-beta budaması ilə ən uyğun gedişi axtarır."""
        valid = [c for c in range(COLS) if board[0][c] == 0]
        if depth == 0 or not valid:
            return None, self.evaluate(board, 2)

        if maximizing:
            best_score = -float("inf")
            best_col = random.choice(valid)
            for col in valid:
                row = self.drop_row(col, board)
                board[row][col] = 2
                if self.winning_line(row, col, 2, board):
                    score = 100000 + depth
                else:
                    _, score = self.minimax(
                        board, depth - 1, alpha, beta, False
                    )
                board[row][col] = 0
                if score > best_score:
                    best_score, best_col = score, col
                alpha = max(alpha, best_score)
                if alpha >= beta:
                    break
            return best_col, best_score
        else:
            best_score = float("inf")
            best_col = random.choice(valid)
            for col in valid:
                row = self.drop_row(col, board)
                board[row][col] = 1
                if self.winning_line(row, col, 1, board):
                    score = -100000 - depth
                else:
                    _, score = self.minimax(
                        board, depth - 1, alpha, beta, True
                    )
                board[row][col] = 0
                if score < best_score:
                    best_score, best_col = score, col
                beta = min(beta, best_score)
                if alpha >= beta:
                    break
            return best_col, best_score

    def choose_ai_column(self):
        """AI üçün ən yaxşı sütunu çətinlik səviyyəsinə görə seçir."""
        valid = self.legal_moves()
        if not valid:
            return None

        # Easy: random, but take a win or block an immediate loss.
        for player in (2, 1):
            for col in valid:
                row = self.drop_row(col)
                self.board[row][col] = player
                won = self.winning_line(row, col, player)
                self.board[row][col] = 0
                if won:
                    return col

        if self.difficulty == "easy":
            return random.choice(valid)

        depth = 3 if self.difficulty == "medium" else 5
        col, score = self.minimax(
            self.board, depth, -float("inf"), float("inf"), True
        )
        return col if col is not None else random.choice(valid)

    def ai_move(self):
        """AI-nin gedişini oyun lövhəsinə tətbiq edir."""
        self.busy = False
        if self.game_over or self.paused or self.turn != 2:
            return
        col = self.choose_ai_column()
        if col is not None:
            self.play(col, True)

    def hint(self):
        """Oyunçuya tövsiyə olunan sütun barədə ipucu verir."""
        if self.game_over or self.paused or self.busy:
            return
        if self.mode == "ai" and self.turn == 2:
            return
        old = self.difficulty
        self.difficulty = "hard"
        col = self.choose_ai_column()
        self.difficulty = old
        if col is not None:
            self.status.config(text=f"İpucu: {col + 1}-ci sütunu seç")
            self.canvas.delete("hint")
            x = 10 + col * CELL + CELL / 2
            self.canvas.create_oval(
                x - RADIUS, 10, x + RADIUS, 10 + RADIUS * 2,
                outline="#ffffff", width=4, tags="hint"
            )

    def undo(self):
        """Son gedişi və AI rejimində lazım olduqda əvvəlkini geri alır."""
        if self.busy or self.paused or self.game_over or not self.history:
            return
        count = 2 if self.mode == "ai" and len(self.history) >= 2 else 1
        for _ in range(count):
            if not self.history:
                break
            move = self.history.pop()
            r, c, p = move
            self.board[r][c] = 0
            self.redo_history.append(move)
            self.turn = p
        self.last_time = time.time()
        self.draw_board()
        self.update_header()

    def redo(self):
        """Geri alınmış gedişi yenidən tətbiq edir."""
        if self.busy or self.paused or self.game_over or not self.redo_history:
            return
        count = 2 if self.mode == "ai" else 1
        for _ in range(count):
            if not self.redo_history:
                break
            r, c, p = self.redo_history.pop()
            self.board[r][c] = p
            self.history.append((r, c, p))
            self.turn = 3 - p
            if self.winning_line(r, c, p):
                self.finish(p)
                break
        self.draw_board()
        self.update_header()

    def pause(self):
        """Oyunu dayandırır və ya davam etdirir."""
        if self.game_over:
            return
        self.paused = not self.paused
        self.last_time = time.time()
        self.draw_board()
        self.status.config(
            text="Oyun dayandırılıb" if self.paused
            else f"İndi oynayır: {self.names[self.turn]}"
        )

    def resign(self):
        """Oyunçunun təslim olmasını təsdiqləyir."""
        if self.game_over:
            return
        if messagebox.askyesno("Təslim ol", "Bu oyunda təslim olmaq istəyirsən?"):
            self.finish(2 if self.mode == "ai" else 3 - self.turn)

    def settings(self):
        """Oyun parametrlərini dəyişmək üçün pəncərə açır."""
        if self.mode == "ai":
            options = ["Asan", "Orta", "Çətin"]
            current = {"easy": "Asan", "medium": "Orta",
                       "hard": "Çətin"}[self.difficulty]
            selected = simpledialog.askstring(
                "Çətinlik", "Səviyyə: Asan, Orta və ya Çətin",
                initialvalue=current
            )
            if selected in options:
                self.difficulty = {
                    "Asan": "easy", "Orta": "medium", "Çətin": "hard"
                }[selected]
        else:
            messagebox.showinfo("Ayarlar", "Connect 4 oyun ayarları")

    def quit_game(self):
        """Cari oyundan çıxaraq başlanğıc menyusuna qayıdır."""
        if messagebox.askyesno(
            "Çıxış", "Cari oyunu bağlayıb menyuya qayıtmaq istəyirsən?"
        ):
            self.show_menu()

    def tick(self):
        """Oyun saatını yeniləyir və vaxt bitməsini yoxlayır."""
        now = time.time()
        dt = now - self.last_time
        self.last_time = now

        if (hasattr(self, "board") and not self.game_over
                and not self.paused and not self.busy):
            self.remaining[self.turn] -= dt
            if self.remaining[self.turn] <= 0:
                self.remaining[self.turn] = 0
                winner = 3 - self.turn
                self.finish(winner)
            else:
                self.update_header()

        self.timer_job = self.root.after(200, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    app = Connect4(root)
    root.mainloop()
