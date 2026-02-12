"""
Matrix Rain - Digital rain animation inspired by The Matrix
Author: FPERSON
Description: This script creates a visually appealing Matrix rain effect using Pygame. 

Features:
- Smooth falling characters with varying speeds and lengths
- Fading trail effect for a more authentic look
- Optimized rendering with character caching for better performance 
- Dynamic signature with pulsing brightness
- FPS counter with color-coded performance indicators

Controls:
- ESC: Quit the application
- SPACE: Reset the animation
- F: Toggle FPS display
"""
import pygame
import math
import random
import sys
import os
from pygame.locals import QUIT, KEYDOWN, K_ESCAPE, K_SPACE, K_f

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH = 800
HEIGHT = 600
FONT_SIZE = 22
FPS = 60
FONT_NAME = "matrix.code.nfi.otf"

# Colors (Matrix style)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 0)
DARKER_GREEN = (0, 150, 0)

# Colors for signature
BRIGHT_GREEN = (50, 255, 50)
GLOW_GREEN = (0, 100, 0)

# Signature text
sig_text = "CODE BY FPERSON"

# Optimization constants
CHARACTER_SET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*"
COLUMN_DENSITY = 20  # Pixels between columns
FADE_ALPHA = 40  # Trail effect intensity
SPEED_RANGE = (0.53, 1.47)
LENGTH_RANGE = (15, 35)
LEADER_RANGE = (0, 3)
CACHE_SIZE_LIMIT = 500  # Maximum cached character surfaces
CLEANUP_INTERVAL = FPS * 15  # 15 seconds of frames

# Signature animation constants
SIGNATURE_PULSE_SPEED = 0.005
SIGNATURE_BASE_BRIGHTNESS = 155
SIGNATURE_PULSE_AMPLITUDE = 100

# Character refresh settings
CHAR_REFRESH_PROBABILITY = 0.05  # 5% chance to refresh character each frame

class MatrixDrop:
    """Single column of falling characters with optimized rendering."""

    def __init__(self, x, y, font_height):
        self.x = x
        self.y = y
        self.font_height = font_height

        # Pre-calculate random values for better performance
        self._reset_properties()

        # Pre-generate character sequence for this column
        self._generate_character_sequence()

    def _reset_properties(self):
        """Reset properties when column reaches bottom."""
        self.speed = random.uniform(*SPEED_RANGE)
        self.max_length = random.randint(*LENGTH_RANGE)
        self.leader_pos = random.randint(*LEADER_RANGE)
        # Pre-calculate reset position
        self.reset_y = random.randint(-HEIGHT, -100)

    def _generate_character_sequence(self):
        """Pre-generate character sequence for better performance."""
        self.characters = [random.choice(CHARACTER_SET) for _ in range(self.max_length)]

    def update(self):
        """Update position with smooth movement."""
        self.y += self.speed

        # Occasionally refresh some characters for variety
        if random.random() < CHAR_REFRESH_PROBABILITY:
            idx = random.randint(0, self.max_length - 1)
            self.characters[idx] = random.choice(CHARACTER_SET)

        # Reset when reaching bottom
        if self.y > HEIGHT + self.max_length * self.font_height:
            self.y = self.reset_y
            self._reset_properties()
            self._generate_character_sequence()

    def _get_brightness(self, index):
        """Calculate brightness based on position in column."""
        # First character (index 0) is brightest, gets progressively darker
        brightness = max(40, 255 - (index * 5))
        return brightness

    def draw(self, screen, font, char_cache):
        """Draw the column of characters with optimized rendering."""
        for i in range(self.max_length):
            char_y = int(self.y - i * self.font_height)

            # Skip if outside visible area
            if char_y <= 0 or char_y >= HEIGHT:
                continue

            # Use pre-generated character
            char = self.characters[i]

            # Determine color
            if i == self.leader_pos:
                # White leader character
                color = WHITE
            else:
                # Green character with fading effect
                brightness = self._get_brightness(i)
                color = (0, brightness, 0)

            # Cache key for this character + color combination
            cache_key = (char, color)
            if cache_key not in char_cache:
                char_cache[cache_key] = font.render(char, True, color)

            screen.blit(char_cache[cache_key], (self.x, char_y))


class MatrixRain:
    """Main Matrix rain effect manager with comprehensive optimizations."""

    def __init__(self):
        """Initialize the Matrix rain effect."""
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(f"Matrix Rain - {sig_text}")
        self.clock = pygame.time.Clock()
        self.running = True
        self.show_fps = True  # Toggle for FPS display

        # Font and character rendering
        self.font = self._load_font()
        self.char_cache = {}  # Cache for rendered characters

        # Trail effect surface (optimized with persistent surface)
        self.fade_surface = self._create_fade_surface()

        # Create drops with optimized density
        self.drops = self._create_drops()

    def _load_font(self):
        """Load the Matrix font with absolute path fallback."""
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))

        font_paths = [
            os.path.join(BASE_DIR, "assets", "fonts", FONT_NAME),
            # Fallbacks
            os.path.join(BASE_DIR, FONT_NAME),
            os.path.join(BASE_DIR, "fonts", FONT_NAME),
            os.path.join(BASE_DIR, FONT_NAME),
            FONT_NAME
        ]

        for path in font_paths:
            if os.path.exists(path):
                try:
                    font = pygame.font.Font(path, FONT_SIZE)
                    print(f"[✓] Font loaded successfully: {path}")
                    return font
                except pygame.error as e:
                    print(f"[!] Pygame error loading {path}: {e}")
                    continue

        print(f"[!] Matrix font not found in any of: {font_paths}")
        return pygame.font.Font(None, FONT_SIZE)

    def _create_fade_surface(self):
        """Create optimized fade surface for trail effect."""
        surface = pygame.Surface((WIDTH, HEIGHT))
        surface.set_alpha(FADE_ALPHA)
        surface.fill(BLACK)
        return surface

    def _create_drops(self):
        """Initialize drops with optimal spacing for performance."""
        drops = []
        # Use step parameter for better column distribution
        for x in range(0, WIDTH, COLUMN_DENSITY):
            y = random.randint(-HEIGHT * 2, -100)  # Wider initial distribution
            drops.append(MatrixDrop(x, y, FONT_SIZE))
        return drops

    def _handle_events(self):
        """Process input events."""
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    self.running = False
                elif event.key == K_SPACE:
                    self._reset()  # Reset animation on space
                elif event.key == K_f:
                    self.show_fps = not self.show_fps  # Toggle FPS display
                    print(f"[✓] FPS display: {'ON' if self.show_fps else 'OFF'}")

    def _reset(self):
        """Reset the entire animation."""
        self.drops = self._create_drops()
        self.char_cache.clear()
        print("[✓] Animation reset")

    def _draw_signature(self):
        """Draw a stylized pulsing signature."""
 
        font_size = int(HEIGHT * 0.025) # Scale font size based on screen height
        font_sig = pygame.font.SysFont("Arial", font_size)

        # Position signature at bottom left with some padding
        margin = int(HEIGHT * 0.03)

        # Create a pulsing effect by modulating the brightness of the signature
        # Pulse value ranges from 0 to 1
        pulse = (math.sin(pygame.time.get_ticks() * SIGNATURE_PULSE_SPEED) + 1) / 2
        color = (0, int(SIGNATURE_BASE_BRIGHTNESS + (SIGNATURE_PULSE_AMPLITUDE * pulse)), 0)
        text = font_sig.render(sig_text, True, color)

        text_rect = text.get_rect(bottomleft=(margin, HEIGHT - margin))

        # Draw the text
        self.screen.blit(text, text_rect)

    def _draw_fps(self):
        """Draw FPS counter in bottom right corner."""
        if not self.show_fps:
            return

        font_size = int(HEIGHT * 0.025) # Scale font size based on screen height
        font_fps = pygame.font.SysFont("Arial", font_size)
        fps_value = self.clock.get_fps()
        fps_text = f"FPS: {fps_value:.1f}"

        # Use bright green for good FPS, darker green for lower FPS
        if fps_value >= FPS * 0.9:  # Within 90% of target FPS
            color = BRIGHT_GREEN
        elif fps_value >= FPS * 0.7:  # Within 70% of target FPS
            color = GREEN
        else:
            color = DARK_GREEN

        text = font_fps.render(fps_text, True, color)

        # Position at bottom right with padding
        margin = int(HEIGHT * 0.03)
        text_rect = text.get_rect(bottomright=(WIDTH - margin, HEIGHT - margin))

        self.screen.blit(text, text_rect)

    def _update_drops(self):
        """Update and draw all drops."""
        for drop in self.drops:
            drop.update()
            drop.draw(self.screen, self.font, self.char_cache)

    def _cleanup_cache(self):
        """Periodically clean character cache to prevent memory bloat."""
        if len(self.char_cache) > CACHE_SIZE_LIMIT:
            self.char_cache.clear()

    def run(self):
        """Main loop for the Matrix rain effect."""
        frame_counter = 0

        while self.running:
            # Event handling
            self._handle_events()

            # Clear screen and apply trail effect
            self.screen.fill(BLACK)
            self.screen.blit(self.fade_surface, (0, 0))

            # Update and draw Matrix drops
            self._update_drops()

            # Draw signature
            self._draw_signature()

            # Draw FPS counter if enabled
            self._draw_fps()

            # Increment frame counter and perform periodic cache cleanup
            frame_counter += 1
            if frame_counter % CLEANUP_INTERVAL == 0:
                self._cleanup_cache()
                frame_counter = 0

            # Refresh display
            pygame.display.flip()
            self.clock.tick(FPS)

        self._cleanup()

    def _cleanup(self):
        """Graceful shutdown and resource cleanup."""
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    # Start the Matrix rain effect
    try:
        MatrixRain().run()
    except KeyboardInterrupt:
        print("\n[!] Application terminated by user")
        pygame.quit()
        sys.exit()
    except Exception as e:
        print(f"[!] Error: {e}")
        pygame.quit()
        sys.exit(1)