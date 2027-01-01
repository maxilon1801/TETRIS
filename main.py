import tkinter as tk
import random
import json
import os

# King Retro Tetris — classic 10 x 20 Tetris with a green phosphor arcade look.
COLS, ROWS = 10, 20
CELL = 26
BOARD_W, BOARD_H = COLS * CELL, ROWS * CELL

# Each rotation is represented by coordinates inside a 4x4 box.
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
          [(0, 0), (1, 0), (1, 1), (1, 2)]],
}
COLORS = {
    "I": "#a7ff83", "O": "#e5ff78", "T": "#69e56b",
    "S": "#b9f36b", "Z": "#80d96a", "J": "#54c878", "L": "#d2ef72"
}
BG = "#07130b"
PANEL = "#0b1d10"
GRID = "#183821"
GLOW = "#9cff75"
DIM = "#477a4d"
WHITE = "#d5ffd0"
SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "king_retro_tetris_save.json")


def load_best():
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return int(json.load(f).get("best", 0))
    except (OSError, ValueError, TypeError):
        return 0


def save_best(value):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump({"best": value}, f)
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

    def rotated(self, direction=1):
        count = len(SHAPES[self.kind])
        self.rotation = (self.rotation + direction) % count


class RetroTetris:
    def __init__(self, root):
        self.root = root
        root.title("TETRIS")
        root.configure(bg=BG)
        root.resizable(False, False)
        root.bind("<KeyPress>", self.key_down)

        self.canvas = tk.Canvas(root, width=490, height=610, bg=BG,
                                highlightthickness=0)
        self.canvas.pack(padx=12, pady=12)
        self.best = load_best()
        self.konami_sequence = ["up", "up", "down", "down", "left", "right", "left", "right", "b", "a"]
        self.konami_progress = 0
        self.konami_message = False
        self.crown_mode = False
        self.crown_flash = 0
        self.evil_ticks = 0
        self.pieces_since_garbage = 0
        self.random_move_countdown = 0
        self.reset()
        self.draw()
        self.tick()

    def reset(self):
        self.board = [[None for _ in range(COLS)] for _ in range(ROWS)]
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
        self.spawn_piece()
        self.delay = 650
        self.last_drop = self.root.tk.call("after", "info") if False else None
        self.draw()

    def random_kind(self):
        if not self.bag:
            self.bag = list(SHAPES.keys())
            random.shuffle(self.bag)
        return self.bag.pop()

    def board_danger(self, board):
        """Higher score means a more awkward, dangerous board for the player."""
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
                    # Deeper holes are especially difficult to repair.
                    covered_holes += (ROWS - y)
            heights.append(column_height)
        aggregate_height = sum(heights)
        bumpiness = sum(abs(heights[i] - heights[i + 1]) for i in range(COLS - 1))
        wells = 0
        for x in range(COLS):
            left = heights[x - 1] if x > 0 else ROWS
            right = heights[x + 1] if x < COLS - 1 else ROWS
            if min(left, right) > heights[x]:
                wells += min(left, right) - heights[x]
        return aggregate_height * 1.0 + holes * 18 + covered_holes * 0.7 + bumpiness * 2.2 + wells * 1.5

    def worst_piece_for_board(self):
        """Choose the piece whose safest available landing still leaves the most danger."""
        worst_kind = random.choice(list(SHAPES))
        worst_score = float("-inf")
        for kind, rotations in SHAPES.items():
            best_for_kind = float("inf")
            for rotation, cells in enumerate(rotations):
                min_x = min(x for x, _ in cells)
                max_x = max(x for x, _ in cells)
                for px in range(-min_x, COLS - max_x):
                    py = -2
                    while True:
                        blocked = False
                        for cx, cy in cells:
                            bx, by = px + cx, py + cy + 1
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
                        bx, by = px + cx, py + cy
                        if by < 0 or by >= ROWS or bx < 0 or bx >= COLS:
                            valid = False
                            break
                        simulated[by][bx] = kind
                    if valid:
                        best_for_kind = min(best_for_kind, self.board_danger(simulated))
            if best_for_kind > worst_score:
                worst_score = best_for_kind
                worst_kind = kind
        return worst_kind

    def add_garbage_row(self):
        """Add a garbage row with a single gap, without instantly ending the game."""
        if any(self.board[0]):
            return
        heights = []
        for x in range(COLS):
            heights.append(next((ROWS - y for y in range(ROWS) if self.board[y][x]), 0))
        # Prefer a gap under a high column, making the hole awkward to reach.
        gap = max(range(COLS), key=lambda x: (heights[x], random.random() * 0.35))
        self.board.pop(0)
        self.board.append(["G" if x != gap else None for x in range(COLS)])

    def spawn_piece(self):
        self.current = Piece(self.next_kind)
        self.next_kind = self.worst_piece_for_board() if self.crown_mode else self.random_kind()
        if self.collides(self.current, 0, 0):
            self.game_over = True
            if self.score > self.best:
                self.best = self.score
                save_best(self.best)

    def collides(self, piece, dx, dy, rotation=None):
        cells = piece.cells if rotation is None else SHAPES[piece.kind][rotation]
        for x, y in cells:
            bx, by = piece.x + x + dx, piece.y + y + dy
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
        # Small classic-style wall kicks.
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
        self.lock_piece()

    def lock_piece(self):
        for x, y in self.current.cells:
            bx, by = self.current.x + x, self.current.y + y
            if 0 <= by < ROWS:
                self.board[by][bx] = self.current.kind
        self.clear_lines()
        if self.crown_mode:
            self.pieces_since_garbage += 1
            if self.pieces_since_garbage >= 4:
                self.pieces_since_garbage = 0
                self.add_garbage_row()
        self.spawn_piece()

    def clear_lines(self):
        full = [row for row in self.board if all(cell is not None for cell in row)]
        count = len(full)
        if count:
            self.board = [[None] * COLS for _ in range(count)] + [
                row for row in self.board if not all(cell is not None for cell in row)
            ]
            self.lines += count
            self.score += [0, 100, 300, 500, 800][count] * self.level
            self.level = self.lines // 10 + 1
            if self.score > self.best:
                self.best = self.score
                save_best(self.best)

    def key_down(self, event):
        key = event.keysym.lower()

        # Konami Code: Up, Up, Down, Down, Left, Right, Left, Right, B, A.
        expected = self.konami_sequence[self.konami_progress]
        if key == expected:
            self.konami_progress += 1
            if self.konami_progress == len(self.konami_sequence):
                self.konami_progress = 0
                self.konami_message = False
                self.crown_mode = True
                self.crown_flash = 0
                self.evil_ticks = 0
                self.pieces_since_garbage = 0
                self.random_move_countdown = 5
                self.board = [[None for _ in range(COLS)] for _ in range(ROWS)]
                self.score += 1000
                if self.score > self.best:
                    self.best = self.score
                    save_best(self.best)
                self.draw()
                return
        else:
            self.konami_progress = 1 if key == self.konami_sequence[0] else 0

        if self.konami_message and key not in ("a",):
            self.konami_message = False
        if key in ("p", "space") and key == "p":
            if not self.game_over:
                self.paused = not self.paused
            self.draw()
            return
        if key == "r":
            self.reset()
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
            else:
                self.lock_piece()
        elif key in ("up", "x"):
            self.rotate(1)
        elif key == "z":
            self.rotate(-1)
        elif key == "space":
            self.hard_drop()
        self.draw()

    def draw_cell(self, x, y, color, size=CELL, ox=22, oy=48):
        x1, y1 = ox + x * size, oy + y * size
        # Chunky beveled LCD-style blocks.
        self.canvas.create_rectangle(x1 + 1, y1 + 1, x1 + size - 2, y1 + size - 2,
                                     fill=color, outline="#d1ff9d", width=1)
        self.canvas.create_line(x1 + 3, y1 + 3, x1 + size - 4, y1 + 3,
                                fill="#e0ffad", width=2)
        self.canvas.create_line(x1 + 3, y1 + 3, x1 + 3, y1 + size - 4,
                                fill="#e0ffad", width=2)
        self.canvas.create_line(x1 + 4, y1 + size - 4, x1 + size - 4, y1 + size - 4,
                                fill="#315c2b", width=2)

    def draw(self):
        c = self.canvas
        c.delete("all")
        c.create_text(245, 20, text="TETRIS", fill=GLOW,
                      font=("Courier New", 19, "bold"))
        if self.crown_mode:
            crown_color = "#263b29" if (self.crown_flash // 5) % 2 == 0 else "#55704c"
            # Small crown watermark, intentionally low-contrast and easy to miss.
            c.create_polygon(447, 11, 453, 20, 460, 9, 467, 20, 474, 11,
                             471, 28, 450, 28, fill=crown_color,
                             outline="#344a35", width=1)
            c.create_rectangle(450, 28, 471, 31, fill=crown_color, outline="")
        c.create_rectangle(19, 45, 283, 573, outline=DIM, width=3)
        c.create_rectangle(22, 48, 282, 568, fill="#030a05", outline=GRID)

        for y in range(ROWS):
            for x in range(COLS):
                c.create_rectangle(22 + x * CELL, 48 + y * CELL,
                                   22 + (x + 1) * CELL, 48 + (y + 1) * CELL,
                                   outline=GRID, width=1)
                kind = self.board[y][x]
                if kind:
                    self.draw_cell(x, y, "#777b78" if kind == "G" else COLORS[kind])

        # Ghost landing position.
        if not self.game_over:
            ghost_y = self.current.y
            while not self.collides(self.current, 0, ghost_y - self.current.y + 1):
                ghost_y += 1
            for x, y in self.current.cells:
                by = ghost_y + y
                if by >= 0:
                    xx, yy = 22 + (self.current.x + x) * CELL, 48 + by * CELL
                    c.create_rectangle(xx + 5, yy + 5, xx + CELL - 5, yy + CELL - 5,
                                       outline=DIM, width=2)

            for x, y in self.current.cells:
                bx, by = self.current.x + x, self.current.y + y
                if by >= 0:
                    self.draw_cell(bx, by, COLORS[self.current.kind])

        # Right-hand information panel.
        c.create_text(365, 65, text="STATUS", fill=GLOW,
                      font=("Courier New", 13, "bold"))
        c.create_text(365, 92, text=f"SCORE\n{self.score:06d}", fill=WHITE,
                      font=("Courier New", 12, "bold"), justify="center")
        c.create_text(365, 155, text=f"BEST\n{self.best:06d}", fill=WHITE,
                      font=("Courier New", 12, "bold"), justify="center")
        c.create_text(365, 218, text=f"LINES\n{self.lines:03d}", fill=WHITE,
                      font=("Courier New", 12, "bold"), justify="center")
        c.create_text(365, 281, text=f"LEVEL\n{self.level:02d}", fill=WHITE,
                      font=("Courier New", 12, "bold"), justify="center")
        c.create_text(365, 345, text="NEXT", fill=GLOW,
                      font=("Courier New", 13, "bold"))
        for x, y in SHAPES[self.next_kind][0]:
            px, py = 325 + x * 20, 365 + y * 20
            c.create_rectangle(px + 1, py + 1, px + 18, py + 18,
                               fill=COLORS[self.next_kind], outline="#d1ff9d")

        c.create_text(365, 460, text="CONTROLS", fill=GLOW,
                      font=("Courier New", 12, "bold"))
        c.create_text(365, 510, text="← → MOVE\n↓ SOFT DROP\n↑ / X ROTATE\nZ REVERSE\nSPACE DROP\nP PAUSE  R RESET",
                      fill=WHITE, font=("Courier New", 9, "bold"),
                      justify="center")
        c.create_text(245, 590, text="ONE MORE GAME...  INSERT COIN: NEVER",
                      fill=DIM, font=("Courier New", 9, "bold"))

        if self.paused:
            self.overlay("PAUSED", "PRESS P TO RESUME")
        elif self.game_over:
            self.overlay("GAME OVER", "PRESS R TO RESTART")

    def overlay(self, title, subtitle):
        c = self.canvas
        c.create_rectangle(39, 245, 263, 350, fill="#06150a",
                           outline=GLOW, width=3)
        c.create_text(151, 280, text=title, fill=GLOW,
                      font=("Courier New", 20, "bold"))
        c.create_text(151, 315, text=subtitle, fill=WHITE,
                      font=("Courier New", 9, "bold"))

    def tick(self):
        if not self.paused and not self.game_over:
            if self.crown_mode:
                self.evil_ticks += 1
                self.crown_flash += 1

                # Every few seconds, the game quietly nudges or rotates the active piece.
                self.random_move_countdown -= 1
                if self.random_move_countdown <= 0:
                    if random.random() < 0.42:
                        interference = random.choice(("left", "right", "rotate"))
                        if interference == "left":
                            self.move(-1, 0)
                        elif interference == "right":
                            self.move(1, 0)
                        else:
                            self.rotate(random.choice((-1, 1)))
                    self.random_move_countdown = random.randint(3, 7)

                # The hidden mode gradually accelerates beyond normal level speed.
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
            self.delay = max(65, self.delay - (1 if self.evil_ticks % 45 == 0 else 0))
        else:
            self.delay = normal_delay
        self.root.after(self.delay, self.tick)


if __name__ == "__main__":
    window = tk.Tk()
    game = RetroTetris(window)
    window.mainloop()
