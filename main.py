
import pygame
import random
import sys
import math

from sound_systum import SoundSystem
from visualeffects import VisualEffects


# ==========================================
# CYBERPUNK SNAKE
# ==========================================

pygame.init()

sounds = SoundSystem()

# Screen settings
CELL = 20
TOP_BAR = 40
FPS = 12
MENU_FPS = 60

# Fullscreen
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()

pygame.display.set_caption("CYBERPUNK SNAKE")

visuals = VisualEffects()
clock = pygame.time.Clock()


# ==========================================
# COLORS
# ==========================================

BLACK = (5, 5, 15)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 180)
GREEN = (0, 255, 120)
WHITE = (255, 255, 255)
GRID = (15, 30, 45)


# ==========================================
# FONTS
# ==========================================

font = pygame.font.SysFont("consolas", 24, bold=True)
big_font = pygame.font.SysFont("consolas", 55, bold=True)

title_font = pygame.font.SysFont("consolas", 65, bold=True)
menu_font = pygame.font.SysFont("consolas", 30, bold=True)
small_font = pygame.font.SysFont("consolas", 20, bold=True)


# ==========================================
# GAME VARIABLES
# ==========================================

snake = []
food = None

direction = (CELL, 0)
next_direction = (CELL, 0)

score = 0
level = 1

game_over = False
running = True

screen_state = "menu"

music_enabled = True
sfx_enabled = True


# ==========================================
# MUSIC CONTROL
# ==========================================

def start_music():

    if music_enabled and sounds.available:
        sounds.play_music()


def stop_music():

    if sounds.available:
        sounds.stop_music()


# ==========================================
# RESET GAME
# ==========================================

def reset_game():

    global snake, food
    global direction, next_direction
    global score, level, game_over

    center_x = (WIDTH // 2 // CELL) * CELL
    center_y = (HEIGHT // 2 // CELL) * CELL

    snake = [
        (center_x, center_y),
        (center_x - CELL, center_y),
        (center_x - CELL * 2, center_y)
    ]

    direction = (CELL, 0)
    next_direction = (CELL, 0)

    score = 0
    level = 1
    game_over = False

    food = create_food()

    if music_enabled:
        start_music()


# ==========================================
# CREATE FOOD
# ==========================================

def create_food():

    available_positions = []

    for x in range(0, WIDTH, CELL):
        for y in range(TOP_BAR, HEIGHT, CELL):

            position = (x, y)

            if position not in snake:
                available_positions.append(position)

    if not available_positions:
        return None

    return random.choice(available_positions)


# ==========================================
# DRAW BACKGROUND
# ==========================================




def draw_background():

    visuals.draw_background(
        screen,
        WIDTH,
        HEIGHT,
        TOP_BAR,
        CELL
    )

    

# ==========================================
# NEON GLOW EFFECT
# ==========================================

def draw_snake():

    # Draw the snake body as connected rounded circles
    for index, (x, y) in enumerate(snake[1:], start=1):

        gradient = min(index / max(len(snake) - 1, 1), 1)

        body_color = (
            0,
            int(220 - gradient * 45),
            int(255 - gradient * 125)
        )

        center = (x + CELL // 2, y + CELL // 2)

        # Simple outer glow
        pygame.draw.circle(
            screen,
            (0, 65, 85),
            center,
            CELL // 2 + 3
        )

        # Solid rounded body segment
        pygame.draw.circle(
            screen,
            body_color,
            center,
            CELL // 2 - 1
        )

    # Draw circular head
    if snake:

        x, y = snake[0]
        center = (x + CELL // 2, y + CELL // 2)

        pygame.draw.circle(
            screen,
            (0, 80, 110),
            center,
            CELL // 2 + 4
        )

        pygame.draw.circle(
            screen,
            (80, 220, 255),
            center,
            CELL // 2
        )

        # Inner head highlight
        pygame.draw.circle(
            screen,
            (150, 245, 255),
            center,
            CELL // 2 - 4
        )

        # Eyes based on movement direction
        if direction == (CELL, 0):
            eyes = [
                (x + 14, y + 6),
                (x + 14, y + 14)
            ]

        elif direction == (-CELL, 0):
            eyes = [
                (x + 6, y + 6),
                (x + 6, y + 14)
            ]

        elif direction == (0, -CELL):
            eyes = [
                (x + 6, y + 6),
                (x + 14, y + 6)
            ]

        else:
            eyes = [
                (x + 6, y + 14),
                (x + 14, y + 14)
            ]

        # Draw eyes
        for eye in eyes:

            pygame.draw.circle(
                screen,
                (5, 20, 35),
                eye,
                3
            )

            pygame.draw.circle(
                screen,
                (255, 255, 255),
                (eye[0] - 1, eye[1] - 1),
                1
            )


# ==========================================
# DRAW FOOD
# ==========================================

def draw_food():

    visuals.draw_food(screen, food, CELL)


# ==========================================
# DRAW SCORE AND LEVEL
# ==========================================

def draw_ui():

    score_text = font.render(
        f"SCORE: {score}", True, CYAN
    )

    level_text = font.render(
        f"LEVEL: {level}", True, MAGENTA
    )

    screen.blit(score_text, (20, 8))

    screen.blit(
        level_text,
        (WIDTH - 180, 8)
    )


# ==========================================
# GAME OVER SCREEN
# ==========================================



def show_game_over():

    # Animation
    t = pygame.time.get_ticks() * 0.001
    pulse = (math.sin(t * 3) + 1) / 2

    # Dark overlay
    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )
    overlay.fill((2, 3, 15, 210))
    screen.blit(overlay, (0, 0))

    # Panel dimensions
    panel_w = min(680, WIDTH - 50)
    panel_h = min(460, HEIGHT - 50)

    px = (WIDTH - panel_w) // 2
    py = (HEIGHT - panel_h) // 2

    # Panel shadow
    shadow = pygame.Surface(
        (panel_w + 30, panel_h + 30),
        pygame.SRCALPHA
    )
    pygame.draw.rect(
        shadow,
        (0, 0, 0, 130),
        (15, 15, panel_w, panel_h),
        border_radius=20
    )
    screen.blit(shadow, (px - 15, py - 15))

    # Main panel
    panel = pygame.Surface(
        (panel_w, panel_h),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        panel,
        (5, 9, 25, 245),
        (0, 0, panel_w, panel_h),
        border_radius=18
    )

    # Animated neon border
    border_color = (
        180 + int(pulse * 75),
        20,
        180 + int(pulse * 75)
    )

    pygame.draw.rect(
        panel,
        border_color,
        (1, 1, panel_w - 2, panel_h - 2),
        3,
        border_radius=18
    )

    # Top and bottom neon accents
    pygame.draw.line(
        panel,
        CYAN,
        (35, 75),
        (panel_w - 35, 75),
        2
    )

    pygame.draw.line(
        panel,
        MAGENTA,
        (35, panel_h - 85),
        (panel_w - 35, panel_h - 85),
        2
    )

    screen.blit(panel, (px, py))

    cx = WIDTH // 2

    # Small top label
    label_font = pygame.font.SysFont(
        "consolas", 17, bold=True
    )

    label = label_font.render(
        "N E O   C I T Y   //   SYSTEM ALERT",
        True,
        CYAN
    )

    screen.blit(
        label,
        label.get_rect(center=(cx, py + 42))
    )

    # Main title with glow
    title = title_font.render(
        "GAME OVER",
        True,
        (255, 40, 190)
    )

    glow = title_font.render(
        "GAME OVER",
        True,
        (100, 0, 100)
    )

    screen.blit(
        glow,
        glow.get_rect(center=(cx + 3, py + 137 + 3))
    )

    screen.blit(
        title,
        title.get_rect(center=(cx, py + 137))
    )

    # Subtitle
    subtitle = small_font.render(
        "YOUR RUN HAS BEEN TERMINATED",
        True,
        (150, 170, 200)
    )

    screen.blit(
        subtitle,
        subtitle.get_rect(center=(cx, py + 190))
    )

    # Score section
    score_label = font.render(
        "FINAL SCORE",
        True,
        WHITE
    )

    screen.blit(
        score_label,
        score_label.get_rect(center=(cx, py + 240))
    )

    score_value = big_font.render(
        str(score),
        True,
        CYAN
    )

    screen.blit(
        score_value,
        score_value.get_rect(center=(cx, py + 292))
    )

    # Level
    level_text = small_font.render(
        f"LEVEL REACHED: {level}",
        True,
        MAGENTA
    )

    screen.blit(
        level_text,
        level_text.get_rect(center=(cx, py + 340))
    )

    # Bottom action buttons
    button_y = py + panel_h - 62
    button_w = min(230, (panel_w - 65) // 2)
    button_h = 38

    restart_rect = pygame.Rect(
        cx - button_w - 10,
        button_y,
        button_w,
        button_h
    )

    menu_rect = pygame.Rect(
        cx + 10,
        button_y,
        button_w,
        button_h
    )

    mouse = pygame.mouse.get_pos()

    # Restart button
    restart_hover = restart_rect.collidepoint(mouse)

    pygame.draw.rect(
        screen,
        (10, 35, 50) if restart_hover else (5, 15, 30),
        restart_rect,
        border_radius=7
    )

    pygame.draw.rect(
        screen,
        CYAN,
        restart_rect,
        2,
        border_radius=7
    )

    restart_text = small_font.render(
        "R  RESTART",
        True,
        WHITE if restart_hover else CYAN
    )

    screen.blit(
        restart_text,
        restart_text.get_rect(center=restart_rect.center)
    )

    # Main menu button
    menu_hover = menu_rect.collidepoint(mouse)

    pygame.draw.rect(
        screen,
        (45, 10, 40) if menu_hover else (20, 5, 25),
        menu_rect,
        border_radius=7
    )

    pygame.draw.rect(
        screen,
        MAGENTA,
        menu_rect,
        2,
        border_radius=7
    )

    menu_button_text = small_font.render(
        "ESC  MENU",
        True,
        WHITE if menu_hover else MAGENTA
    )

    screen.blit(
        menu_button_text,
        menu_button_text.get_rect(center=menu_rect.center)
    )

    # Subtle scanlines
    for y in range(py + 5, py + panel_h - 5, 5):
        pygame.draw.line(
            screen,
            (12, 20, 35),
            (px + 8, y),
            (px + panel_w - 8, y),
            1
        )

# ==========================================
# MENU BUTTON HELPERS
# ==========================================

def get_button_rect(y):

    return pygame.Rect(
        WIDTH // 2 - 150,
        y,
        300,
        60
    )


def draw_menu_button(text, y):

    rect = get_button_rect(y)
    mouse_position = pygame.mouse.get_pos()

    hovered = rect.collidepoint(mouse_position)

    if hovered:
        color = MAGENTA
        border_color = CYAN
    else:
        color = CYAN
        border_color = MAGENTA

    pygame.draw.rect(
        screen,
        (5, 15, 30),
        rect,
        border_radius=8
    )

    pygame.draw.rect(
        screen,
        border_color,
        rect,
        2,
        border_radius=8
    )

    button_text = menu_font.render(
        text, True, color
    )

    screen.blit(
        button_text,
        button_text.get_rect(center=rect.center)
    )

    return rect


# ==========================================
# MAIN MENU
# ==========================================

def draw_main_menu():

    pulse = (
        math.sin(pygame.time.get_ticks() * 0.003) + 1
    ) / 2

    title_color = (
        0,
        int(180 + pulse * 75),
        255
    )

    title = title_font.render(
        "CYBERPUNK", True, title_color
    )

    subtitle = menu_font.render(
        "S N A K E", True, MAGENTA
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, 150))
    )

    screen.blit(
        subtitle,
        subtitle.get_rect(center=(WIDTH // 2, 215))
    )

    draw_menu_button("PLAY", 300)
    draw_menu_button("SETTINGS", 380)
    draw_menu_button("EXIT", 460)

    footer = small_font.render(
        "USE ARROW KEYS OR WASD TO MOVE",
        True,
        CYAN
    )

    screen.blit(
        footer,
        footer.get_rect(center=(WIDTH // 2, 555))
    )


# ==========================================
# SETTINGS SCREEN
# ==========================================

def draw_settings():

    title = title_font.render(
        "SETTINGS", True, CYAN
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, 130))
    )

    music_text = (
        "MUSIC: ON" if music_enabled
        else "MUSIC: OFF"
    )

    sfx_text = (
        "SFX: ON" if sfx_enabled
        else "SFX: OFF"
    )

    draw_menu_button(music_text, 250)
    draw_menu_button(sfx_text, 340)
    draw_menu_button("BACK", 450)

    hint = small_font.render(
        "CLICK AN OPTION TO CHANGE IT",
        True,
        MAGENTA
    )

    screen.blit(
        hint,
        hint.get_rect(center=(WIDTH // 2, 550))
    )


# ==========================================
# HANDLE MENU CLICK
# ==========================================

def handle_menu_click(position):

    global screen_state, running

    if screen_state == "menu":

        if get_button_rect(300).collidepoint(position):

            reset_game()
            screen_state = "game"

        elif get_button_rect(380).collidepoint(position):

            screen_state = "settings"

        elif get_button_rect(460).collidepoint(position):

            running = False

    elif screen_state == "settings":

        if get_button_rect(250).collidepoint(position):

            toggle_music()

        elif get_button_rect(340).collidepoint(position):

            toggle_sfx()

        elif get_button_rect(450).collidepoint(position):

            screen_state = "menu"


# ==========================================
# TOGGLE MUSIC
# ==========================================

def toggle_music():

    global music_enabled

    music_enabled = not music_enabled

    if music_enabled:
        start_music()
    else:
        stop_music()


# ==========================================
# TOGGLE SOUND EFFECTS
# ==========================================

def toggle_sfx():

    global sfx_enabled

    sfx_enabled = not sfx_enabled

    if sounds.available:

        if sounds.eat_sound:
            sounds.eat_sound.set_volume(
                0.65 if sfx_enabled else 0
            )

        if sounds.game_over_sound:
            sounds.game_over_sound.set_volume(
                0.7 if sfx_enabled else 0
            )


# ==========================================
# HANDLE INPUT
# ==========================================

def handle_input(event):

    global next_direction
    global running, screen_state

    if event.type == pygame.QUIT:

        running = False
        return

    if event.type == pygame.MOUSEBUTTONDOWN:

        if event.button == 1:

            if screen_state in ("menu", "settings"):
                handle_menu_click(event.pos)

        return

    if event.type == pygame.KEYDOWN:

        # ESCAPE KEY
        if event.key == pygame.K_ESCAPE:

            if screen_state == "game":

                screen_state = "menu"

                if music_enabled:
                    start_music()

            elif screen_state == "settings":

                screen_state = "menu"

            else:

                running = False

            return

        # MENU KEYBOARD CONTROLS
        if screen_state == "menu":

            if event.key in (
                pygame.K_RETURN,
                pygame.K_SPACE
            ):

                reset_game()
                screen_state = "game"

            elif event.key == pygame.K_s:

                screen_state = "settings"

            return

        # SETTINGS KEYBOARD CONTROLS
        if screen_state == "settings":

            if event.key == pygame.K_m:
                toggle_music()

            elif event.key == pygame.K_f:
                toggle_sfx()

            return

        # GAME OVER CONTROLS
        if screen_state == "game" and game_over:

            if event.key == pygame.K_r:
                reset_game()

            return

        # GAME CONTROLS
        if screen_state == "game":

            # Switch to next music track
            if event.key == pygame.K_n:

                if music_enabled:
                    sounds.next_track()

                return

            # Increase music volume
            elif event.key in (
                pygame.K_PLUS,
                pygame.K_EQUALS,
                pygame.K_KP_PLUS
            ):

                sounds.increase_music_volume()
                return

            # Decrease music volume
            elif event.key in (
                pygame.K_MINUS,
                pygame.K_KP_MINUS
            ):

                sounds.decrease_music_volume()
                return

            # Snake movement
            elif event.key in (
                pygame.K_UP,
                pygame.K_w
            ):

                if direction != (0, CELL):
                    next_direction = (0, -CELL)

            elif event.key in (
                pygame.K_DOWN,
                pygame.K_s
            ):

                if direction != (0, -CELL):
                    next_direction = (0, CELL)

            elif event.key in (
                pygame.K_LEFT,
                pygame.K_a
            ):

                if direction != (CELL, 0):
                    next_direction = (-CELL, 0)

            elif event.key in (
                pygame.K_RIGHT,
                pygame.K_d
            ):

                if direction != (-CELL, 0):
                    next_direction = (CELL, 0)


# ==========================================
# UPDATE GAME
# ==========================================

def update_game():

    global direction, food
    global score, level, game_over

    if game_over:
        return

    direction = next_direction

    head_x, head_y = snake[0]

    new_head = (
        head_x + direction[0],
        head_y + direction[1]
    )

    # Check wall collision
    if (
        new_head[0] < 0
        or new_head[0] >= WIDTH
        or new_head[1] < TOP_BAR
        or new_head[1] >= HEIGHT
    ):

        game_over = True
        stop_music()

        if sfx_enabled:
            sounds.play_game_over()

        return

    # Check whether food is eaten
    eating = (new_head == food)

    # Allow movement into old tail position
    # only when the tail will move away.
    collision_body = snake if eating else snake[:-1]

    # Check self collision
    if new_head in collision_body:

        game_over = True
        stop_music()

        if sfx_enabled:
            sounds.play_game_over()

        return

    # Move snake
    snake.insert(0, new_head)

    if eating:

        if sfx_enabled:
            sounds.play_eat()

        score += 10
        level = 1 + score // 50

        food = create_food()

        # Board is full
        if food is None:

            game_over = True
            stop_music()

            if sfx_enabled:
                sounds.play_game_over()

    else:

        snake.pop()


# ==========================================
# INITIALIZE
# ==========================================

reset_game()

# Start at the menu
screen_state = "menu"


# ==========================================
# MAIN GAME LOOP
# ==========================================

while running:

    if screen_state == "game":

        current_fps = min(
            FPS + (level - 1) * 2,
            25
        )

    else:

        current_fps = MENU_FPS

    clock.tick(current_fps)

    # Handle events
    for event in pygame.event.get():
        handle_input(event)

    # Draw background
    draw_background()

    # Draw the current screen
    if screen_state == "menu":

        draw_main_menu()

    elif screen_state == "settings":

        draw_settings()

    elif screen_state == "game":

        update_game()

        draw_ui()
        draw_snake()
        draw_food()

        if game_over:
            show_game_over()

    pygame.display.flip()


# ==========================================
# EXIT
# ==========================================

stop_music()
pygame.quit()
sys.exit()
