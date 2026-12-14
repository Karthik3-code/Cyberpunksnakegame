
import pygame
import random
import math
import os


class VisualEffects:

    def __init__(self):

        # Main cyberpunk colours
        self.background_top = (5, 5, 25)
        self.background_bottom = (15, 10, 45)

        self.neon_blue = (0, 220, 255)
        self.neon_pink = (255, 20, 180)
        self.neon_purple = (130, 40, 255)

        self.grid_color = (20, 100, 180)

        # Animation counter
        self.frame = 0

        # Background image
        self.background_image = None
        self.scaled_background = None
        self.scaled_background_size = None

        background_path = os.path.join(
            os.path.dirname(__file__),
            "assets",
            "background.png"
        )

        try:
            self.background_image = pygame.image.load(
                background_path
            ).convert()

            print("Custom background loaded successfully!")

        except (pygame.error, FileNotFoundError):
            print("Could not load custom background. Using gradient.")

        # Rain particles
        self.rain = []

        for _ in range(100):
            self.rain.append({
                "x": random.randint(0, 900),
                "y": random.randint(0, 600),
                "speed": random.randint(5, 12),
                "length": random.randint(8, 18)
            })

        # Floating neon particles
        self.particles = []

        for _ in range(35):
            self.particles.append({
                "x": random.randint(0, 900),
                "y": random.randint(40, 600),
                "speed": random.uniform(0.3, 1.2),
                "size": random.randint(1, 3),
                "phase": random.uniform(0, math.pi * 2)
            })

        # City skyline data
        self.buildings = []
        self.building_size = None

    # ----------------------------------
    # CREATE CITY
    # ----------------------------------

    def create_city(self, width, height):

        self.buildings = []
        x = 0

        while x < width:

            building_width = random.randint(45, 85)
            building_height = random.randint(90, 190)

            building_y = height - building_height
            windows = []

            for wx in range(8, building_width - 8, 13):

                for wy in range(12, building_height - 10, 18):

                    if random.random() < 0.65:
                        windows.append({
                            "x": wx,
                            "y": wy,
                            "color": random.choice([
                                (0, 120, 180),
                                (0, 180, 220),
                                (120, 40, 180),
                                (180, 30, 130)
                            ])
                        })

            self.buildings.append({
                "x": x,
                "y": building_y,
                "width": building_width,
                "height": building_height,
                "windows": windows
            })

            x += building_width + random.randint(5, 12)

        self.building_size = (width, height)

    # ----------------------------------
    # DRAW GRADIENT BACKGROUND
    # ----------------------------------

    def draw_gradient(self, screen, width, height):

        for y in range(height):

            amount = y / max(height, 1)

            r = int(
                self.background_top[0] +
                (self.background_bottom[0] - self.background_top[0]) * amount
            )

            g = int(
                self.background_top[1] +
                (self.background_bottom[1] - self.background_top[1]) * amount
            )

            b = int(
                self.background_top[2] +
                (self.background_bottom[2] - self.background_top[2]) * amount
            )

            pygame.draw.line(
                screen,
                (r, g, b),
                (0, y),
                (width, y)
            )

    # ----------------------------------
    # DRAW CITY
    # ----------------------------------

    def draw_city(self, screen, width, height):

        if self.building_size != (width, height):
            self.create_city(width, height)

        for building in self.buildings:

            x = building["x"]
            y = building["y"]
            w = building["width"]
            h = building["height"]

            pygame.draw.rect(
                screen,
                (8, 12, 35),
                (x, y, w, h)
            )

            pygame.draw.line(
                screen,
                (20, 80, 150),
                (x, y),
                (x + w, y),
                2
            )

            pygame.draw.line(
                screen,
                (15, 55, 110),
                (x, y),
                (x, height),
                1
            )

            for window in building["windows"]:

                wx = x + window["x"]
                wy = y + window["y"]

                pygame.draw.rect(
                    screen,
                    window["color"],
                    (wx, wy, 5, 8)
                )

        glow_surface = pygame.Surface(
            (width, 35),
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            glow_surface,
            (0, 100, 180, 35),
            (0, 0, width, 35)
        )

        screen.blit(
            glow_surface,
            (0, height - 35)
        )

    # ----------------------------------
    # DRAW NEON GRID
    # ----------------------------------

    def draw_grid(self, screen, width, height, top_bar, cell):

        grid_surface = pygame.Surface(
            (width, height),
            pygame.SRCALPHA
        )

        offset = (self.frame * 1.5) % cell

        for x in range(0, width + cell, cell):

            pygame.draw.line(
                grid_surface,
                (0, 170, 230, 45),
                (x, top_bar),
                (x, height),
                1
            )

        for y in range(top_bar, height + cell, cell):

            animated_y = int(y + offset)

            if animated_y <= height:

                pygame.draw.line(
                    grid_surface,
                    (0, 180, 255, 65),
                    (0, animated_y),
                    (width, animated_y),
                    1
                )

        screen.blit(grid_surface, (0, 0))

    # ----------------------------------
    # DRAW RAIN
    # ----------------------------------

    def draw_rain(self, screen, width, height, top_bar):

        for drop in self.rain:

            x = drop["x"]
            y = drop["y"]

            pygame.draw.line(
                screen,
                (20, 100, 160),
                (x, y),
                (x - 3, y + drop["length"]),
                1
            )

            drop["y"] += drop["speed"]
            drop["x"] -= 1

            if drop["y"] > height:

                drop["y"] = random.randint(
                    max(0, top_bar - 50),
                    max(0, top_bar)
                )

                drop["x"] = random.randint(0, width)

            if drop["x"] < 0:
                drop["x"] = width

    # ----------------------------------
    # DRAW FLOATING PARTICLES
    # ----------------------------------

    def draw_particles(self, screen, width, height, top_bar):

        for particle in self.particles:

            x = int(particle["x"])
            y = int(particle["y"])

            pulse = (
                math.sin(
                    self.frame * 0.06 + particle["phase"]
                ) + 1
            ) / 2

            brightness = int(100 + pulse * 105)

            color = (
                0,
                brightness // 2,
                min(255, brightness)
            )

            pygame.draw.circle(
                screen,
                color,
                (x, y),
                particle["size"]
            )

            particle["y"] -= particle["speed"]

            if particle["y"] < top_bar:
                particle["y"] = height

            if particle["x"] > width:
                particle["x"] = 0

    # ----------------------------------
    # DRAW NEO CITY SIGN
    # ----------------------------------

    def draw_city_sign(self, screen, width, top_bar):

        sign_width = 155
        sign_height = 42

        sign_x = max(5, width - sign_width - 15)
        sign_y = top_bar + 12

        sign_surface = pygame.Surface(
            (sign_width, sign_height),
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            sign_surface,
            (5, 5, 25, 225),
            (0, 0, sign_width, sign_height),
            border_radius=6
        )

        # Fixed neon border - no beat reaction
        pygame.draw.rect(
            sign_surface,
            (0, 220, 255, 255),
            (0, 0, sign_width, sign_height),
            width=2,
            border_radius=6
        )

        # Gentle visual pulse independent of music
        pulse = (
            math.sin(self.frame * 0.08) + 1
        ) / 2

        text_color = (
            255,
            int(150 + pulse * 80),
            230
        )

        font = pygame.font.SysFont(
            "consolas",
            23,
            bold=True
        )

        text = font.render(
            "NEO CITY",
            True,
            text_color
        )

        text_rect = text.get_rect(
            center=(sign_width // 2, sign_height // 2)
        )

        sign_surface.blit(text, text_rect)

        screen.blit(
            sign_surface,
            (sign_x, sign_y)
        )

    # ----------------------------------
    # DRAW BACKGROUND
    # ----------------------------------

    def draw_background(
        self,
        screen,
        width,
        height,
        top_bar,
        cell,
        audio_reactivity=None
    ):

        # audio_reactivity is intentionally ignored.
        # Background effects do not react to music or beats.

        self.frame += 1

        # Draw custom background image
        if self.background_image:

            if self.scaled_background_size != (width, height):

                self.scaled_background = pygame.transform.scale(
                    self.background_image,
                    (width, height)
                )

                self.scaled_background_size = (width, height)

            screen.blit(
                self.scaled_background,
                (0, 0)
            )

        else:

            self.draw_gradient(
                screen,
                width,
                height
            )

        # Animated rain
        self.draw_rain(
            screen,
            width,
            height,
            top_bar
        )

        # Floating neon particles
        self.draw_particles(
            screen,
            width,
            height,
            top_bar
        )

        # NEO CITY sign
        self.draw_city_sign(
            screen,
            width,
            top_bar
        )

    # ----------------------------------
    # DRAW FOOD
    # ----------------------------------

    def draw_food(self, screen, food, cell):

        if food is None:
            return

        pulse = (
            math.sin(pygame.time.get_ticks() * 0.006) + 1
        ) / 2

        radius = int(cell * (0.30 + pulse * 0.12))

        center_x = food[0] + cell // 2
        center_y = food[1] + cell // 2

        # Outer pink glow
        glow_surface = pygame.Surface(
            (cell * 3, cell * 3),
            pygame.SRCALPHA
        )

        glow_center = (
            cell * 3 // 2,
            cell * 3 // 2
        )

        pygame.draw.circle(
            glow_surface,
            (255, 0, 180, 35),
            glow_center,
            cell
        )

        pygame.draw.circle(
            glow_surface,
            (255, 0, 180, 65),
            glow_center,
            int(cell * 0.7)
        )

        screen.blit(
            glow_surface,
            (
                center_x - cell * 3 // 2,
                center_y - cell * 3 // 2
            )
        )

        # Main food orb
        pygame.draw.circle(
            screen,
            (255, 20, 180),
            (center_x, center_y),
            radius
        )

        # Bright inner core
        pygame.draw.circle(
            screen,
            (255, 180, 245),
            (center_x - 2, center_y - 2),
            max(2, radius // 3)
        )

        # Neon outline
        pygame.draw.circle(
            screen,
            (255, 80, 220),
            (center_x, center_y),
            radius,
            2
        )
