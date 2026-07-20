import tkinter as tk
from tkinter import messagebox
import random
import math


# 순발력 테스트 클릭 게임을 관리하는 클래스입니다.
# 클래스는 관련 있는 변수와 기능을 한곳에 묶어 주는 상자라고 생각하면 됩니다.
class ReactionClickGame:
    # 게임 화면의 가로 크기를 정합니다.
    WINDOW_WIDTH = 600

    # 게임 화면의 세로 크기를 정합니다.
    WINDOW_HEIGHT = 400

    # 게임이 진행되는 시간을 초 단위로 정합니다.
    GAME_SECONDS = 10

    # 과녁의 바깥쪽 반지름을 픽셀 단위로 정합니다.
    TARGET_RADIUS = 50

    # 프로그램이 처음 시작될 때 한 번 실행되는 함수입니다.
    def __init__(self, root):
        # tkinter가 만들어 준 가장 바깥쪽 창을 self.root라는 이름으로 저장합니다.
        self.root = root

        # 창의 제목 표시줄에 보일 글자를 정합니다.
        self.root.title("순발력 테스트 클릭 게임")

        # 창 크기를 "가로x세로" 형태로 지정합니다.
        self.root.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")

        # 사용자가 창 크기를 마음대로 바꾸지 못하게 고정합니다.
        self.root.resizable(False, False)

        # 현재 점수를 저장할 변수를 0으로 준비합니다.
        self.score = 0
        self.miss_count = 0

        # 남은 시간을 저장할 변수를 10초로 준비합니다.
        self.time_left = self.GAME_SECONDS

        # 게임이 진행 중인지 기억하는 변수입니다. 처음에는 아직 시작 전이므로 False입니다.
        self.is_playing = False

        # 타이머 작업 번호를 저장할 변수입니다. 나중에 필요하면 예약된 타이머를 취소할 수 있습니다.
        self.timer_job = None

        # 게임 안내와 점수, 시간을 표시하는 위쪽 영역을 만듭니다.
        self.info_frame = tk.Frame(self.root)

        # 위쪽 영역을 창의 위에 배치합니다.
        self.info_frame.pack(pady=10)

        # 점수를 보여 줄 글자 라벨을 만듭니다.
        self.score_label = tk.Label(self.info_frame, text="점수: 0", font=("맑은 고딕", 14))

        # 점수 라벨을 왼쪽에 배치하고 오른쪽에 여백을 줍니다.
        self.score_label.pack(side="left", padx=20)

        self.miss_label = tk.Label(
            self.info_frame, text="놓친 클릭: 0", font=("맑은 고딕", 14)
        )
        self.miss_label.pack(side="left", padx=20)

        # 남은 시간을 보여 줄 글자 라벨을 만듭니다.
        self.time_label = tk.Label(self.info_frame, text="남은 시간: 10초", font=("맑은 고딕", 14))

        # 시간 라벨을 점수 라벨 옆에 배치합니다.
        self.time_label.pack(side="left", padx=20)

        # 게임을 시작하는 버튼을 만듭니다.
        self.start_button = tk.Button(
            self.root,
            text="게임 시작",
            font=("맑은 고딕", 14),
            command=self.start_game,
        )

        # 시작 버튼을 화면에 배치합니다.
        self.start_button.pack(pady=5)

        # 원형 표적을 그릴 넓은 놀이 공간을 만듭니다.
        self.play_area = tk.Canvas(
            self.root,
            width=self.WINDOW_WIDTH,
            height=300,
            bg="white",
            highlightthickness=1,
            highlightbackground="black",
            relief="solid",
        )

        # 놀이 공간을 창 아래쪽에 배치합니다.
        self.play_area.pack(pady=10)

        # 캔버스의 모든 클릭을 받아 원 안인지 직접 확인합니다.
        self.play_area.bind("<Button-1>", self.handle_play_area_click)

        # 표적의 중심 좌표를 저장합니다.
        self.target_x = 0
        self.target_y = 0

        # 바깥쪽부터 회색, 검정, 파랑, 빨강, 노랑 동심원을 만듭니다.
        self.target_rings = []
        for radius, color in (
            (50, "gray"),
            (40, "black"),
            (30, "blue"),
            (20, "red"),
            (10, "yellow"),
        ):
            ring = self.play_area.create_oval(
                0, 0, 0, 0, fill=color, outline=color, state="hidden"
            )
            self.target_rings.append((ring, radius))

        self.target_text = self.play_area.create_text(
            0,
            0,
            text="클릭!",
            fill="black",
            font=("맑은 고딕", 9, "bold"),
            state="hidden",
        )

    # 시작 버튼을 눌렀을 때 실행되는 함수입니다.
    def start_game(self):
        # 점수를 다시 0점으로 초기화합니다.
        self.score = 0
        self.miss_count = 0
        self.miss_label.config(text="놓친 클릭: 0")

        # 남은 시간을 다시 10초로 초기화합니다.
        self.time_left = self.GAME_SECONDS

        # 게임이 진행 중이라고 표시합니다.
        self.is_playing = True

        # 시작 버튼을 비활성화해서 게임 중에 다시 누르지 못하게 합니다.
        self.start_button.config(state="disabled")

        # 점수 라벨을 초기 점수로 다시 표시합니다.
        self.score_label.config(text="점수: 0")

        # 시간 라벨을 초기 시간으로 다시 표시합니다.
        self.time_label.config(text=f"남은 시간: {self.time_left}초")

        # 표적 버튼을 무작위 위치에 처음 배치합니다.
        self.move_target()

        # 1초마다 남은 시간을 줄이는 타이머를 시작합니다.
        self.count_down()

    # 표적 버튼을 클릭했을 때 실행되는 함수입니다.
    def hit_target(self, points):
        # 게임이 끝난 상태라면 점수가 오르지 않도록 바로 함수를 끝냅니다.
        if not self.is_playing:
            return

        # 중심과 가까울수록 높은 점수를 더합니다.
        self.score += points

        # 화면의 점수 라벨에 새 점수를 표시합니다.
        self.score_label.config(text=f"점수: {self.score}")

        # 표적 버튼을 새로운 무작위 위치로 이동시킵니다.
        self.move_target()

    # 놀이 공간을 클릭했을 때 원 안인지 확인하는 함수입니다.
    def handle_play_area_click(self, event):
        if not self.is_playing:
            return

        distance = math.hypot(event.x - self.target_x, event.y - self.target_y)

        # 클릭 좌표가 원 내부에 있을 때만 표적을 맞힌 것으로 처리합니다.
        if distance <= self.TARGET_RADIUS:
            # 0~5px는 10점, 5~10px는 9점, ..., 45~50px는 1점입니다.
            points = min(10, 11 - math.ceil(distance / 5))
            self.hit_target(points)
        else:
            self.miss_count += 1
            self.miss_label.config(text=f"놓친 클릭: {self.miss_count}")

    def move_target(self):
        # 화면 배치 계산이 끝나도록 tkinter에게 잠깐 업데이트를 요청합니다.
        self.root.update_idletasks()

        # 놀이 공간의 실제 가로 크기를 가져옵니다.
        area_width = self.play_area.winfo_width()

        # 놀이 공간의 실제 세로 크기를 가져옵니다.
        area_height = self.play_area.winfo_height()

        radius = self.TARGET_RADIUS

        # 원 전체가 놀이 공간 안에 들어오도록 중심 좌표를 고릅니다.
        self.target_x = random.randint(radius, area_width - radius)
        self.target_y = random.randint(radius, area_height - radius)

        for ring, ring_radius in self.target_rings:
            self.play_area.coords(
                ring,
                self.target_x - ring_radius,
                self.target_y - ring_radius,
                self.target_x + ring_radius,
                self.target_y + ring_radius,
            )
            self.play_area.itemconfigure(ring, state="normal")

        self.play_area.coords(self.target_text, self.target_x, self.target_y)
        self.play_area.itemconfigure(self.target_text, state="normal")

    # 1초마다 남은 시간을 줄이는 함수입니다.
    def count_down(self):
        # 남은 시간이 0초보다 크면 게임을 계속 진행합니다.
        if self.time_left > 0:
            # 시간 라벨에 현재 남은 시간을 표시합니다.
            self.time_label.config(text=f"남은 시간: {self.time_left}초")

            # 남은 시간을 1초 줄입니다.
            self.time_left -= 1

            # 1000밀리초, 즉 1초 뒤에 count_down 함수를 다시 실행하도록 예약합니다.
            self.timer_job = self.root.after(1000, self.count_down)

        # 남은 시간이 0초가 되면 게임을 끝냅니다.
        else:
            # 게임 종료 처리를 담당하는 함수를 실행합니다.
            self.end_game()

    # 게임이 끝났을 때 실행되는 함수입니다.
    def end_game(self):
        # 게임이 더 이상 진행 중이 아니라고 표시합니다.
        self.is_playing = False

        # 시간 라벨을 0초로 표시합니다.
        self.time_label.config(text="남은 시간: 0초")

        # 원형 표적을 화면에서 숨깁니다.
        for ring, _ in self.target_rings:
            self.play_area.itemconfigure(ring, state="hidden")
        self.play_area.itemconfigure(self.target_text, state="hidden")

        # 시작 버튼을 다시 활성화해서 새 게임을 시작할 수 있게 합니다.
        self.start_button.config(state="normal")

        # 최종 점수를 팝업창으로 보여 줍니다.
        messagebox.showinfo(
            "게임 종료",
            f"최종 점수는 {self.score}점입니다!\n놓친 클릭: {self.miss_count}회",
        )


# 이 파일을 직접 실행했을 때만 아래 코드가 실행됩니다.
if __name__ == "__main__":
    # tkinter 프로그램의 기본 창을 만듭니다.
    root = tk.Tk()

    # 위에서 만든 게임 클래스를 이용해 실제 게임 화면을 준비합니다.
    game = ReactionClickGame(root)

    # tkinter 이벤트 반복을 시작합니다. 이 줄이 있어야 창이 계속 열려 있고 버튼 클릭도 처리됩니다.
    root.mainloop()
