import tkinter as tk
from tkinter import messagebox
import random


class ReactionClickGame:
    WINDOW_WIDTH = 760
    WINDOW_HEIGHT = 520
    GAME_SECONDS = 20
    TARGET_RADIUS = 34

    def __init__(self, root):
        self.root = root
        self.root.title("과녁 사격 게임")
        self.root.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg="#0f172a")

        self.score = 0
        self.time_left = self.GAME_SECONDS
        self.is_playing = False
        self.timer_job = None
        self.target_center = None

        self.header_frame = tk.Frame(self.root, bg="#0f172a")
        self.header_frame.pack(fill="x", padx=24, pady=(20, 10))

        self.title_label = tk.Label(
            self.header_frame,
            text="🎯 과녁 사격 게임",
            font=("맑은 고딕", 20, "bold"),
            fg="#f8fafc",
            bg="#0f172a",
        )
        self.title_label.pack(side="left")

        self.score_label = tk.Label(
            self.header_frame,
            text="점수: 0",
            font=("맑은 고딕", 13, "bold"),
            fg="#fbbf24",
            bg="#0f172a",
        )
        self.score_label.pack(side="right", padx=10)

        self.time_label = tk.Label(
            self.header_frame,
            text="남은 시간: 20초",
            font=("맑은 고딕", 13, "bold"),
            fg="#38bdf8",
            bg="#0f172a",
        )
        self.time_label.pack(side="right", padx=10)

        self.start_button = tk.Button(
            self.root,
            text="게임 시작",
            font=("맑은 고딕", 13, "bold"),
            bg="#22c55e",
            fg="white",
            activebackground="#16a34a",
            relief="flat",
            padx=12,
            pady=8,
            command=self.start_game,
        )
        self.start_button.pack(pady=(0, 8))

        self.play_area = tk.Canvas(
            self.root,
            width=700,
            height=380,
            bg="#111827",
            highlightthickness=0,
        )
        self.play_area.pack(padx=20, pady=(0, 20))
        self.play_area.bind("<Button-1>", self.handle_shot)

        self.draw_background()

    def draw_background(self):
        self.play_area.create_rectangle(0, 0, 700, 380, fill="#111827", outline="")

        for x in range(0, 700, 40):
            self.play_area.create_line(x, 0, x, 380, fill="#1f2937", width=1)
        for y in range(0, 380, 40):
            self.play_area.create_line(0, y, 700, y, fill="#1f2937", width=1)

        self.play_area.create_text(
            350,
            180,
            text="게임 시작 버튼을 눌러 과녁을 맞춰보세요!",
            fill="#94a3b8",
            font=("맑은 고딕", 16, "bold"),
        )

    def start_game(self):
        if self.is_playing:
            return

        self.score = 0
        self.time_left = self.GAME_SECONDS
        self.is_playing = True
        self.start_button.config(state="disabled")
        self.score_label.config(text="점수: 0")
        self.time_label.config(text=f"남은 시간: {self.time_left}초")

        self.play_area.delete("all")
        self.draw_background()
        self.spawn_target()
        self.count_down()

    def handle_shot(self, event):
        if not self.is_playing or self.target_center is None:
            return

        dx = event.x - self.target_center[0]
        dy = event.y - self.target_center[1]

        if dx * dx + dy * dy <= self.TARGET_RADIUS * self.TARGET_RADIUS:
            self.score += 1
            self.score_label.config(text=f"점수: {self.score}")
            self.play_area.delete("target")
            self.target_center = None
            self.flash_shot(event.x, event.y)
            self.spawn_target()

    def flash_shot(self, x, y):
        flash = self.play_area.create_oval(
            x - 12,
            y - 12,
            x + 12,
            y + 12,
            outline="#fde68a",
            width=3,
        )
        self.play_area.after(180, lambda: self.play_area.delete(flash))

    def spawn_target(self):
        self.play_area.delete("target")
        self.play_area.update_idletasks()

        area_width = self.play_area.winfo_width()
        area_height = self.play_area.winfo_height()
        radius = self.TARGET_RADIUS

        max_x = area_width - radius * 2
        max_y = area_height - radius * 2

        x = random.randint(radius, max_x)
        y = random.randint(radius, max_y)
        self.target_center = (x, y)

        self.play_area.create_line(x - 22, y, x + 22, y, fill="#f8fafc", width=2, tags="target")
        self.play_area.create_line(x, y - 22, x, y + 22, fill="#f8fafc", width=2, tags="target")

        self.play_area.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            outline="#f8fafc",
            width=4,
            tags="target",
        )
        self.play_area.create_oval(
            x - int(radius * 0.70),
            y - int(radius * 0.70),
            x + int(radius * 0.70),
            y + int(radius * 0.70),
            outline="#ef4444",
            width=4,
            tags="target",
        )
        self.play_area.create_oval(
            x - int(radius * 0.40),
            y - int(radius * 0.40),
            x + int(radius * 0.40),
            y + int(radius * 0.40),
            outline="#f59e0b",
            width=4,
            tags="target",
        )
        self.play_area.create_oval(
            x - int(radius * 0.15),
            y - int(radius * 0.15),
            x + int(radius * 0.15),
            y + int(radius * 0.15),
            fill="#111827",
            outline="#111827",
            tags="target",
        )

    def count_down(self):
        if self.time_left > 0:
            self.time_label.config(text=f"남은 시간: {self.time_left}초")
            self.time_left -= 1
            self.timer_job = self.root.after(1000, self.count_down)
        else:
            self.end_game()

    def end_game(self):
        self.is_playing = False
        self.time_label.config(text="남은 시간: 0초")
        self.play_area.delete("target")
        self.target_center = None
        self.start_button.config(state="normal")
        messagebox.showinfo("게임 종료", f"최종 점수는 {self.score}점입니다!")


if __name__ == "__main__":
    root = tk.Tk()
    game = ReactionClickGame(root)
    root.mainloop()
