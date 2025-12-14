import tkinter as tk
from tkinter import messagebox
import random
import winsound
import time
import json
import os
from PIL import Image, ImageTk

class MemoryGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Snoopy Memory Game")
        self.root.geometry("600x750")
        self.root.configure(bg="#ecf0f1") # Light gray background

        # Game Configuration
        self.grid_size = 4
        self.pairs = 8
        self.max_moves = 30
        self.emojis = ['🐶', '�', '�', '�', '⚾', '🦴', '🍪', '�']
        
        # State
        self.moves = 0
        self.score = 0
        self.high_score = self.load_high_score()
        self.matches_found = 0
        
        # Combo System
        self.combo_multiplier = 1
        self.last_match_time = 0
        
        self.first_selection = None
        self.second_selection = None
        self.interaction_locked = False
        
        # Assets
        self.images = {}
        self.load_assets()
        
        self.setup_ui()
        self.start_new_game()

    def load_assets(self):
        try:
            for i in range(1, 9):
                path = f"assets/snoopy_{i}.png"
                if os.path.exists(path):
                    img = Image.open(path)
                    img = img.resize((80, 80), Image.Resampling.LANCZOS)
                    self.images[i] = ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"Error loading images: {e}")

    def load_high_score(self):
        try:
            if os.path.exists("highscore.json"):
                with open("highscore.json", "r") as f:
                    return json.load(f).get("high_score", 0)
        except:
            pass
        return 0

    def save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            try:
                with open("highscore.json", "w") as f:
                    json.dump({"high_score": self.high_score}, f)
            except:
                pass
            self.high_score_label.config(text=f"High Score: {self.high_score}")

    def setup_ui(self):
        # Header Frame
        header = tk.Frame(self.root, bg="#ecf0f1")
        header.pack(pady=10, fill="x")

        # Top Row: Score & High Score
        score_frame = tk.Frame(header, bg="#ecf0f1")
        score_frame.pack(fill="x", padx=20)
        
        self.score_label = tk.Label(score_frame, text="Score: 0", font=("Comic Sans MS", 16, "bold"), bg="#ecf0f1", fg="#e74c3c")
        self.score_label.pack(side="left")
        
        self.high_score_label = tk.Label(score_frame, text=f"High Score: {self.high_score}", font=("Comic Sans MS", 12), bg="#ecf0f1", fg="#7f8c8d")
        self.high_score_label.pack(side="right")

        # Moves Label
        self.moves_label = tk.Label(self.root, text=f"Moves: 0/{self.max_moves}", font=("Comic Sans MS", 14), bg="#ecf0f1", fg="#2c3e50")
        self.moves_label.pack(pady=5)
        
        # Combo Indicator
        self.combo_label = tk.Label(self.root, text="", font=("Comic Sans MS", 14, "italic"), bg="#ecf0f1", fg="#e67e22")
        self.combo_label.pack()

        # Grid
        self.grid_frame = tk.Frame(self.root, bg="#ecf0f1")
        self.grid_frame.pack(expand=True, pady=10)

        self.buttons = []
        for row in range(self.grid_size):
            row_buttons = []
            for col in range(self.grid_size):
                btn = tk.Button(
                    self.grid_frame,
                    text="",
                    font=("Segoe UI Emoji", 24),
                    width=6, # Adjusted for possible image fit
                    height=3,
                    command=lambda r=row, c=col: self.on_card_click(r, c),
                    bg="#e74c3c", # Red house color
                    fg="white",
                    relief="raised"
                )
                btn.grid(row=row, column=col, padx=5, pady=5)
                row_buttons.append(btn)
            self.buttons.append(row_buttons)

        # Footer
        reset_btn = tk.Button(self.root, text="Restart Game", command=self.reset_game, bg="#2c3e50", fg="white", font=("Comic Sans MS", 12, "bold"))
        reset_btn.pack(pady=20)

    def start_new_game(self):
        self.moves = 0
        self.score = 0
        self.matches_found = 0
        self.combo_multiplier = 1
        self.last_match_time = 0
        
        self.first_selection = None
        self.second_selection = None
        self.interaction_locked = False
        
        self.update_labels()
        
        # Determine if we use Images or Emojis
        if len(self.images) == 8:
            self.use_images = True
            deck = list(range(1, 9)) * 2
        else:
            self.use_images = False
            deck = self.emojis * 2
            
        random.shuffle(deck)
        
        self.cards = []
        for r in range(self.grid_size):
            row_vals = []
            for c in range(self.grid_size):
                row_vals.append({"value": deck.pop(), "revealed": False, "matched": False})
            self.cards.append(row_vals)
            
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                self.buttons[r][c].config(image="", text="", state="normal", bg="#e74c3c", relief="raised", width=6, height=3)

    def on_card_click(self, row, col):
        if self.interaction_locked:
            return
        
        card = self.cards[row][col]
        if card["revealed"] or card["matched"]:
            return

        self.play_sound("select")
        self.reveal_card(row, col)

        if not self.first_selection:
            self.first_selection = (row, col)
        else:
            self.second_selection = (row, col)
            self.interaction_locked = True
            self.moves += 1
            self.update_labels()
            self.root.after(600, self.check_match)

    def reveal_card(self, row, col):
        card = self.cards[row][col]
        card["revealed"] = True
        btn = self.buttons[row][col]
        
        if self.use_images:
            img_id = card["value"]
            if img_id in self.images:
                # When using image, width/height is ignoring chars, fits image
                btn.config(image=self.images[img_id], bg="white", relief="sunken", width=85, height=85)
            else:
                btn.config(text=img_id, bg="white", fg="black", relief="sunken")
        else:
            btn.config(text=card["value"], bg="white", fg="black", relief="sunken")

    def hide_card(self, row, col):
        card = self.cards[row][col]
        card["revealed"] = False
        btn = self.buttons[row][col]
        btn.config(image="", text="", bg="#e74c3c", relief="raised", width=6, height=3)

    def check_match(self):
        r1, c1 = self.first_selection
        r2, c2 = self.second_selection
        val1 = self.cards[r1][c1]["value"]
        val2 = self.cards[r2][c2]["value"]

        if val1 == val2:
            self.handle_match(r1, c1, r2, c2)
        else:
            self.handle_miss(r1, c1, r2, c2)

        self.first_selection = None
        self.second_selection = None
        self.interaction_locked = False
        
        if self.moves >= self.max_moves and self.matches_found < self.pairs:
             self.game_over(win=False, lose=True)

    def handle_match(self, r1, c1, r2, c2):
        self.play_sound("match")
        self.cards[r1][c1]["matched"] = True
        self.cards[r2][c2]["matched"] = True
        self.buttons[r1][c1].config(bg="#2ecc71", state="disabled") # Green
        self.buttons[r2][c2].config(bg="#2ecc71", state="disabled")
        
        # Combo Logic
        now = time.time()
        if now - self.last_match_time < 3: # 3 second window for combo
            self.combo_multiplier = min(self.combo_multiplier + 1, 5)
        else:
            self.combo_multiplier = 1
        self.last_match_time = now
        
        points = 100 * self.combo_multiplier
        self.score += points
        self.matches_found += 1
        
        combo_text = f"COMBO x{self.combo_multiplier}!" if self.combo_multiplier > 1 else ""
        self.combo_label.config(text=combo_text)
        
        self.update_labels()
        if self.matches_found == self.pairs:
            self.game_over(win=True)

    def handle_miss(self, r1, c1, r2, c2):
        self.play_sound("miss")
        self.hide_card(r1, c1)
        self.hide_card(r2, c2)
        self.combo_multiplier = 1
        self.combo_label.config(text="")

    def update_labels(self):
        self.score_label.config(text=f"Score: {self.score}")
        self.moves_label.config(text=f"Moves: {self.moves}/{self.max_moves}")
        if self.moves >= self.max_moves:
            self.moves_label.config(fg="#c0392b") # Darker red warning
        else:
            self.moves_label.config(fg="#2c3e50")

    def game_over(self, win=False, lose=False):
        self.save_high_score()
        
        if win:
            self.play_sound("win")
            msg = f"You Won!\nScore: {self.score}\nMoves: {self.moves}"
            if self.score >= self.high_score:
                msg += "\nNEW HIGH SCORE!"
            messagebox.showinfo("Victory!", msg)
        elif lose:
            self.play_sound("lose")
            messagebox.showinfo("Game Over", f"You ran out of moves!\nScore: {self.score}")
        
        self.start_new_game()

    def reset_game(self):
        if messagebox.askyesno("Reset", "Restart game?"):
            self.start_new_game()

    def play_sound(self, type):
        try:
            if type == "select": winsound.Beep(400, 50)
            elif type == "match": winsound.Beep(1000, 100); winsound.Beep(1500, 100)
            elif type == "miss": winsound.Beep(200, 150)
            elif type == "win": 
                for f in [523, 659, 784, 1046, 1318]: winsound.Beep(f, 80)
            elif type == "lose": winsound.Beep(300, 300); winsound.Beep(150, 500)
        except:
             pass 

if __name__ == "__main__":
    root = tk.Tk()
    game = MemoryGame(root)
    root.mainloop()

