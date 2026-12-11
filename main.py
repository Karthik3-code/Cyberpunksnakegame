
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
WIDTH = 900
HEIGHT = 600
CELL = 20
TOP_BAR = 40
FPS = 12
MENU_FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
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
    if music_enabled and sounds.available and sounds.music:
        sounds.music.play(loops=-1)


def stop_music():
    if sounds.available and sounds.music:
        sounds.music.stop()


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
        screen, WIDTH, HEIGHT, TOP_BAR, CELL
    )


# ==========================================
# NEON GLOW EFFECT
# ==========================================

def draw_glow(position, color):

    x, y = position

    glow_surface = pygame.Surface(
        (CELL * 3, CELL * 3),
        pygame.SRCALPHA
    )

    for radius, alpha in [
        (18, 25),
        (14, 45),
        (10, 80)
    ]:

        pygame.draw.circle(
            glow_surface,
            (*color, alpha),
            (CELL * 3 // 2, CELL * 3 // 2),
            radius
        )

    screen.blit(
        glow_surface,
        (x - CELL, y - CELL)
    )

    pygame.draw.rect(
        screen,
        color,
        (x + 2, y + 2, CELL - 4, CELL - 4),
        border_radius=5
    )


# ==========================================
# DRAW SNAKE
# ==========================================

def draw_snake():

    for index, segment in enumerate(snake):

        if index == 0:
            color = CYAN
        else:
            color = GREEN

        draw_glow(segment, color)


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

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 190))
    screen.blit(overlay, (0, 0))

    title = big_font.render(
        "GAME OVER", True, MAGENTA
    )

    final_score = font.render(
        f"FINAL SCORE: {score}", True, CYAN
    )

    restart = font.render(
        "PRESS R TO RESTART", True, WHITE
    )

    menu_text = font.render(
        "PRESS ESC FOR MENU", True, WHITE
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, 220))
    )

    screen.blit(
        final_score,
        final_score.get_rect(center=(WIDTH // 2, 290))
    )

    screen.blit(
        restart,
        restart.get_rect(center=(WIDTH // 2, 350))
    )

    screen.blit(
        menu_text,
        menu_text.get_rect(center=(WIDTH // 2, 400))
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

    # Animated title glow
    pulse = (math.sin(pygame.time.get_ticks() * 0.003) + 1) / 2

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

            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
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

        # GAME MOVEMENT CONTROLS
        if screen_state == "game":

            if event.key in (pygame.K_UP, pygame.K_w):

                if direction != (0, CELL):
                    next_direction = (0, -CELL)

            elif event.key in (pygame.K_DOWN, pygame.K_s):

                if direction != (0, -CELL):
                    next_direction = (0, CELL)

            elif event.key in (pygame.K_LEFT, pygame.K_a):

                if direction != (CELL, 0):
                    next_direction = (-CELL, 0)

            elif event.key in (pygame.K_RIGHT, pygame.K_d):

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
        current_fps = min(FPS + (level - 1) * 2, 25)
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
