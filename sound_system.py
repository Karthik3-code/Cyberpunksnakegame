
import pygame
import math
import array
import os


class SoundSystem:

    def __init__(self):

        # Audio availability
        self.available = True

        # Safe default values
        self.music_channel = None
        self.music_volume = 0.40
        self.volume_step = 0.05

        self.music_tracks = []
        self.music_track_names = []
        self.current_track_index = 0
        self.music = None

        self.eat_sound = None
        self.game_over_sound = None

        self.sample_rate = 22050
        self.sample_size = -16
        self.channels = 1

        # Initialize audio
        if not pygame.mixer.get_init():

            try:
                pygame.mixer.init(
                    frequency=22050,
                    size=-16,
                    channels=1,
                    buffer=512
                )

            except pygame.error as error:

                print("Audio initialization failed:", error)
                self.available = False
                return

        mixer_settings = pygame.mixer.get_init()

        if not mixer_settings:
            self.available = False
            return

        self.sample_rate, self.sample_size, self.channels = (
            mixer_settings
        )

        pygame.mixer.set_num_channels(8)

        # Dedicated background music channel
        self.music_channel = pygame.mixer.Channel(0)

        # Load music files
        self.load_music_tracks()

        # Use generated music if no files were loaded
        if self.music_tracks:

            self.music = self.music_tracks[0]

        else:

            self.music = self.create_music()

            if self.music:

                self.music_tracks.append(self.music)

                self.music_track_names.append(
                    "Generated Synthwave"
                )

        # Create sound effects
        self.eat_sound = self.create_eat_sound()
        self.game_over_sound = self.create_game_over_sound()

        if self.eat_sound:
            self.eat_sound.set_volume(0.65)

        if self.game_over_sound:
            self.game_over_sound.set_volume(0.7)

    # ----------------------------------
    # LOAD MUSIC FILES
    # ----------------------------------

    def load_music_tracks(self):

        if not self.available:
            return

        music_folder = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "music"
        )

        if not os.path.isdir(music_folder):

            print("Music folder not found.")
            return

        for filename in sorted(os.listdir(music_folder)):

            if filename.lower().endswith(".ogg"):

                path = os.path.join(
                    music_folder,
                    filename
                )

                try:

                    track = pygame.mixer.Sound(path)
                    track.set_volume(1.0)

                    self.music_tracks.append(track)
                    self.music_track_names.append(filename)

                    print("Loaded music:", filename)

                except pygame.error as error:

                    print(
                        "Could not load",
                        filename,
                        error
                    )

    # ----------------------------------
    # CONVERT SAMPLES INTO PYGAME SOUND
    # ----------------------------------

    def make_sound(self, samples):

        if not self.available:
            return None

        audio = array.array("h")

        for sample in samples:

            value = int(
                max(-1.0, min(1.0, sample)) * 32767
            )

            for _ in range(self.channels):
                audio.append(value)

        try:

            return pygame.mixer.Sound(
                buffer=audio.tobytes()
            )

        except pygame.error as error:

            print("Could not create sound:", error)
            return None

    # ----------------------------------
    # CREATE SYNTHWAVE BACKGROUND MUSIC
    # ----------------------------------

    def create_music(self):

        if not self.available:
            return None

        sr = self.sample_rate

        bpm = 110
        beat = 60 / bpm
        duration = beat * 16

        total_samples = int(sr * duration)

        notes = [
            220.00, 261.63, 329.63, 392.00,
            440.00, 392.00, 329.63, 261.63,
            196.00, 246.94, 293.66, 392.00,
            440.00, 392.00, 293.66, 246.94
        ]

        samples = []

        for i in range(total_samples):

            t = i / sr

            step = int(t / (beat / 2)) % len(notes)
            frequency = notes[step]

            lead = (
                math.sin(2 * math.pi * frequency * t)
                + 0.3 * math.sin(
                    2 * math.pi * frequency * 2 * t
                )
            ) * 0.13

            bass_frequency = notes[
                (step // 4 * 4) % len(notes)
            ] / 2

            bass = (
                math.sin(
                    2 * math.pi * bass_frequency * t
                ) * 0.20
            )

            pad = (
                math.sin(2 * math.pi * 110 * t)
                + math.sin(2 * math.pi * 164.81 * t)
            ) * 0.045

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

            music_sample = lead + bass + pad + kick

            samples.append(music_sample * 0.75)

        return self.make_sound(samples)

    # ----------------------------------
    # CREATE FOOD EATING SOUND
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

            samples.append(
                tone * envelope * 0.65
            )

        return self.make_sound(samples)

    # ----------------------------------
    # CREATE GAME OVER SOUND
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

            samples.append(
                tone * envelope * 0.65
            )

        return self.make_sound(samples)

    # ----------------------------------
    # PLAY BACKGROUND MUSIC
    # ----------------------------------

    def play_music(self):

        if not self.available:
            return

        if not self.music:
            return

        if self.music_channel is None:
            return

        if not self.music_channel.get_busy():

            self.music_channel.set_volume(
                self.music_volume
            )

            self.music_channel.play(
                self.music,
                loops=-1
            )

    # ----------------------------------
    # STOP BACKGROUND MUSIC
    # ----------------------------------

    def stop_music(self):

        if self.available and self.music_channel:

            self.music_channel.stop()

    # ----------------------------------
    # NEXT TRACK
    # ----------------------------------

    def next_track(self):

        if not self.available or not self.music_tracks:
            return

        was_playing = self.music_channel.get_busy()

        self.music_channel.stop()

        self.current_track_index = (
            self.current_track_index + 1
        ) % len(self.music_tracks)

        self.music = self.music_tracks[
            self.current_track_index
        ]

        print(
            "Now playing:",
            self.current_track_name()
        )

        if was_playing:
            self.play_music()

    # ----------------------------------
    # CURRENT TRACK NAME
    # ----------------------------------

    def current_track_name(self):

        if not self.music_track_names:
            return "No track"

        return self.music_track_names[
            self.current_track_index
        ]

    # ----------------------------------
    # MUSIC VOLUME
    # ----------------------------------

    def set_music_volume(self, volume):

        self.music_volume = max(
            0.0,
            min(1.0, volume)
        )

        if self.available and self.music_channel:

            self.music_channel.set_volume(
                self.music_volume
            )

        print(
            "Music volume:",
            round(self.music_volume * 100),
            "%"
        )

    # ----------------------------------
    # INCREASE MUSIC VOLUME
    # ----------------------------------

    def increase_music_volume(self):

        self.set_music_volume(
            self.music_volume + self.volume_step
        )

    # ----------------------------------
    # DECREASE MUSIC VOLUME
    # ----------------------------------

    def decrease_music_volume(self):

        self.set_music_volume(
            self.music_volume - self.volume_step
        )

    # ----------------------------------
    # PLAY FOOD EATING SOUND
    # ----------------------------------

    def play_eat(self):

        if self.available and self.eat_sound:
            self.eat_sound.play()

    # ----------------------------------
    # PLAY GAME OVER SOUND
    # ----------------------------------

    def play_game_over(self):

        self.stop_music()

        if self.available and self.game_over_sound:
            self.game_over_sound.play()

    # ----------------------------------
    # COMPATIBILITY WITH MAIN.PY
    # ----------------------------------

    def get_music_reactivity(self):

        # No beat detection or audio analysis.
        # Kept only so older main.py code remains compatible.

        return {
            "beat": False,
            "bass": 0.0,
            "energy": 0.0
        }

    # ----------------------------------
    # STOP ALL AUDIO
    # ----------------------------------

    def stop(self):

        if not self.available:
            return

        if self.music_channel:
            self.music_channel.stop()

        pygame.mixer.stop()
