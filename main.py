
import tkinter as tk
import random
import json
import os
import time

# ==========================================
# TETRIS v1.1.0 — KING RETRO TETRIS
# ==========================================

COLS, ROWS = 10, 20
CELL = 26
BOARD_W, BOARD_H = COLS * CELL, ROWS * CELL

BG = "#07130b"
PANEL = "#0b1d10"
GRID = "#183821"
GLOW = "#9cff75"
DIM = "#477a4d"
WHITE = "#d5ffd0"

SAVE_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "tetris_save.json"
)

SHAPES = {
    "I": [[(0, 1), (1, 1), (2, 1), (3, 1)],
          [(2, 0), (2, 1), (2, 2), (2, 3)]],
    "O": [[(1, 1), (2, 1), (1, 2), (2, 2)]],
    "T": [[(1, 0), (0, 1), (1, 1), (2, 1)],
          [(1, 0), (1, 1), (2, 1), (1, 2)],
          [(0, 1), (1, 1), (2, 1), (1, 2)],
          [(1, 0), (0, 1), (1, 1), (1, 2)]],
    "S": [[(1, 0), (2, 0), (0, 1), (1, 1)],
          [(1, 0), (1, 1), (2, 1), (2, 2)]],
    "Z": [[(0, 0), (1, 0), (1, 1), (2, 1)],
          [(2, 0), (1, 1), (2, 1), (1, 2)]],
    "J": [[(0, 0), (0, 1), (1, 1), (2, 1)],
          [(1, 0), (2, 0), (1, 1), (1, 2)],
          [(0, 1), (1, 1), (2, 1), (2, 2)],
          [(1, 0), (1, 1), (0, 2), (1, 2)]],
    "L": [[(2, 0), (0, 1), (1, 1), (2, 1)],
          [(1, 0), (1, 1), (1, 2), (2, 2)],
          [(0, 1), (1, 1), (2, 1), (0, 2)],
          [(0, 0), (1, 0), (1, 1), (1, 2)]]
}

COLORS = {
    "I": "#a7ff83",
    "O": "#e5ff78",
    "T": "#69e56b",
    "S": "#b9f36b",
    "Z": "#80d96a",
    "J": "#54c878",
    "L": "#d2ef72"
}

ACHIEVEMENTS = {
    "first_steps": {
        "name": "First Steps",
        "description": "Play your first game."
    },
    "line_cleaner": {
        "name": "Line Cleaner",
        "description": "Clear 10 lines in total."
    },
    "tetris_master": {
        "name": "Tetris Master",
        "description": "Clear 100 lines in total."
    },
    "getting_serious": {
        "name": "Getting Serious",
        "description": "Reach level 10."
    },
    "high_roller": {
        "name": "High Roller",
        "description": "Score 10,000 points in one game."
    },
    "veteran": {
        "name": "Veteran",
        "description": "Play 50 games."
    }
}


def load_save():
    defaults = {
        "best": 0,
        "games_played": 0,
        "total_lines": 0,
        "total_pieces": 0,
        "highest_level": 1,
        "total_play_seconds": 0,
        "achievements": []
    }

    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            return defaults

        for key, value in defaults.items():
            if key not in data:
                data[key] = value

        return data

    except (OSError, ValueError, TypeError):
        return defaults


def save_data(data):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
    except OSError:
        pass


class Piece:
    def __init__(self, kind):
        self.kind = kind
        self.rotation = 0
        self.x = 3
        self.y = -1

    @property
    def cells(self):
        return SHAPES[self.kind][self.rotation]


class RetroTetris:
    def __init__(self, root):
        self.root = root
        root.title("TETRIS")
        root.configure(bg=BG)
        root.resizable(False, False)
        root.bind("<KeyPress>", self.key_down)
        root.protocol("WM_DELETE_WINDOW", self.close_game)

        self.canvas = tk.Canvas(
            root,
            width=490,
            height=610,
            bg=BG,
            highlightthickness=0
        )
        self.canvas.pack(padx=12, pady=12)

        self.data = load_save()

        self.best = int(self.data["best"])
        self.session_started = time.monotonic()
        self.screen = "game"

        self.konami_sequence = [
            "up", "up", "down", "down",
            "left", "right", "left", "right", "b", "a"
        ]
        self.konami_progress = 0

        self.crown_mode = False
        self.crown_flash = 0
        self.evil_ticks = 0
        self.pieces_since_garbage = 0
        self.random_move_countdown = 0

        self.reset(new_game=True)
        self.draw()
        self.tick()

    # ==========================================
    # SAVING AND STATISTICS
    # ==========================================

    def save_progress(self):
        elapsed = time.monotonic() - self.session_started
        self.data["total_play_seconds"] += max(0, int(elapsed))
        self.session_started = time.monotonic()

        self.data["best"] = self.best
        save_data(self.data)

    def unlock(self, achievement_id):
        unlocked = self.data["achievements"]

        if achievement_id not in unlocked:
            unlocked.append(achievement_id)
            self.save_progress()

    def check_achievements(self):
        if self.data["games_played"] >= 1:
            self.unlock("first_steps")

        if self.data["total_lines"] >= 10:
            self.unlock("line_cleaner")

        if self.data["total_lines"] >= 100:
            self.unlock("tetris_master")

        if self.level >= 10:
            self.unlock("getting_serious")

        if self.score >= 10000:
            self.unlock("high_roller")

        if self.data["games_played"] >= 50:
            self.unlock("veteran")

    def format_time(self, seconds):
        seconds = int(seconds)
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        remaining = seconds % 60
        return f"{hours}h {minutes}m {remaining}s"

    def close_game(self):
        self.save_progress()
        self.root.destroy()

    # ==========================================
    # GAME SETUP
    # ==========================================

    def reset(self, new_game=False):
        self.board = [
            [None for _ in range(COLS)]
            for _ in range(ROWS)
        ]

        self.crown_mode = False
        self.crown_flash = 0
        self.evil_ticks = 0
        self.pieces_since_garbage = 0
        self.random_move_countdown = 0

        self.score = 0
        self.lines = 0
        self.level = 1

        self.paused = False
        self.game_over = False

        self.bag = []
        self.next_kind = self.random_kind()

        self.delay = 650

        if new_game:
            self.data["games_played"] += 1
            self.check_achievements()
            self.save_progress()

        self.spawn_piece()
        self.draw()

    def random_kind(self):
        if not self.bag:
            self.bag = list(SHAPES.keys())
            random.shuffle(self.bag)
        return self.bag.pop()

    # ==========================================
    # CROWN MODE
    # ==========================================

    def board_danger(self, board):
        heights = []
        holes = 0
        covered_holes = 0

        for x in range(COLS):
            column_height = 0
            seen_block = False

            for y in range(ROWS):
                if board[y][x] is not None:
                    if not seen_block:
                        column_height = ROWS - y
                        seen_block = True
                elif seen_block:
                    holes += 1
                    covered_holes += ROWS - y

            heights.append(column_height)

        aggregate_height = sum(heights)
        bumpiness = sum(
            abs(heights[i] - heights[i + 1])
            for i in range(COLS - 1)
        )

        wells = 0

        for x in range(COLS):
            left = heights[x - 1] if x > 0 else ROWS
            right = heights[x + 1] if x < COLS - 1 else ROWS

            if min(left, right) > heights[x]:
                wells += min(left, right) - heights[x]

        return (
            aggregate_height
            + holes * 18
            + covered_holes * 0.7
            + bumpiness * 2.2
            + wells * 1.5
        )

    def worst_piece_for_board(self):
        worst_kind = random.choice(list(SHAPES))
        worst_score = float("-inf")

        for kind, rotations in SHAPES.items():
            best_for_kind = float("inf")

            for rotation, cells in enumerate(rotations):
                min_x = min(x for x, _ in cells)
                max_x = max(x for x, _ in cells)

                for px in range(-min_x, COLS - max_x + 1):
                    py = -2

                    while True:
                        blocked = False

                        for cx, cy in cells:
                            bx = px + cx
                            by = py + cy + 1

                            if bx < 0 or bx >= COLS or by >= ROWS:
                                blocked = True
                                break

                            if by >= 0 and self.board[by][bx] is not None:
                                blocked = True
                                break

                        if blocked:
                            break

                        py += 1

                    simulated = [row[:] for row in self.board]
                    valid = True

                    for cx, cy in cells:
                        bx = px + cx
                        by = py + cy

                        if by < 0 or by >= ROWS or bx < 0 or bx >= COLS:
                            valid = False
                            break

                        simulated[by][bx] = kind

                    if valid:
                        best_for_kind = min(
                            best_for_kind,
                            self.board_danger(simulated)
                        )

            if best_for_kind > worst_score:
                worst_score = best_for_kind
                worst_kind = kind

        return worst_kind

    def add_garbage_row(self):
        if any(self.board[0]):
            return

        heights = []

        for x in range(COLS):
            heights.append(
                next(
                    (
                        ROWS - y
                        for y in range(ROWS)
                        if self.board[y][x]
                    ),
                    0
                )
            )

        gap = max(
            range(COLS),
            key=lambda x: (heights[x], random.random() * 0.35)
        )

        self.board.pop(0)
        self.board.append([
            "G" if x != gap else None
            for x in range(COLS)
        ])

    # ==========================================
    # PIECES AND COLLISIONS
    # ==========================================

    def spawn_piece(self):
        self.current = Piece(self.next_kind)

        if self.crown_mode:
            self.next_kind = self.worst_piece_for_board()
        else:
            self.next_kind = self.random_kind()

        if self.collides(self.current, 0, 0):
            self.game_over = True

            if self.score > self.best:
                self.best = self.score

            self.check_achievements()
            self.save_progress()

    def collides(self, piece, dx, dy, rotation=None):
        cells = (
            piece.cells
            if rotation is None
            else SHAPES[piece.kind][rotation]
        )

        for x, y in cells:
            bx = piece.x + x + dx
            by = piece.y + y + dy

            if bx < 0 or bx >= COLS or by >= ROWS:
                return True

            if by >= 0 and self.board[by][bx] is not None:
                return True

        return False

    def move(self, dx, dy):
        if not self.collides(self.current, dx, dy):
            self.current.x += dx
            self.current.y += dy
            return True

        return False

    def rotate(self, direction=1):
        count = len(SHAPES[self.current.kind])
        new_rotation = (self.current.rotation + direction) % count

        for kick in (0, -1, 1, -2, 2):
            if not self.collides(self.current, kick, 0, new_rotation):
                self.current.x += kick
                self.current.rotation = new_rotation
                return

    def hard_drop(self):
        if self.paused or self.game_over:
            return

        distance = 0

        while self.move(0, 1):
            distance += 1

        self.score += distance * 2
        self.check_achievements()
        self.lock_piece()

    def lock_piece(self):
        for x, y in self.current.cells:
            bx = self.current.x + x
            by = self.current.y + y

            if 0 <= by < ROWS:
                self.board[by][bx] = self.current.kind

        self.data["total_pieces"] += 1

        self.clear_lines()

        if self.crown_mode:
            self.pieces_since_garbage += 1

            if self.pieces_since_garbage >= 4:
                self.pieces_since_garbage = 0
                self.add_garbage_row()

        self.check_achievements()
        self.save_progress()
        self.spawn_piece()

    def clear_lines(self):
        full = [
            row for row in self.board
            if all(cell is not None for cell in row)
        ]

        count = len(full)

        if count:
            self.board = (
                [[None] * COLS for _ in range(count)]
                + [
                    row for row in self.board
                    if not all(cell is not None for cell in row)
                ]
            )

            self.lines += count
            self.data["total_lines"] += count

            self.score += [0, 100, 300, 500, 800][count] * self.level

            self.level = self.lines // 10 + 1

            self.data["highest_level"] = max(
                self.data["highest_level"],
                self.level
            )

            if self.score > self.best:
                self.best = self.score

            self.check_achievements()
            self.save_progress()

    # ==========================================
    # KEYBOARD CONTROLS
    # ==========================================

    def key_down(self, event):
        key = event.keysym.lower()

        # Statistics and achievements screens
        if self.screen != "game":
            if key == "escape":
                self.screen = "game"
                self.draw()
            elif key == "t":
                self.screen = "statistics"
                self.draw()
            elif key == "h":
                self.screen = "achievements"
                self.draw()
            return

        if key == "t":
            self.screen = "statistics"
            self.draw()
            return

        if key == "h":
            self.screen = "achievements"
            self.draw()
            return

        # Konami Code
        expected = self.konami_sequence[self.konami_progress]

        if key == expected:
            self.konami_progress += 1

            if self.konami_progress == len(self.konami_sequence):
                self.konami_progress = 0
                self.crown_mode = True
                self.crown_flash = 0
                self.evil_ticks = 0
                self.pieces_since_garbage = 0
                self.random_move_countdown = 5

                self.board = [
                    [None for _ in range(COLS)]
                    for _ in range(ROWS)
                ]

                self.score += 1000

                if self.score > self.best:
                    self.best = self.score

                self.check_achievements()
                self.save_progress()
                self.draw()
                return
        else:
            self.konami_progress = (
                1 if key == self.konami_sequence[0] else 0
            )

        if key == "p":
            if not self.game_over:
                self.paused = not self.paused
            self.draw()
            return

        if key == "r":
            self.screen = "game"
            self.reset(new_game=True)
            return

        if self.paused or self.game_over:
            return

        if key in ("left", "a"):
            self.move(-1, 0)

        elif key in ("right", "d"):
            self.move(1, 0)

        elif key in ("down", "s"):
            if self.move(0, 1):
                self.score += 1
                self.check_achievements()
            else:
                self.lock_piece()

        elif key in ("up", "x"):
            self.rotate(1)

        elif key == "z":
            self.rotate(-1)

        elif key == "space":
            self.hard_drop()

        self.draw()

    # ==========================================
    # DRAWING
    # ==========================================

    def draw_cell(self, x, y, color, size=CELL, ox=22, oy=48):
        x1 = ox + x * size
        y1 = oy + y * size

        self.canvas.create_rectangle(
            x1 + 1, y1 + 1,
            x1 + size - 2, y1 + size - 2,
            fill=color,
            outline="#d1ff9d",
            width=1
        )

        self.canvas.create_line(
            x1 + 3, y1 + 3,
            x1 + size - 4, y1 + 3,
            fill="#e0ffad",
            width=2
        )

        self.canvas.create_line(
            x1 + 3, y1 + 3,
            x1 + 3, y1 + size - 4,
            fill="#e0ffad",
            width=2
        )

        self.canvas.create_line(
            x1 + 4, y1 + size - 4,
            x1 + size - 4, y1 + size - 4,
            fill="#315c2b",
            width=2
        )

    def draw(self):
        c = self.canvas
        c.delete("all")

        if self.screen == "statistics":
            self.draw_statistics()
            return

        if self.screen == "achievements":
            self.draw_achievements()
            return

        c.create_text(
            245, 20,
            text="TETRIS",
            fill=GLOW,
            font=("Courier New", 19, "bold")
        )

        if self.crown_mode:
            crown_color = (
                "#263b29"
                if (self.crown_flash // 5) % 2 == 0
                else "#55704c"
            )

            c.create_polygon(
                447, 11, 453, 20, 460, 9,
                467, 20, 474, 11,
                471, 28, 450, 28,
                fill=crown_color,
                outline="#344a35",
                width=1
            )

            c.create_rectangle(
                450, 28, 471, 31,
                fill=crown_color,
                outline=""
            )

        c.create_rectangle(19, 45, 283, 573, outline=DIM, width=3)
        c.create_rectangle(22, 48, 282, 568, fill="#030a05", outline=GRID)

        for y in range(ROWS):
            for x in range(COLS):
                c.create_rectangle(
                    22 + x * CELL,
                    48 + y * CELL,
                    22 + (x + 1) * CELL,
                    48 + (y + 1) * CELL,
                    outline=GRID,
                    width=1
                )

                kind = self.board[y][x]

                if kind:
                    color = "#777b78" if kind == "G" else COLORS[kind]
                    self.draw_cell(x, y, color)

        # Ghost piece
        if not self.game_over:
            ghost_y = self.current.y

            while not self.collides(
                self.current,
                0,
                ghost_y - self.current.y + 1
            ):
                ghost_y += 1

            for x, y in self.current.cells:
                by = ghost_y + y

                if by >= 0:
                    xx = 22 + (self.current.x + x) * CELL
                    yy = 48 + by * CELL

                    c.create_rectangle(
                        xx + 5, yy + 5,
                        xx + CELL - 5, yy + CELL - 5,
                        outline=DIM,
                        width=2
                    )

            for x, y in self.current.cells:
                bx = self.current.x + x
                by = self.current.y + y

                if by >= 0:
                    self.draw_cell(bx, by, COLORS[self.current.kind])

        # Right panel
        c.create_text(
            365, 65,
            text="STATUS",
            fill=GLOW,
            font=("Courier New", 13, "bold")
        )

        c.create_text(
            365, 92,
            text=f"SCORE\n{self.score:06d}",
            fill=WHITE,
            font=("Courier New", 12, "bold"),
            justify="center"
        )

        c.create_text(
            365, 155,
            text=f"BEST\n{self.best:06d}",
            fill=WHITE,
            font=("Courier New", 12, "bold"),
            justify="center"
        )

        c.create_text(
            365, 218,
            text=f"LINES\n{self.lines:03d}",
            fill=WHITE,
            font=("Courier New", 12, "bold"),
            justify="center"
        )

        c.create_text(
            365, 281,
            text=f"LEVEL\n{self.level:02d}",
            fill=WHITE,
            font=("Courier New", 12, "bold"),
            justify="center"
        )

        c.create_text(
            365, 345,
            text="NEXT",
            fill=GLOW,
            font=("Courier New", 13, "bold")
        )

        for x, y in SHAPES[self.next_kind][0]:
            px = 325 + x * 20
            py = 365 + y * 20

            c.create_rectangle(
                px + 1, py + 1,
                px + 18, py + 18,
                fill=COLORS[self.next_kind],
                outline="#d1ff9d"
            )

        c.create_text(
            365, 460,
            text="CONTROLS",
            fill=GLOW,
            font=("Courier New", 12, "bold")
        )

        c.create_text(
            365, 510,
            text=(
                "← → MOVE\n"
                "↓ SOFT DROP\n"
                "↑ / X ROTATE\n"
                "Z REVERSE\n"
                "SPACE DROP\n"
                "P PAUSE  R RESET"
            ),
            fill=WHITE,
            font=("Courier New", 9, "bold"),
            justify="center"
        )

        c.create_text(
            245, 590,
            text="T: STATS   H: ACHIEVEMENTS",
            fill=DIM,
            font=("Courier New", 9, "bold")
        )

        if self.paused:
            self.overlay("PAUSED", "PRESS P TO RESUME")

        elif self.game_over:
            self.overlay("GAME OVER", "PRESS R TO RESTART")

    # ==========================================
    # STATISTICS SCREEN
    # ==========================================

    def draw_statistics(self):
        c = self.canvas

        c.create_text(
            245, 55,
            text="STATISTICS",
            fill=GLOW,
            font=("Courier New", 22, "bold")
        )

        c.create_line(65, 85, 425, 85, fill=DIM, width=2)

        stats = [
            ("GAMES PLAYED", self.data["games_played"]),
            ("TOTAL LINES", self.data["total_lines"]),
            ("PIECES PLACED", self.data["total_pieces"]),
            ("HIGHEST SCORE", self.best),
            ("HIGHEST LEVEL", self.data["highest_level"]),
            (
                "TOTAL PLAYTIME",
                self.format_time(
                    self.data["total_play_seconds"]
                    + time.monotonic() - self.session_started
                )
            )
        ]

        y = 125

        for label, value in stats:
            c.create_text(
                245, y,
                text=label,
                fill=DIM,
                font=("Courier New", 11, "bold")
            )

            c.create_text(
                245, y + 25,
                text=str(value),
                fill=WHITE,
                font=("Courier New", 16, "bold")
            )

            y += 65

        c.create_text(
            245, 570,
            text="PRESS ESC TO RETURN",
            fill=GLOW,
            font=("Courier New", 10, "bold")
        )

    # ==========================================
    # ACHIEVEMENTS SCREEN
    # ==========================================

    def draw_achievements(self):
        c = self.canvas

        unlocked = self.data["achievements"]

        c.create_text(
            245, 45,
            text="ACHIEVEMENTS",
            fill=GLOW,
            font=("Courier New", 21, "bold")
        )

        c.create_text(
            245, 78,
            text=f"UNLOCKED: {len(unlocked)} / {len(ACHIEVEMENTS)}",
            fill=WHITE,
            font=("Courier New", 11, "bold")
        )

        y = 125

        for achievement_id, achievement in ACHIEVEMENTS.items():
            is_unlocked = achievement_id in unlocked

            if is_unlocked:
                status = "[UNLOCKED]"
                color = GLOW
            else:
                status = "[LOCKED]"
                color = DIM

            c.create_text(
                245, y,
                text=f"{status}  {achievement['name']}",
                fill=color,
                font=("Courier New", 11, "bold")
            )

            c.create_text(
                245, y + 23,
                text=achievement["description"],
                fill=WHITE if is_unlocked else DIM,
                font=("Courier New", 8)
            )

            y += 65

        c.create_text(
            245, 570,
            text="PRESS ESC TO RETURN",
            fill=GLOW,
            font=("Courier New", 10, "bold")
        )

    # ==========================================
    # OVERLAY
    # ==========================================

    def overlay(self, title, subtitle):
        c = self.canvas

        c.create_rectangle(
            39, 245, 263, 350,
            fill="#06150a",
            outline=GLOW,
            width=3
        )

        c.create_text(
            151, 280,
            text=title,
            fill=GLOW,
            font=("Courier New", 20, "bold")
        )

        c.create_text(
            151, 315,
            text=subtitle,
            fill=WHITE,
            font=("Courier New", 9, "bold")
        )

    # ==========================================
    # GAME LOOP
    # ==========================================

    def tick(self):
        if self.screen == "game" and not self.paused and not self.game_over:

            if self.crown_mode:
                self.evil_ticks += 1
                self.crown_flash += 1

                self.random_move_countdown -= 1

                if self.random_move_countdown <= 0:
                    if random.random() < 0.42:
                        interference = random.choice(
                            ("left", "right", "rotate")
                        )

                        if interference == "left":
                            self.move(-1, 0)

                        elif interference == "right":
                            self.move(1, 0)

                        else:
                            self.rotate(random.choice((-1, 1)))

                    self.random_move_countdown = random.randint(3, 7)

                if self.evil_ticks % 90 == 0:
                    self.delay = max(65, self.delay - 18)

            if self.move(0, 1):
                pass
            else:
                self.lock_piece()

            self.draw()

        normal_delay = max(90, 650 - (self.level - 1) * 55)

        if self.crown_mode:
            self.delay = min(self.delay or normal_delay, normal_delay)
            self.delay = max(
                65,
                self.delay - (1 if self.evil_ticks % 45 == 0 else 0)
            )
        else:
            self.delay = normal_delay

        self.root.after(self.delay, self.tick)


if __name__ == "__main__":
    window = tk.Tk()
    game = RetroTetris(window)
    window.mainloop()
