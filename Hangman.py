import random
import tkinter as tk
from tkinter import messagebox
from pathlib import Path


MAX_MISTAKES = 8


class HangmanGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Hangman")
        self.root.resizable(False, False)

        self.words = self._load_words()
        if not self.words:
            messagebox.showerror("Hangman", "wordlist.txt is missing or empty.")
            self.root.destroy()
            return

        self.word = ""
        self.guesses: set[str] = set()
        self.mistakes = MAX_MISTAKES

        self._build_ui()
        self._new_game()

    def _load_words(self) -> list[str]:
        wordlist_path = Path(__file__).with_name("wordlist.txt")
        if not wordlist_path.exists():
            return []
        with wordlist_path.open("r", encoding="utf-8") as handle:
            return [line.strip() for line in handle if line.strip()]

    def _build_ui(self) -> None:
        self.root.configure(bg="#0f1216")

        title = tk.Label(
            self.root,
            text="HANGMAN",
            font=("Rockwell Extra Bold", 22),
            fg="#f3d98b",
            bg="#0f1216",
        )
        title.pack(pady=(12, 4))

        content = tk.Frame(self.root, bg="#0f1216")
        content.pack(padx=14, pady=10)

        self.canvas = tk.Canvas(content, width=230, height=260, bg="#1a1f26", highlightthickness=0)
        self.canvas.grid(row=0, column=0, rowspan=5, padx=(0, 16))

        self.word_label = tk.Label(
            content,
            text="",
            font=("Consolas", 18),
            fg="#e8eef1",
            bg="#0f1216",
        )
        self.word_label.grid(row=0, column=1, sticky="w", pady=(4, 8))

        self.status_label = tk.Label(
            content,
            text="",
            font=("Segoe UI", 11),
            fg="#a7b3c2",
            bg="#0f1216",
        )
        self.status_label.grid(row=1, column=1, sticky="w", pady=(0, 8))

        entry_frame = tk.Frame(content, bg="#0f1216")
        entry_frame.grid(row=2, column=1, sticky="w")

        tk.Label(
            entry_frame,
            text="Guess a letter",
            font=("Segoe UI", 10),
            fg="#a7b3c2",
            bg="#0f1216",
        ).pack(anchor="w")

        self.guess_entry = tk.Entry(entry_frame, font=("Segoe UI", 12), width=8)
        self.guess_entry.pack(side="left", pady=(4, 0))
        self.guess_entry.bind("<Return>", self._on_guess)

        self.guess_button = tk.Button(
            entry_frame,
            text="Guess",
            font=("Segoe UI", 10, "bold"),
            bg="#f3d98b",
            fg="#1a1f26",
            command=self._on_guess,
            relief="flat",
            padx=10,
        )
        self.guess_button.pack(side="left", padx=(8, 0))

        self.used_label = tk.Label(
            content,
            text="Used: ",
            font=("Segoe UI", 10),
            fg="#a7b3c2",
            bg="#0f1216",
        )
        self.used_label.grid(row=3, column=1, sticky="w", pady=(8, 6))

        self.message_label = tk.Label(
            content,
            text="",
            font=("Segoe UI", 10, "bold"),
            fg="#f3d98b",
            bg="#0f1216",
        )
        self.message_label.grid(row=4, column=1, sticky="w")

        bottom = tk.Frame(self.root, bg="#0f1216")
        bottom.pack(pady=(2, 12))

        self.new_button = tk.Button(
            bottom,
            text="New Game",
            font=("Segoe UI", 10, "bold"),
            bg="#2b3a46",
            fg="#e8eef1",
            command=self._new_game,
            relief="flat",
            padx=16,
        )
        self.new_button.pack(side="left", padx=6)

        self.quit_button = tk.Button(
            bottom,
            text="Quit",
            font=("Segoe UI", 10, "bold"),
            bg="#3a2b2b",
            fg="#f1d7d7",
            command=self.root.destroy,
            relief="flat",
            padx=16,
        )
        self.quit_button.pack(side="left", padx=6)

    def _new_game(self) -> None:
        self.word = random.choice(self.words)
        self.guesses.clear()
        self.mistakes = MAX_MISTAKES
        self.message_label.config(text="")
        self._refresh_display()
        self.guess_entry.focus_set()

    def _on_guess(self, _event: tk.Event | None = None) -> None:
        if self._is_round_over():
            return

        raw = self.guess_entry.get().strip().lower()
        self.guess_entry.delete(0, tk.END)

        if len(raw) != 1 or not raw.isalpha():
            self.message_label.config(text="Enter a single letter.")
            return

        if raw in self.guesses:
            self.message_label.config(text=f"You already guessed '{raw}'.")
            return

        self.guesses.add(raw)
        if raw not in self.word.lower():
            self.mistakes -= 1
        self.message_label.config(text="")
        self._refresh_display()

    def _refresh_display(self) -> None:
        displayed = " ".join([c if c.lower() in self.guesses else "_" for c in self.word])
        self.word_label.config(text=displayed)
        self.status_label.config(text=f"Guesses left: {self.mistakes}")
        used = ", ".join(sorted(self.guesses)) if self.guesses else "None"
        self.used_label.config(text=f"Used: {used}")
        self._draw_hangman()
        self._update_end_state()

    def _is_round_over(self) -> bool:
        return self.mistakes <= 0 or all(c.lower() in self.guesses for c in self.word)

    def _update_end_state(self) -> None:
        if self.mistakes <= 0:
            self.message_label.config(text=f"You lost. The word was '{self.word}'.")
        elif all(c.lower() in self.guesses for c in self.word):
            self.message_label.config(text=f"You won! The word was '{self.word}'.")

    def _draw_hangman(self) -> None:
        self.canvas.delete("all")
        self.canvas.create_rectangle(12, 12, 218, 248, outline="#2b3a46")
        self.canvas.create_line(40, 230, 160, 230, fill="#8393a1", width=3)
        self.canvas.create_line(70, 230, 70, 30, fill="#8393a1", width=3)
        self.canvas.create_line(70, 30, 150, 30, fill="#8393a1", width=3)
        self.canvas.create_line(150, 30, 150, 55, fill="#8393a1", width=3)

        steps = MAX_MISTAKES - self.mistakes
        if steps >= 1:
            self.canvas.create_oval(132, 55, 168, 90, outline="#f3d98b", width=3)
        if steps >= 2:
            self.canvas.create_line(150, 90, 150, 140, fill="#f3d98b", width=3)
        if steps >= 3:
            self.canvas.create_line(150, 105, 125, 125, fill="#f3d98b", width=3)
        if steps >= 4:
            self.canvas.create_line(150, 105, 175, 125, fill="#f3d98b", width=3)
        if steps >= 5:
            self.canvas.create_line(150, 140, 130, 175, fill="#f3d98b", width=3)
        if steps >= 6:
            self.canvas.create_line(150, 140, 170, 175, fill="#f3d98b", width=3)
        if steps >= 7:
            self.canvas.create_line(138, 72, 146, 80, fill="#f3d98b", width=2)
            self.canvas.create_line(146, 72, 138, 80, fill="#f3d98b", width=2)
            self.canvas.create_line(154, 72, 162, 80, fill="#f3d98b", width=2)
            self.canvas.create_line(162, 72, 154, 80, fill="#f3d98b", width=2)
        if steps >= 8:
            self.canvas.create_line(140, 104, 160, 104, fill="#f3d98b", width=2)


if __name__ == "__main__":
    app = tk.Tk()
    HangmanGUI(app)
    app.mainloop()
