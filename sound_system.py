import pygame
import math
import array
import random


class SoundSystem:

    def __init__(self):

        self.available = True

        # Initialize audio if necessary
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init(
                    frequency=22050,
                    size=-16,
                    channels=1,
                    buffer=512
                )
            except pygame.error:
                self.available = False
                return

        self.sample_rate, self.sample_size, self.channels = (
            pygame.mixer.get_init()
        )

        # Generate original sounds
        self.music = self.create_music()
        self.eat_sound = self.create_eat_sound()
        self.game_over_sound = self.create_game_over_sound()

        # Separate music and effects volumes
        if self.music:
            self.music.set_volume(0.25)

        if self.eat_sound:
            self.eat_sound.set_volume(0.65)

        if self.game_over_sound:
            self.game_over_sound.set_volume(0.7)
        pygame.mixer.set_num_channels(8)
    # ----------------------------------
    # CONVERT SAMPLES INTO PYGAME SOUND
    # ----------------------------------

    def make_sound(self, samples):

        if not self.available:
            return None

        audio = array.array("h")

        for sample in samples:
            value = int(max(-1.0, min(1.0, sample)) * 32767)

            for _ in range(self.channels):
                audio.append(value)

        return pygame.mixer.Sound(buffer=audio.tobytes())

    # ----------------------------------
    # ORIGINAL SYNTHWAVE BACKGROUND MUSIC
    # ----------------------------------

    def create_music(self):

        if not self.available:
            return None

        sr = self.sample_rate

        bpm = 110
        beat = 60 / bpm
        duration = beat * 16

        total_samples = int(sr * duration)

        # Original A-minor synth sequence
        notes = [
            220.00, 261.63, 329.63, 392.00,
            440.00, 392.00, 329.63, 261.63,
            196.00, 246.94, 293.66, 392.00,
            440.00, 392.00, 293.66, 246.94
        ]

        samples = []

        for i in range(total_samples):

            t = i / sr

            # Eighth-note arpeggio
            step = int(t / (beat / 2)) % len(notes)
            frequency = notes[step]

            # Smooth synth lead
            lead = (
                math.sin(2 * math.pi * frequency * t)
                + 0.3 * math.sin(
                    2 * math.pi * frequency * 2 * t
                )
            ) * 0.13

            # Deep bass
            bass_frequency = notes[(step // 4 * 4) % len(notes)] / 2

            bass = (
                math.sin(2 * math.pi * bass_frequency * t)
                * 0.20
            )

            # Soft atmospheric pad
            pad = (
                math.sin(2 * math.pi * 110 * t)
                + math.sin(2 * math.pi * 164.81 * t)
            ) * 0.045

            # Electronic kick on each beat
            beat_position = t % beat

            kick = 0

            if beat_position < 0.14:

                kick = (
                    math.sin(
                        2 * math.pi
                        * (65 - 30 * beat_position)
                        * t
                    )
                    * math.exp(-beat_position * 24)
                    * 0.22
                )

            # Mix all instruments
            music_sample = lead + bass + pad + kick

            # Gentle master volume
            samples.append(music_sample * 0.75)

        return self.make_sound(samples)

    # ----------------------------------
    # FOOD EATING SOUND
    # ----------------------------------

    def create_eat_sound(self):

        if not self.available:
            return None

        sr = self.sample_rate
        duration = 0.22

        samples = []

        for i in range(int(sr * duration)):

            t = i / sr

            frequency = 600 + 900 * t

            tone = math.sin(
                2 * math.pi * frequency * t
            )

            envelope = math.exp(-t * 13)

            samples.append(tone * envelope * 0.65)

        return self.make_sound(samples)

    # ----------------------------------
    # GAME OVER SOUND
    # ----------------------------------

    def create_game_over_sound(self):

        if not self.available:
            return None

        sr = self.sample_rate
        duration = 0.9

        samples = []

        for i in range(int(sr * duration)):

            t = i / sr

            frequency = 400 - 250 * (t / duration)

            tone = math.sin(
                2 * math.pi * frequency * t
            )

            envelope = math.exp(-t * 2.5)

            samples.append(tone * envelope * 0.65)

        return self.make_sound(samples)

    # ----------------------------------
    # PLAY BACKGROUND MUSIC
    # ----------------------------------

    def play_music(self):
     

     if self.available and self.music:

        if not pygame.mixer.get_busy():

            self.music.play(loops=-1)
    # ----------------------------------
    # PLAY EATING SOUND
    # ----------------------------------

    def play_eat(self):

        if self.eat_sound:
            self.eat_sound.play()

    # ----------------------------------
    # PLAY GAME OVER SOUND
    # ----------------------------------

    def play_game_over(self):

        if self.music:
            self.music.stop()

        if self.game_over_sound:
            self.game_over_sound.play()

    # ----------------------------------
    # STOP ALL AUDIO
    # ----------------------------------

    def stop(self):

        if not self.available:
            return

        pygame.mixer.stop()
