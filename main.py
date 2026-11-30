from drafter import *
from dataclasses import dataclass, field
import random

BIRD_OPTIONS = ["🐤", "🦋", "🐝", "🚀"]
PIPE_OPTIONS = ["🟩", "🟥", "🟦", "🟨", "🟪", "🟧", "🟫", "⬛"]


# SECOND DATACLASS
@dataclass
class Pipe:
    x: int
    gap_y: int
    passed: bool


# MAIN STATE DATACLASS
@dataclass
class State:
    score: int = 0
    bird_height: int = 6
    bird_velocity: int = 0
    pipes: list[Pipe] = field(default_factory=list)
    game_over: bool = False
    player_name: str = "Player"
    difficulty: str = "Normal"
    show_stats: bool = True
    high_score: int = 0
    high_score_name: str = "Nobody"
    bird_icon: str = "🐤"
    pipe_color: str = "🟩"


# RESET GAME
def reset_game(state: State):
    state.score = 0
    state.bird_height = 6
    state.bird_velocity = 0
    state.game_over = False

    state.pipes = [
        Pipe(7, random.randint(3, 8), False),
        Pipe(13, random.randint(3, 8), False)
    ]


# ROUTE 1: HOME PAGE
@route
def index(state: State) -> Page:
    return Page(state, [
        Header("🐦 FLAPPY BIRD"),
        "Welcome to Flappy Bird!",
        LineBreak(),
        "Fly through the pipes and earn points!",
        LineBreak(),

        Header("🎮 Game Setup"),

        "Enter your player name:",
        TextBox("name", state.player_name),
        LineBreak(),

        "Choose your difficulty:",
        SelectBox(
            "difficulty",
            ["Easy", "Normal", "Hard"],
            state.difficulty
        ),
        LineBreak(),

        "Show game statistics:",
        CheckBox("show_stats", state.show_stats),
        LineBreak(),

        Header("Customize Your Game"),
        "Choose your character:",
        SelectBox("bird_icon", BIRD_OPTIONS, state.bird_icon),
        LineBreak(),
        "Choose your pipe color:",
        SelectBox("pipe_color", PIPE_OPTIONS, state.pipe_color),
        LineBreak(),

        Button("▶️ START GAME", "start_game"),
        Button("📖 Instructions", "instructions"),
        Button("🏆 High Scores", "high_scores")
    ])


# ROUTE 2: INSTRUCTIONS
@route
def instructions(state: State) -> Page:
    return Page(state, [
        Header("📖 HOW TO PLAY"),
        "Welcome to Flappy Bird!",
        LineBreak(),

        "🐦 Keep your bird flying!",
        LineBreak(),

        "⬆️ Press FLAP to move up one row.",
        LineBreak(),

        "⏳ Press WAIT to move down one row.",
        LineBreak(),

        state.pipe_color + " Avoid hitting the colored pipes.",
        LineBreak(),

        "🏆 Earn points by passing pipes.",
        LineBreak(),

        "💥 Falling or hitting a pipe ends the game.",
        LineBreak(),

        Button("🏠 Home", "index"),
        Button("▶️ Play", "start_game")
    ])


# ROUTE 3: START GAME
@route
def start_game(state: State,
               name: str = "",
               difficulty: str = "",
               show_stats: bool = True,
               bird_icon: str = "",
               pipe_color: str = "") -> Page:

    if name.strip() != "":
        state.player_name = name.strip()

    if difficulty in ["Easy", "Normal", "Hard"]:
        state.difficulty = difficulty

    state.show_stats = show_stats

    if bird_icon in BIRD_OPTIONS:
        state.bird_icon = bird_icon
    if pipe_color in PIPE_OPTIONS:
        state.pipe_color = pipe_color

    reset_game(state)
    return game_screen(state)


# ROUTE 4: GAME SCREEN
@route
def game_screen(state: State) -> Page:

    if state.game_over:
        return game_over(state)

    # Each row needs an explicit LineBreak: Div does not stack Text elements.
    # White cells are open sky, selected colored cells are pipes.
    # The bird occupies column 1; pipes move from right to left.
    game_visual = []
    width = 10
    bird_x = 1

    for height in range(11, -1, -1):
        cells = ["⬜"] * width

        for pipe in state.pipes:
            if 0 <= pipe.x < width and abs(height - pipe.gap_y) > 2:
                cells[pipe.x] = state.pipe_color

        if height == state.bird_height:
            cells[bird_x] = state.bird_icon

        game_visual.append(Text("".join(cells)))
        game_visual.append(LineBreak())

    # Ground is decorative; the actual bottom collision is below row 0.
    game_visual.append(Text("🟫" * width))

    # FIND NEXT PIPE
    next_pipe = None

    for pipe in state.pipes:
        if pipe.x >= 1:
            if next_pipe is None or pipe.x < next_pipe.x:
                next_pipe = pipe

    # GET PIPE INFORMATION
    if next_pipe is not None:
        pipe_distance = next_pipe.x - bird_x
        pipe_hole_height = next_pipe.gap_y
    else:
        pipe_distance = 0
        pipe_hole_height = 0

    content = [
        Header("🐦 FLAPPY BIRD"),

        "Player: " + state.player_name,
        LineBreak(),

        "Score: " + str(state.score),
        LineBreak(),

        "Pipe Distance: " + str(pipe_distance),
        LineBreak(),

        "Pipe Hole Height: " + str(pipe_hole_height),
        LineBreak()
    ]

    if state.show_stats:
        content.extend([
            "Bird Height: " + str(state.bird_height),
            LineBreak(),

            "Difficulty: " + state.difficulty,
            LineBreak()
        ])

    content.extend([
        Header(state.bird_icon + " YOU  •  " + state.pipe_color + " PIPES"),
        Div(game_visual),
        LineBreak(),

        Button("⬆️ FLAP", "flap"),
        Button("⏳ WAIT", "wait"),
        LineBreak(),

        Button("🏠 Home", "index")
    ])

    return Page(state, content)


# ROUTE 5: FLAP
@route
def flap(state: State) -> Page:

    if not state.game_over:
        state.bird_velocity = 2
        state.bird_height += state.bird_velocity

        if state.bird_height > 11:
            state.bird_height = 11

        return advance(state)

    return game_over(state)


# ROUTE 6: WAIT
@route
def wait(state: State) -> Page:

    if not state.game_over:
        state.bird_velocity = 0
        return advance(state)

    return game_over(state)


# UPDATE GAME LOGIC
def advance(state: State) -> Page:

    # GRAVITY
    state.bird_height -= 1

    if state.bird_height < 0:
        state.game_over = True
        return game_over(state)

    # Move every pipe exactly ONE column per button press.
    # This prevents pipes from skipping across the bird.
    for pipe in state.pipes:
        pipe.x -= 1

        # The bird is drawn at column 1, so collision happens
        # only when the pipe actually reaches column 1.
        if pipe.x == 1:
            if abs(state.bird_height - pipe.gap_y) > 2:
                state.game_over = True
                return game_over(state)

        # Award a point only AFTER the pipe moves past the bird.
        if pipe.x < 1 and not pipe.passed:
            pipe.passed = True
            state.score += 1

    # Remove pipes after they leave the left side of the screen.
    state.pipes = [pipe for pipe in state.pipes if pipe.x >= 0]

    # Maintain a steady six-column gap between new pipes.
    while len(state.pipes) < 2:
        next_x = max(10, state.pipes[-1].x + 6) if state.pipes else 10
        state.pipes.append(Pipe(next_x, random.randint(3, 8), False))

    return game_screen(state)


# ROUTE 7: GAME OVER
@route
def game_over(state: State) -> Page:

    state.game_over = True

    if state.score > state.high_score:
        state.high_score = state.score
        state.high_score_name = state.player_name

    return Page(state, [
        Header("💥 GAME OVER"),

        "Player: " + state.player_name,
        LineBreak(),

        "Final Score: " + str(state.score),
        LineBreak(),

        "Best Score: " + str(state.high_score),
        LineBreak(),

        Button("🔄 Restart", "restart"),
        Button("🏆 High Scores", "high_scores"),
        Button("🏠 Home", "index")
    ])


# ROUTE 8: HIGH SCORES
@route
def high_scores(state: State) -> Page:

    return Page(state, [
        Header("🏆 HIGH SCORES"),

        "Best Player: " + state.high_score_name,
        LineBreak(),

        "Highest Score: " + str(state.high_score),
        LineBreak(),

        "Try to beat the record!",
        LineBreak(),

        Button("🏠 Home", "index"),
        Button("▶️ Play Again", "restart")
    ])


# ROUTE 9: RESTART
@route
def restart(state: State) -> Page:

    reset_game(state)
    return game_screen(state)


# START WEBSITE
start_server(State(), site_title="Flappy Bird")

