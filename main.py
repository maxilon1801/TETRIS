
import tkinter as tk
import random
import json
import os
import time
import shutil
from datetime import date
from cryptography.fernet import Fernet, InvalidToken

# ==========================================
# TETRIS v1.3.1 — KING RETRO TETRIS
# ==========================================

VERSION = "1.3.1"

COLS, ROWS = 10, 20
CELL = 26

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(BASE_DIR, "tetris_save.json")
KEY_FILE = os.path.join(BASE_DIR, "tetris.key")
BACKUP_FILE = SAVE_FILE + ".bak"

SAVE_FORMAT = "TETRIS_ENCRYPTED_V1"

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

BASE_COLORS = {
    "I": "#a7ff83", "O": "#e5ff78",
    "T": "#69e56b", "S": "#b9f36b",
    "Z": "#80d96a", "J": "#54c878",
    "L": "#d2ef72", "G": "#777b78"
}

THEMES = {
    "classic": {
        "name": "Classic Green",
        "unlock": "Unlocked from the start",
        "bg": "#07130b",
        "grid": "#183821",
        "glow": "#9cff75",
        "dim": "#477a4d",
        "white": "#d5ffd0",
        "blocks": BASE_COLORS
    },
    "ocean": {
        "name": "Deep Ocean",
        "unlock": "Clear 25 lines in total",
        "bg": "#06121c",
        "grid": "#174057",
        "glow": "#62dfff",
        "dim": "#39758c",
        "white": "#d4f5ff",
        "blocks": {
            "I": "#72e5ff", "O": "#b1f4ff",
            "T": "#49b8e8", "S": "#71d9c8",
            "Z": "#438fc9", "J": "#559fe8",
            "L": "#a2e8ef", "G": "#777b78"
        }
    },
    "sunset": {
        "name": "Sunset Arcade",
        "unlock": "Complete 1 Daily Challenge",
        "bg": "#1b0c19",
        "grid": "#542344",
        "glow": "#ff9bce",
        "dim": "#a65383",
        "white": "#ffe0f0",
        "blocks": {
            "I": "#ffb5a7", "O": "#ffe29a",
            "T": "#ff7eb6", "S": "#f7a8d8",
            "Z": "#e66b8e", "J": "#c77dff",
            "L": "#ffd0a1", "G": "#777b78"
        }
    },
    "violet": {
        "name": "Neon Violet",
        "unlock": "Play 10 games",
        "bg": "#10091e",
        "grid": "#38235c",
        "glow": "#c69bff",
        "dim": "#7655a8",
        "white": "#eee0ff",
        "blocks": {
            "I": "#c6a0ff", "O": "#e6c6ff",
            "T": "#a77aff", "S": "#8fcbff",
            "Z": "#e28cff", "J": "#8b83ff",
            "L": "#d3b2ff", "G": "#777b78"
        }
    },
    "gold": {
        "name": "Royal Gold",
        "unlock": "Clear 100 lines in total",
        "bg": "#171206",
        "grid": "#554018",
        "glow": "#ffd75e",
        "dim": "#9b7932",
        "white": "#fff1bd",
        "blocks": {
            "I": "#ffe58a", "O": "#fff5b0",
            "T": "#e9bd50", "S": "#d8d078",
            "Z": "#f0a94d", "J": "#cda64f",
            "L": "#ffe0a0", "G": "#777b78"
        }
    }
}

ACHIEVEMENTS = {
    "first_steps": ("First Steps", "Play your first game."),
    "line_cleaner": ("Line Cleaner", "Clear 10 lines in total."),
    "tetris_master": ("Tetris Master", "Clear 100 lines in total."),
    "getting_serious": ("Getting Serious", "Reach level 10."),
    "high_roller": ("High Roller", "Score 10,000 points in one game."),
    "veteran": ("Veteran", "Play 50 games.")
}

# ==========================================
# RANDOM DAILY MISSION POOL
# ==========================================

MISSION_TEMPLATES = [
    {
        "id": "lines_10",
        "title": "Line Cleaner",
        "description": "Clear 10 lines.",
        "type": "lines",
        "target": 10,
        "reward": 400
    },
    {
        "id": "lines_15",
        "title": "Line Machine",
        "description": "Clear 15 lines.",
        "type": "lines",
        "target": 15,
        "reward": 600
    },
    {
        "id": "lines_25",
        "title": "Line Legend",
        "description": "Clear 25 lines.",
        "type": "lines",
        "target": 25,
        "reward": 1000
    },
    {
        "id": "score_3000",
        "title": "Score Hunter",
        "description": "Earn 3,000 points.",
        "type": "score",
        "target": 3000,
        "reward": 400
    },
    {
        "id": "score_5000",
        "title": "Point Collector",
        "description": "Earn 5,000 points.",
        "type": "score",
        "target": 5000,
        "reward": 750
    },
    {
        "id": "score_10000",
        "title": "High Roller",
        "description": "Earn 10,000 points.",
        "type": "score",
        "target": 10000,
        "reward": 1200
    },
    {
        "id": "tetris_1",
        "title": "Tetris Expert",
        "description": "Clear 1 Tetris.",
        "type": "tetrises",
        "target": 1,
        "reward": 500
    },
    {
        "id": "tetris_2",
        "title": "Tetris Master",
        "description": "Clear 2 Tetrises.",
        "type": "tetrises",
        "target": 2,
        "reward": 1000
    },
    {
        "id": "tetris_3",
        "title": "Tetris Legend",
        "description": "Clear 3 Tetrises.",
        "type": "tetrises",
        "target": 3,
        "reward": 1500
    },
    {
        "id": "pieces_25",
        "title": "Piece Placer",
        "description": "Place 25 pieces.",
        "type": "pieces",
        "target": 25,
        "reward": 400
    },
    {
        "id": "pieces_50",
        "title": "Piece Professional",
        "description": "Place 50 pieces.",
        "type": "pieces",
        "target": 50,
        "reward": 800
    },
    {
        "id": "pieces_100",
        "title": "Piece Marathon",
        "description": "Place 100 pieces.",
        "type": "pieces",
        "target": 100,
        "reward": 1500
    }
]

MISSION_BONUS = 1500


# ==========================================
# ENCRYPTED SAVE SYSTEM
# ==========================================

def default_save():
    return {
        "best": 0,
        "games_played": 0,
        "total_lines": 0,
        "total_pieces": 0,
        "highest_level": 1,
        "total_play_seconds": 0,
        "achievements": [],
        "theme": "classic",
        "daily": {},
        "daily_completions": 0,
        "daily_missions": {
            "date": "",
            "missions": [],
            "bonus_claimed": False
        },
        "personal_records": {
            "highest_score": {"value": 0, "date": None},
            "most_lines": {"value": 0, "date": None},
            "highest_level": {"value": 1, "date": None},
            "most_tetrises": {"value": 0, "date": None},
            "longest_game": {"value": 0, "date": None}
        }
    }


def get_encryption_key(create=False):
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as file:
            key = file.read()

        Fernet(key)
        return key

    if not create:
        raise FileNotFoundError("Encryption key is missing.")

    key = Fernet.generate_key()

    with open(KEY_FILE, "xb") as file:
        file.write(key)

    return key


def encrypt_save(data):
    key = get_encryption_key(create=True)
    fernet = Fernet(key)

    raw_data = json.dumps(data).encode("utf-8")
    encrypted = fernet.encrypt(raw_data)

    return {
        "format": SAVE_FORMAT,
        "data": encrypted.decode("utf-8")
    }


def decrypt_save(wrapper):
    if wrapper.get("format") != SAVE_FORMAT:
        raise ValueError("Unknown save format.")

    key = get_encryption_key(create=False)
    fernet = Fernet(key)

    encrypted = wrapper["data"].encode("utf-8")
    decrypted = fernet.decrypt(encrypted)

    data = json.loads(decrypted.decode("utf-8"))

    if not isinstance(data, dict):
        raise ValueError("Invalid save data.")

    return data


def load_save_file(path):
    with open(path, "r", encoding="utf-8") as file:
        content = json.load(file)

    if not isinstance(content, dict):
        raise ValueError("Invalid save file.")

    if content.get("format") == SAVE_FORMAT:
        return decrypt_save(content), True

    return content, False


def normalize_save(data):
    defaults = default_save()

    for key, value in defaults.items():
        if key not in data:
            data[key] = value

    if not isinstance(data.get("achievements"), list):
        data["achievements"] = []

    if not isinstance(data.get("daily"), dict):
        data["daily"] = {}

    if data.get("theme") not in THEMES:
        data["theme"] = "classic"

    if not isinstance(data.get("daily_missions"), dict):
        data["daily_missions"] = defaults["daily_missions"].copy()

    missions_data = data["daily_missions"]

    if not isinstance(missions_data.get("missions"), list):
        missions_data["missions"] = []

    if not isinstance(missions_data.get("date"), str):
        missions_data["date"] = ""

    missions_data["bonus_claimed"] = bool(
        missions_data.get("bonus_claimed", False)
    )

    if not isinstance(data.get("personal_records"), dict):
        data["personal_records"] = {}

    record_defaults = defaults["personal_records"]

    for key, default_record in record_defaults.items():
        record = data["personal_records"].get(key)

        if not isinstance(record, dict):
            data["personal_records"][key] = default_record.copy()
            continue

        try:
            record["value"] = max(0, int(record.get("value", 0)))
        except (ValueError, TypeError):
            record["value"] = default_record["value"]

        if not isinstance(record.get("date"), (str, type(None))):
            record["date"] = None

    for key in (
        "best",
        "games_played",
        "total_lines",
        "total_pieces",
        "highest_level",
        "total_play_seconds",
        "daily_completions"
    ):
        try:
            data[key] = max(0, int(data[key]))
        except (ValueError, TypeError):
            data[key] = defaults[key]

    return data


def load_save():
    if not os.path.exists(SAVE_FILE):
        return default_save()

    try:
        data, was_encrypted = load_save_file(SAVE_FILE)
        data = normalize_save(data)

        if not was_encrypted:
            print("Migrating old save...")
            save_data(data)
            print("Save migration complete!")

        return data

    except (
        OSError,
        ValueError,
        TypeError,
        InvalidToken,
        KeyError
    ) as error:

        print("Primary save could not be loaded:", error)
        print("Attempting backup recovery...")

    try:
        data, was_encrypted = load_save_file(BACKUP_FILE)
        data = normalize_save(data)

        print("Backup recovery successful!")
        save_data(data)
        return data

    except (
        OSError,
        ValueError,
        TypeError,
        InvalidToken,
        KeyError
    ) as error:

        print("Backup recovery failed:", error)
        print("Starting with a new save.")
        return default_save()


def save_data(data):
    temporary_file = SAVE_FILE + ".tmp"

    try:
        encrypted_data = encrypt_save(data)

        with open(temporary_file, "w", encoding="utf-8") as file:
            json.dump(encrypted_data, file, indent=4)

        if os.path.exists(SAVE_FILE):
            shutil.copy2(SAVE_FILE, BACKUP_FILE)

        os.replace(temporary_file, SAVE_FILE)
        return True

    except (OSError, ValueError, TypeError) as error:
        print("SAVE ERROR:", error)

        try:
            if os.path.exists(temporary_file):
                os.remove(temporary_file)
        except OSError:
            pass

        return False


# ==========================================
# PIECE
# ==========================================

class Piece:
    def __init__(self, kind):
        self.kind = kind
        self.rotation = 0
        self.x = 3
        self.y = -1

    @property
    def cells(self):
        return SHAPES[self.kind][self.rotation]


# ==========================================
# MAIN GAME
# ==========================================

class RetroTetris:

    def __init__(self, root):
        self.root = root

        root.title(f"TETRIS v{VERSION}")
        root.resizable(False, False)
        root.bind("<KeyPress>", self.key_down)
        root.protocol("WM_DELETE_WINDOW", self.close_game)

        self.data = normalize_save(load_save())
        self.best = int(self.data["best"])
        self.session_started = time.monotonic()

        self.theme_id = self.data.get("theme", "classic")

        if self.theme_id not in THEMES:
            self.theme_id = "classic"

        self.root.configure(bg=self.theme["bg"])

        self.screen = "game"
        self.record_notifications = []

        self.canvas = tk.Canvas(
            root,
            width=490,
            height=610,
            bg=self.theme["bg"],
            highlightthickness=0
        )

        self.canvas.pack(padx=12, pady=12)

        # v1.3.1: Enable mouse clicks on the theme selector.
        self.canvas.bind("<Button-1>", self.theme_click)

        self.konami_sequence = [
            "up", "up", "down", "down",
            "left", "right", "left", "right",
            "b", "a"
        ]

        self.konami_progress = 0

        self.crown_mode = False
        self.crown_flash = 0
        self.evil_ticks = 0
        self.pieces_since_garbage = 0
        self.random_move_countdown = 0

        self.daily = self.get_daily_challenge()
        self.daily_missions = self.get_daily_missions()

        self.reset(new_game=True)
        self.draw()
        self.tick()

    @property
    def theme(self):
        return THEMES[self.theme_id]

    @property
    def colors(self):
        return self.theme["blocks"]

    # ======================================
    # SAVING AND STATISTICS
    # ======================================

    def save_progress(self):
        elapsed = time.monotonic() - self.session_started

        self.data["total_play_seconds"] += max(0, int(elapsed))
        self.session_started = time.monotonic()

        self.data["best"] = self.best
        self.data["theme"] = self.theme_id
        self.data["daily_missions"] = self.daily_missions

        save_data(self.data)

    def close_game(self):
        self.save_progress()
        self.root.destroy()

    def format_time(self, seconds):
        seconds = max(0, int(seconds))

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        remaining = seconds % 60

        return f"{hours}h {minutes}m {remaining}s"

    def format_record_date(self, value):
        if not value:
            return "Not set"

        return value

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

        if self.data["highest_level"] >= 10:
            self.unlock("getting_serious")

        if self.score >= 10000:
            self.unlock("high_roller")

        if self.data["games_played"] >= 50:
            self.unlock("veteran")

    # ======================================
    # DAILY CHALLENGE
    # ======================================

    def get_daily_challenge(self):
        today = date.today().isoformat()
        daily = self.data.get("daily", {})

        if daily.get("date") == today:
            return daily

        challenge_type = date.today().toordinal() % 3

        if challenge_type == 0:
            challenge = {
                "type": "lines",
                "target": 5,
                "description": "Clear 5 lines today."
            }
        elif challenge_type == 1:
            challenge = {
                "type": "pieces",
                "target": 20,
                "description": "Place 20 pieces today."
            }
        else:
            challenge = {
                "type": "score",
                "target": 3000,
                "description": "Earn 3,000 points today."
            }

        challenge.update({
            "date": today,
            "progress": 0,
            "completed": False
        })

        self.data["daily"] = challenge
        save_data(self.data)

        return challenge

    def update_daily(self, challenge_type, amount):
        if self.daily["completed"]:
            return

        if self.daily["type"] != challenge_type:
            return

        self.daily["progress"] += amount

        if self.daily["progress"] >= self.daily["target"]:
            self.daily["progress"] = self.daily["target"]
            self.daily["completed"] = True
            self.data["daily_completions"] += 1

        self.data["daily"] = self.daily
        self.save_progress()

    # ======================================
    # DAILY MISSIONS
    # ======================================

    def get_daily_missions(self):
        today = date.today().isoformat()
        saved = self.data.get("daily_missions", {})

        if (
            saved.get("date") == today
            and isinstance(saved.get("missions"), list)
            and len(saved["missions"]) == 3
        ):
            return saved

        selected = random.sample(MISSION_TEMPLATES, 3)

        missions = []

        for template in selected:
            missions.append({
                **template,
                "progress": 0,
                "completed": False
            })

        result = {
            "date": today,
            "missions": missions,
            "bonus_claimed": False
        }

        self.data["daily_missions"] = result
        save_data(self.data)

        return result

    def update_daily_missions(self, mission_type, amount):
        if amount <= 0:
            return

        changed = False

        for mission in self.daily_missions["missions"]:

            if mission["completed"]:
                continue

            if mission["type"] != mission_type:
                continue

            mission["progress"] += amount
            changed = True

            if mission["progress"] >= mission["target"]:
                mission["progress"] = mission["target"]
                mission["completed"] = True

                self.score += mission["reward"]

                if self.score > self.best:
                    self.best = self.score

                self.check_achievements()

        if changed:
            all_completed = all(
                mission["completed"]
                for mission in self.daily_missions["missions"]
            )

            if (
                all_completed
                and not self.daily_missions["bonus_claimed"]
            ):
                self.daily_missions["bonus_claimed"] = True
                self.score += MISSION_BONUS

                if self.score > self.best:
                    self.best = self.score

                self.check_achievements()

            self.data["daily_missions"] = self.daily_missions
            self.save_progress()

            if self.screen == "missions":
                self.draw()

    # ======================================
    # PERSONAL RECORDS
    # ======================================

    def finish_game(self):
        if self.game_recorded:
            return

        self.game_recorded = True

        duration = max(
            0,
            int(time.monotonic() - self.game_started_at)
        )

        records = self.data["personal_records"]
        today = date.today().isoformat()

        checks = [
            ("highest_score", self.score, "Highest Score"),
            ("most_lines", self.lines, "Most Lines"),
            ("highest_level", self.level, "Highest Level"),
            ("most_tetrises", self.current_game_tetrises, "Most Tetrises"),
            ("longest_game", duration, "Longest Game")
        ]

        self.record_notifications = []

        for key, value, label in checks:
            old_value = records[key]["value"]

            if value > old_value:
                records[key] = {
                    "value": value,
                    "date": today
                }

                self.record_notifications.append(label)

        if self.score > self.best:
            self.best = self.score

        self.check_achievements()
        self.save_progress()

    # ======================================
    # THEMES
    # ======================================

    def is_theme_unlocked(self, theme_id):
        if theme_id == "classic":
            return True

        if theme_id == "ocean":
            return self.data["total_lines"] >= 25

        if theme_id == "sunset":
            return self.data["daily_completions"] >= 1

        if theme_id == "violet":
            return self.data["games_played"] >= 10

        if theme_id == "gold":
            return self.data["total_lines"] >= 100

        return False

    def select_theme(self, theme_id):
        """Select and save a theme if it has been unlocked."""

        if theme_id not in THEMES:
            return

        if not self.is_theme_unlocked(theme_id):
            return

        if self.theme_id == theme_id:
            return

        self.theme_id = theme_id
        self.data["theme"] = theme_id

        self.root.configure(bg=self.theme["bg"])
        self.canvas.configure(bg=self.theme["bg"])

        self.save_progress()
        self.draw()

    def select_next_theme(self, direction):
        """Cycle through unlocked themes using the keyboard."""

        unlocked = [
            theme_id
            for theme_id in THEMES
            if self.is_theme_unlocked(theme_id)
        ]

        if not unlocked:
            return

        index = (
            unlocked.index(self.theme_id)
            if self.theme_id in unlocked
            else 0
        )

        next_index = (index + direction) % len(unlocked)

        self.select_theme(unlocked[next_index])

    def theme_click(self, event):
        """Select a theme by clicking its row."""

        if self.screen != "themes":
            return

        # Theme rows begin at y=135 and are spaced 78 pixels apart.
        for index, theme_id in enumerate(THEMES):
            row_y = 135 + index * 78

            if row_y - 30 <= event.y <= row_y + 32:
                if self.is_theme_unlocked(theme_id):
                    self.select_theme(theme_id)
                else:
                    # Locked themes remain unavailable.
                    self.draw()
                return

    # ======================================
    # GAME SETUP
    # ======================================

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

        self.current_game_tetrises = 0
        self.game_started_at = time.monotonic()
        self.game_recorded = False
        self.record_notifications = []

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

    # ======================================
    # CROWN MODE
    # ======================================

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

                        if (
                            by < 0 or by >= ROWS
                            or bx < 0 or bx >= COLS
                        ):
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
            key=lambda x: (
                heights[x],
                random.random() * 0.35
            )
        )

        self.board.pop(0)

        self.board.append([
            "G" if x != gap else None
            for x in range(COLS)
        ])

    # ======================================
    # PIECES AND COLLISIONS
    # ======================================

    def spawn_piece(self):
        self.current = Piece(self.next_kind)

        if self.crown_mode:
            self.next_kind = self.worst_piece_for_board()
        else:
            self.next_kind = self.random_kind()

        if self.collides(self.current, 0, 0):
            self.game_over = True
            self.finish_game()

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

        new_rotation = (
            self.current.rotation + direction
        ) % count

        for kick in (0, -1, 1, -2, 2):
            if not self.collides(
                self.current,
                kick,
                0,
                new_rotation
            ):
                self.current.x += kick
                self.current.rotation = new_rotation
                return

    def hard_drop(self):
        if self.paused or self.game_over:
            return

        distance = 0

        while self.move(0, 1):
            distance += 1

        points = distance * 2

        self.score += points
        self.update_daily("score", points)
        self.update_daily_missions("score", points)
        self.check_achievements()

        self.lock_piece()

    def lock_piece(self):
        for x, y in self.current.cells:
            bx = self.current.x + x
            by = self.current.y + y

            if 0 <= by < ROWS:
                self.board[by][bx] = self.current.kind

        self.data["total_pieces"] += 1
        self.update_daily("pieces", 1)
        self.update_daily_missions("pieces", 1)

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

            self.update_daily("lines", count)
            self.update_daily_missions("lines", count)

            if count == 4:
                self.current_game_tetrises += 1
                self.update_daily_missions("tetrises", 1)

            points = [0, 100, 300, 500, 800][count] * self.level

            self.score += points
            self.update_daily("score", points)
            self.update_daily_missions("score", points)

            self.level = self.lines // 10 + 1

            self.data["highest_level"] = max(
                self.data["highest_level"],
                self.level
            )

            if self.score > self.best:
                self.best = self.score

            self.check_achievements()
            self.save_progress()

    # ======================================
    # KEYBOARD CONTROLS
    # ======================================

    def key_down(self, event):
        key = event.keysym.lower()

        if self.screen != "game":

            if key == "escape":
                self.screen = "game"
                self.draw()

            elif self.screen == "themes":

                if key in ("left", "a"):
                    self.select_next_theme(-1)

                elif key in ("right", "d"):
                    self.select_next_theme(1)

            return

        if key == "t":
            self.screen = "statistics"
            self.draw()
            return

        if key == "h":
            self.screen = "achievements"
            self.draw()
            return

        if key == "c":
            self.screen = "daily"
            self.draw()
            return

        if key == "m":
            self.screen = "themes"
            self.draw()
            return

        if key == "n":
            self.screen = "missions"
            self.draw()
            return

        if key == "v":
            self.screen = "records"
            self.draw()
            return

        # Secret Konami Code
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
                self.update_daily("score", 1000)
                self.update_daily_missions("score", 1000)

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
                self.update_daily("score", 1)
                self.update_daily_missions("score", 1)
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

    # ======================================
    # DRAWING
    # ======================================

    def draw_cell(self, x, y, color, size=CELL, ox=22, oy=48):
        x1 = ox + x * size
        y1 = oy + y * size

        self.canvas.create_rectangle(
            x1 + 1, y1 + 1,
            x1 + size - 2, y1 + size - 2,
            fill=color,
            outline=self.theme["white"],
            width=1
        )

        self.canvas.create_line(
            x1 + 3, y1 + 3,
            x1 + size - 4, y1 + 3,
            fill=self.theme["white"],
            width=2
        )

        self.canvas.create_line(
            x1 + 3, y1 + 3,
            x1 + 3, y1 + size - 4,
            fill=self.theme["white"],
            width=2
        )

        self.canvas.create_line(
            x1 + 4, y1 + size - 4,
            x1 + size - 4, y1 + size - 4,
            fill=self.theme["dim"],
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

        if self.screen == "daily":
            self.draw_daily()
            return

        if self.screen == "themes":
            self.draw_themes()
            return

        if self.screen == "missions":
            self.draw_daily_missions()
            return

        if self.screen == "records":
            self.draw_personal_records()
            return

        glow = self.theme["glow"]
        white = self.theme["white"]
        dim = self.theme["dim"]

        c.create_text(
            245, 20,
            text="TETRIS",
            fill=glow,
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

        c.create_rectangle(
            19, 45, 283, 573,
            outline=dim,
            width=3
        )

        c.create_rectangle(
            22, 48, 282, 568,
            fill="#030a05",
            outline=self.theme["grid"]
        )

        for y in range(ROWS):
            for x in range(COLS):

                c.create_rectangle(
                    22 + x * CELL,
                    48 + y * CELL,
                    22 + (x + 1) * CELL,
                    48 + (y + 1) * CELL,
                    outline=self.theme["grid"],
                    width=1
                )

                kind = self.board[y][x]

                if kind:
                    self.draw_cell(
                        x,
                        y,
                        self.colors.get(kind, "#777777")
                    )

        # Regular ghost landing position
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
                        outline=dim,
                        width=2
                    )

            for x, y in self.current.cells:
                bx = self.current.x + x
                by = self.current.y + y

                if by >= 0:
                    self.draw_cell(
                        bx,
                        by,
                        self.colors[self.current.kind]
                    )

        c.create_text(
            365, 65,
            text="STATUS",
            fill=glow,
            font=("Courier New", 13, "bold")
        )

        c.create_text(
            365, 92,
            text=f"SCORE\n{self.score:06d}",
            fill=white,
            font=("Courier New", 12, "bold"),
            justify="center"
        )

        c.create_text(
            365, 155,
            text=f"BEST\n{self.best:06d}",
            fill=white,
            font=("Courier New", 12, "bold"),
            justify="center"
        )

        c.create_text(
            365, 218,
            text=f"LINES\n{self.lines:03d}",
            fill=white,
            font=("Courier New", 12, "bold"),
            justify="center"
        )

        c.create_text(
            365, 281,
            text=f"LEVEL\n{self.level:02d}",
            fill=white,
            font=("Courier New", 12, "bold"),
            justify="center"
        )

        c.create_text(
            365, 345,
            text="NEXT",
            fill=glow,
            font=("Courier New", 13, "bold")
        )

        for x, y in SHAPES[self.next_kind][0]:
            px = 325 + x * 20
            py = 365 + y * 20

            c.create_rectangle(
                px + 1, py + 1,
                px + 18, py + 18,
                fill=self.colors[self.next_kind],
                outline=white
            )

        c.create_text(
            365, 460,
            text="CONTROLS",
            fill=glow,
            font=("Courier New", 12, "bold")
        )

        c.create_text(
            365, 510,
            text=(
                "LEFT / RIGHT MOVE\n"
                "DOWN SOFT DROP\n"
                "UP / X ROTATE\n"
                "Z REVERSE\n"
                "SPACE HARD DROP\n"
                "P PAUSE  R RESET"
            ),
            fill=white,
            font=("Courier New", 8, "bold"),
            justify="center"
        )

        c.create_text(
            245, 580,
            text="T: STATS   H: ACHIEVEMENTS",
            fill=dim,
            font=("Courier New", 8, "bold")
        )

        c.create_text(
            245, 592,
            text="C: DAILY   M: THEMES   N: MISSIONS   V: RECORDS",
            fill=dim,
            font=("Courier New", 7, "bold")
        )

        if self.paused:
            self.overlay("PAUSED", "PRESS P TO RESUME")

        elif self.game_over:

            if self.record_notifications:
                self.overlay("NEW RECORD!", "PRESS R TO RESTART")

                c.create_text(
                    151, 338,
                    text=", ".join(self.record_notifications),
                    fill=self.theme["white"],
                    font=("Courier New", 7, "bold"),
                    width=205
                )

            else:
                self.overlay("GAME OVER", "PRESS R TO RESTART")

    # ======================================
    # STATISTICS SCREEN
    # ======================================

    def draw_statistics(self):
        c = self.canvas

        c.create_text(
            245, 55,
            text="STATISTICS",
            fill=self.theme["glow"],
            font=("Courier New", 22, "bold")
        )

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

        y = 110

        for label, value in stats:
            c.create_text(
                245, y,
                text=label,
                fill=self.theme["dim"],
                font=("Courier New", 10, "bold")
            )

            c.create_text(
                245, y + 22,
                text=str(value),
                fill=self.theme["white"],
                font=("Courier New", 15, "bold")
            )

            y += 70

        c.create_text(
            245, 570,
            text="PRESS ESC TO RETURN",
            fill=self.theme["glow"],
            font=("Courier New", 10, "bold")
        )

    # ======================================
    # ACHIEVEMENTS SCREEN
    # ======================================

    def draw_achievements(self):
        c = self.canvas
        unlocked = self.data["achievements"]

        c.create_text(
            245, 45,
            text="ACHIEVEMENTS",
            fill=self.theme["glow"],
            font=("Courier New", 21, "bold")
        )

        c.create_text(
            245, 78,
            text=f"UNLOCKED: {len(unlocked)} / {len(ACHIEVEMENTS)}",
            fill=self.theme["white"],
            font=("Courier New", 11, "bold")
        )

        y = 125

        for achievement_id, achievement in ACHIEVEMENTS.items():
            is_unlocked = achievement_id in unlocked

            if is_unlocked:
                status = "[UNLOCKED]"
                color = self.theme["glow"]
            else:
                status = "[LOCKED]"
                color = self.theme["dim"]

            c.create_text(
                245, y,
                text=f"{status}  {achievement[0]}",
                fill=color,
                font=("Courier New", 11, "bold")
            )

            c.create_text(
                245, y + 23,
                text=achievement[1],
                fill=self.theme["white"] if is_unlocked else self.theme["dim"],
                font=("Courier New", 8)
            )

            y += 65

        c.create_text(
            245, 570,
            text="PRESS ESC TO RETURN",
            fill=self.theme["glow"],
            font=("Courier New", 10, "bold")
        )

    # ======================================
    # DAILY CHALLENGE SCREEN
    # ======================================

    def draw_daily(self):
        c = self.canvas
        daily = self.daily

        c.create_text(
            245, 65,
            text="DAILY CHALLENGE",
            fill=self.theme["glow"],
            font=("Courier New", 21, "bold")
        )

        c.create_text(
            245, 130,
            text=daily["date"],
            fill=self.theme["white"],
            font=("Courier New", 12, "bold")
        )

        c.create_text(
            245, 210,
            text=daily["description"],
            fill=self.theme["white"],
            font=("Courier New", 12, "bold"),
            width=390
        )

        progress = daily["progress"]
        target = daily["target"]

        c.create_rectangle(
            65, 285, 425, 315,
            outline=self.theme["glow"],
            width=2
        )

        fill_width = 360 * min(1, progress / target)

        c.create_rectangle(
            67, 287,
            67 + fill_width, 313,
            fill=self.theme["glow"],
            outline=""
        )

        c.create_text(
            245, 350,
            text=f"PROGRESS: {progress} / {target}",
            fill=self.theme["white"],
            font=("Courier New", 13, "bold")
        )

        if daily["completed"]:
            message = "CHALLENGE COMPLETE!"
            color = self.theme["glow"]
        else:
            message = "KEEP GOING!"
            color = self.theme["dim"]

        c.create_text(
            245, 415,
            text=message,
            fill=color,
            font=("Courier New", 16, "bold")
        )

        c.create_text(
            245, 470,
            text=f"COMPLETED CHALLENGES: {self.data['daily_completions']}",
            fill=self.theme["white"],
            font=("Courier New", 10, "bold")
        )

        c.create_text(
            245, 570,
            text="PRESS ESC TO RETURN",
            fill=self.theme["glow"],
            font=("Courier New", 10, "bold")
        )

    # ======================================
    # DAILY MISSIONS SCREEN
    # ======================================

    def draw_daily_missions(self):
        c = self.canvas

        c.create_text(
            245, 38,
            text="DAILY MISSIONS",
            fill=self.theme["glow"],
            font=("Courier New", 21, "bold")
        )

        c.create_text(
            245, 70,
            text=self.daily_missions["date"],
            fill=self.theme["white"],
            font=("Courier New", 11, "bold")
        )

        y = 115

        for mission in self.daily_missions["missions"]:

            if mission["completed"]:
                status = "[COMPLETE]"
                status_color = self.theme["glow"]
            else:
                status = "[IN PROGRESS]"
                status_color = self.theme["dim"]

            c.create_text(
                245, y,
                text=mission["title"],
                fill=self.theme["white"],
                font=("Courier New", 12, "bold")
            )

            c.create_text(
                245, y + 23,
                text=mission["description"],
                fill=self.theme["dim"],
                font=("Courier New", 9)
            )

            progress = mission["progress"]
            target = mission["target"]

            c.create_rectangle(
                75, y + 42, 415, y + 60,
                outline=self.theme["glow"],
                width=1
            )

            fill_width = 336 * min(1, progress / target)

            if fill_width > 0:
                c.create_rectangle(
                    77, y + 44,
                    77 + fill_width, y + 58,
                    fill=self.theme["glow"],
                    outline=""
                )

            c.create_text(
                245, y + 76,
                text=(
                    f"{progress} / {target}    "
                    f"REWARD: {mission['reward']} POINTS"
                ),
                fill=self.theme["white"],
                font=("Courier New", 8, "bold")
            )

            c.create_text(
                245, y + 96,
                text=status,
                fill=status_color,
                font=("Courier New", 8, "bold")
            )

            y += 135

        if self.daily_missions["bonus_claimed"]:
            bonus_text = "ALL MISSIONS COMPLETE! BONUS CLAIMED!"
            bonus_color = self.theme["glow"]
        else:
            bonus_text = f"ALL 3 MISSIONS BONUS: {MISSION_BONUS} POINTS"
            bonus_color = self.theme["dim"]

        c.create_text(
            245, 530,
            text=bonus_text,
            fill=bonus_color,
            font=("Courier New", 8, "bold")
        )

        c.create_text(
            245, 570,
            text="PRESS ESC TO RETURN",
            fill=self.theme["glow"],
            font=("Courier New", 10, "bold")
        )

    # ======================================
    # PERSONAL RECORDS SCREEN
    # ======================================

    def draw_personal_records(self):
        c = self.canvas
        records = self.data["personal_records"]

        c.create_text(
            245, 45,
            text="PERSONAL RECORDS",
            fill=self.theme["glow"],
            font=("Courier New", 20, "bold")
        )

        record_info = [
            ("HIGHEST SCORE", "highest_score", False),
            ("MOST LINES", "most_lines", False),
            ("HIGHEST LEVEL", "highest_level", False),
            ("MOST TETRISES", "most_tetrises", False),
            ("LONGEST GAME", "longest_game", True)
        ]

        y = 110

        for label, key, is_time in record_info:
            record = records[key]
            value = record["value"]

            if is_time:
                value_text = self.format_time(value)
            else:
                value_text = str(value)

            c.create_text(
                245, y,
                text=label,
                fill=self.theme["glow"],
                font=("Courier New", 11, "bold")
            )

            c.create_text(
                245, y + 22,
                text=value_text,
                fill=self.theme["white"],
                font=("Courier New", 15, "bold")
            )

            c.create_text(
                245, y + 42,
                text=f"DATE: {self.format_record_date(record['date'])}",
                fill=self.theme["dim"],
                font=("Courier New", 8)
            )

            y += 88

        c.create_text(
            245, 570,
            text="PRESS ESC TO RETURN",
            fill=self.theme["glow"],
            font=("Courier New", 10, "bold")
        )

    # ======================================
    # THEME SELECTOR
    # ======================================

    def draw_themes(self):
        c = self.canvas

        c.create_text(
            245, 50,
            text="THEME SELECTOR",
            fill=self.theme["glow"],
            font=("Courier New", 21, "bold")
        )

        c.create_text(
            245, 85,
            text="CLICK A THEME OR USE LEFT / RIGHT",
            fill=self.theme["white"],
            font=("Courier New", 9, "bold")
        )

        y = 135

        for theme_id, theme in THEMES.items():
            unlocked = self.is_theme_unlocked(theme_id)
            selected = theme_id == self.theme_id

            if selected:
                status = "[SELECTED]"
                color = theme["glow"]
            elif unlocked:
                status = "[UNLOCKED]"
                color = theme["white"]
            else:
                status = "[LOCKED]"
                color = self.theme["dim"]

            c.create_text(
                245, y,
                text=f"{status}  {theme['name']}",
                fill=color,
                font=("Courier New", 12, "bold")
            )

            c.create_text(
                245, y + 23,
                text=theme["unlock"],
                fill=self.theme["dim"],
                font=("Courier New", 8)
            )

            y += 78

        c.create_text(
            245, 570,
            text="PRESS ESC TO RETURN",
            fill=self.theme["glow"],
            font=("Courier New", 10, "bold")
        )

    # ======================================
    # OVERLAY
    # ======================================

    def overlay(self, title, subtitle):
        c = self.canvas

        c.create_rectangle(
            39, 245, 263, 350,
            fill="#06150a",
            outline=self.theme["glow"],
            width=3
        )

        c.create_text(
            151, 280,
            text=title,
            fill=self.theme["glow"],
            font=("Courier New", 20, "bold")
        )

        c.create_text(
            151, 315,
            text=subtitle,
            fill=self.theme["white"],
            font=("Courier New", 9, "bold")
        )

    # ======================================
    # GAME LOOP
    # ======================================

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

            if not self.move(0, 1):
                self.lock_piece()

            self.draw()

        normal_delay = max(
            90,
            650 - (self.level - 1) * 55
        )

        if self.crown_mode:
            self.delay = min(
                self.delay or normal_delay,
                normal_delay
            )

            self.delay = max(
                65,
                self.delay - (
                    1 if self.evil_ticks % 45 == 0 else 0
                )
            )

        else:
            self.delay = normal_delay

        self.root.after(self.delay, self.tick)


# ==========================================
# START
# ==========================================

if __name__ == "__main__":
    window = tk.Tk()
    game = RetroTetris(window)
    window.mainloop()
