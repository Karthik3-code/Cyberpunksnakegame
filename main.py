
import pygame
import random
import sys
from sound_system import SoundSystem


# ==========================================
# CYBERPUNK SNAKE
# ==========================================

pygame.init()
sounds = SoundSystem()
sounds.play_music()

# Screen settings
WIDTH = 900
HEIGHT = 600
CELL = 20
TOP_BAR = 40
FPS = 12

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CYBERPUNK SNAKE")

clock = pygame.time.Clock()

# Colors
BLACK = (5, 5, 15)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 180)
GREEN = (0, 255, 120)
WHITE = (255, 255, 255)
GRID = (15, 30, 45)

# Fonts
font = pygame.font.SysFont("consolas", 24, bold=True)
big_font = pygame.font.SysFont("consolas", 55, bold=True)

# Game variables
snake = []
food = None
direction = (CELL, 0)
next_direction = (CELL, 0)

score = 0
level = 1
game_over = False
running = True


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
    screen.fill(BLACK)

    # Neon grid
    for x in range(0, WIDTH, CELL):
        pygame.draw.line(
            screen, GRID,
            (x, TOP_BAR), (x, HEIGHT), 1
        )

    for y in range(TOP_BAR, HEIGHT, CELL):
        pygame.draw.line(
            screen, GRID,
            (0, y), (WIDTH, y), 1
        )

    pygame.draw.line(
        screen, CYAN,
        (0, TOP_BAR), (WIDTH, TOP_BAR), 2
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

    if food is not None:
        draw_glow(food, MAGENTA)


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

    quit_text = font.render(
        "PRESS ESC TO EXIT", True, WHITE
    )

    screen.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2, 220)
        )
    )

    screen.blit(
        final_score,
        final_score.get_rect(
            center=(WIDTH // 2, 290)
        )
    )

    screen.blit(
        restart,
        restart.get_rect(
            center=(WIDTH // 2, 350)
        )
    )

    screen.blit(
        quit_text,
        quit_text.get_rect(
            center=(WIDTH // 2, 400)
        )
    )


# ==========================================
# HANDLE INPUT
# ==========================================

def handle_input(event):

    global next_direction
    global running

    if event.type == pygame.QUIT:
        running = False

    if event.type == pygame.KEYDOWN:

        if event.key == pygame.K_ESCAPE:
            running = False

        if game_over:

            if event.key == pygame.K_r:
                reset_game()

        else:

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
        sounds.play_game_over()
        return

    # Determine whether food is being eaten
    eating = (new_head == food)

    # Allow movement into the old tail position
    # only when the tail will move away.
    collision_body = snake if eating else snake[:-1]

    # Check self collision
    if new_head in collision_body:
        game_over = True
        sounds.play_game_over()
        return

    # Move snake
    snake.insert(0, new_head)

    if eating:
        sounds.play_eat()

        score += 10
        level = 1 + score // 50

        # Generate replacement food
        food = create_food()

        # Board is full
        if food is None:
            game_over = True
            sounds.play_game_over()

    else:

        # Remove tail to maintain snake length
        snake.pop()


# ==========================================
# INITIALIZE
# ==========================================

reset_game()
sounds.play_music()


# ==========================================
# MAIN GAME LOOP
# ==========================================

while running:

    # Increase speed as levels increase
    current_fps = min(FPS + (level - 1) * 2, 25)

    clock.tick(current_fps)

    # Handle events
    for event in pygame.event.get():
        handle_input(event)

    # Update
    update_game()

    # Draw everything
    draw_background()
    draw_ui()
    draw_snake()
    draw_food()

    if game_over:
        show_game_over()

    pygame.display.flip()


# ==========================================
# EXIT
# ==========================================

pygame.quit()
sys.exit()
