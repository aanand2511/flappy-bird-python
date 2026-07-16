"""
🐦 FLAPPY BIRD CLONE — Premium Python Edition
Built with Pygame | Smooth 60fps Gameplay
"""

import pygame
import sys
import random
import math

# ─────────────────────────────────────────────
# INIT
# ─────────────────────────────────────────────
pygame.init()
pygame.mixer.init()

# Screen
WIDTH, HEIGHT = 480, 700
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🐦 Flappy Bird — Python Edition")
clock = pygame.time.Clock()

# ─────────────────────────────────────────────
# COLORS
# ─────────────────────────────────────────────
SKY_TOP = (25, 25, 60)
SKY_BOTTOM = (70, 130, 180)
GROUND_COLOR = (222, 184, 135)
GROUND_DARK = (180, 140, 100)
PIPE_COLOR = (46, 139, 87)
PIPE_HIGHLIGHT = (60, 179, 113)
PIPE_DARK = (34, 100, 64)
PIPE_CAP_COLOR = (40, 120, 75)
BIRD_BODY = (255, 215, 0)
BIRD_WING = (255, 165, 0)
BIRD_EYE_WHITE = (255, 255, 255)
BIRD_EYE_BLACK = (0, 0, 0)
BIRD_BEAK = (255, 100, 50)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SCORE_GOLD = (255, 215, 0)
OVERLAY_COLOR = (0, 0, 0, 150)
STAR_COLOR = (255, 255, 200)
CLOUD_COLOR = (255, 255, 255, 80)

# ─────────────────────────────────────────────
# FONTS
# ─────────────────────────────────────────────
font_large = pygame.font.SysFont("Arial", 64, bold=True)
font_medium = pygame.font.SysFont("Arial", 36, bold=True)
font_small = pygame.font.SysFont("Arial", 24)
font_tiny = pygame.font.SysFont("Arial", 18)

# ─────────────────────────────────────────────
# GAME CONSTANTS
# ─────────────────────────────────────────────
GRAVITY = 0.45
FLAP_STRENGTH = -8.5
BIRD_X = 80
BIRD_SIZE = 28
PIPE_WIDTH = 65
PIPE_GAP = 170
PIPE_SPEED = 3
PIPE_SPAWN_INTERVAL = 90  # frames
GROUND_HEIGHT = 80
GROUND_Y = HEIGHT - GROUND_HEIGHT

# ─────────────────────────────────────────────
# SOUND GENERATION (procedural beeps)
# ─────────────────────────────────────────────
def generate_beep(frequency=800, duration_ms=80, volume=0.3):
    """Generate a simple beep sound procedurally."""
    sample_rate = 44100
    n_samples = int(sample_rate * duration_ms / 1000)
    buf = bytearray(n_samples * 2)  # 16-bit mono
    for i in range(n_samples):
        t = i / sample_rate
        # Sine wave with envelope
        envelope = 1.0 - (i / n_samples)
        value = int(32767 * volume * envelope * math.sin(2 * math.pi * frequency * t))
        value = max(-32768, min(32767, value))
        buf[i * 2] = value & 0xFF
        buf[i * 2 + 1] = (value >> 8) & 0xFF
    sound = pygame.mixer.Sound(buffer=bytes(buf))
    return sound

try:
    snd_flap = generate_beep(600, 60, 0.2)
    snd_score = generate_beep(1000, 100, 0.25)
    snd_hit = generate_beep(200, 200, 0.3)
    snd_die = generate_beep(150, 300, 0.3)
    sounds_ok = True
except Exception:
    sounds_ok = False

# ─────────────────────────────────────────────
# BACKGROUND ELEMENTS
# ─────────────────────────────────────────────
class Star:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, GROUND_Y // 2)
        self.size = random.uniform(1, 2.5)
        self.twinkle_speed = random.uniform(0.02, 0.06)
        self.phase = random.uniform(0, math.pi * 2)

    def draw(self, surface, frame):
        alpha = 0.3 + 0.7 * abs(math.sin(frame * self.twinkle_speed + self.phase))
        brightness = int(255 * alpha)
        color = (brightness, brightness, int(brightness * 0.9))
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), int(self.size))


class Cloud:
    def __init__(self, x=None):
        self.x = x if x is not None else random.randint(0, WIDTH)
        self.y = random.randint(40, GROUND_Y // 3)
        self.width = random.randint(60, 120)
        self.height = random.randint(20, 40)
        self.speed = random.uniform(0.2, 0.5)
        self.alpha = random.randint(40, 80)

    def update(self):
        self.x -= self.speed
        if self.x + self.width < 0:
            self.x = WIDTH + random.randint(10, 100)
            self.y = random.randint(40, GROUND_Y // 3)

    def draw(self, surface):
        cloud_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        # Draw 3 overlapping ellipses for cloud shape
        w, h = self.width, self.height
        col = (255, 255, 255, self.alpha)
        pygame.draw.ellipse(cloud_surf, col, (0, h // 4, w * 0.6, h * 0.6))
        pygame.draw.ellipse(cloud_surf, col, (w * 0.2, 0, w * 0.5, h * 0.8))
        pygame.draw.ellipse(cloud_surf, col, (w * 0.4, h // 4, w * 0.6, h * 0.6))
        surface.blit(cloud_surf, (int(self.x), int(self.y)))


# ─────────────────────────────────────────────
# PARTICLES
# ─────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color=None):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-5, -1)
        self.life = random.randint(15, 35)
        self.max_life = self.life
        self.size = random.uniform(2, 5)
        self.color = color or random.choice([
            (255, 215, 0), (255, 165, 0), (255, 100, 50),
            (255, 255, 100), (255, 200, 50)
        ])

    def update(self):
        self.x += self.vx
        self.vy += 0.15
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        alpha = max(0, self.life / self.max_life)
        r, g, b = self.color
        size = max(1, int(self.size * alpha))
        pygame.draw.circle(surface, (r, g, b), (int(self.x), int(self.y)), size)

    @property
    def alive(self):
        return self.life > 0


# ─────────────────────────────────────────────
# BIRD
# ─────────────────────────────────────────────
class Bird:
    def __init__(self):
        self.x = BIRD_X
        self.y = HEIGHT // 2
        self.velocity = 0
        self.angle = 0
        self.wing_frame = 0
        self.alive = True

    def flap(self):
        if self.alive:
            self.velocity = FLAP_STRENGTH
            if sounds_ok:
                snd_flap.play()

    def update(self):
        if self.alive:
            self.velocity += GRAVITY
            self.velocity = min(self.velocity, 12)
            self.y += self.velocity

            # Angle based on velocity
            target_angle = -self.velocity * 3
            target_angle = max(-70, min(30, target_angle))
            self.angle += (target_angle - self.angle) * 0.15

            # Wing animation
            self.wing_frame = (self.wing_frame + 0.3) % (math.pi * 2)

    def draw(self, surface):
        # Create bird surface
        bird_surf = pygame.Surface((60, 60), pygame.SRCALPHA)
        cx, cy = 30, 30

        # Body shadow
        pygame.draw.ellipse(bird_surf, (200, 160, 0),
                            (cx - BIRD_SIZE + 2, cy - BIRD_SIZE * 0.7 + 2,
                             BIRD_SIZE * 2, BIRD_SIZE * 1.5))

        # Body
        pygame.draw.ellipse(bird_surf, BIRD_BODY,
                            (cx - BIRD_SIZE, cy - BIRD_SIZE * 0.7,
                             BIRD_SIZE * 2, BIRD_SIZE * 1.5))

        # Body highlight
        pygame.draw.ellipse(bird_surf, (255, 235, 80),
                            (cx - BIRD_SIZE * 0.6, cy - BIRD_SIZE * 0.5,
                             BIRD_SIZE * 1.2, BIRD_SIZE * 0.8))

        # Wing
        wing_offset = math.sin(self.wing_frame) * 6
        wing_points = [
            (cx - 5, cy),
            (cx - 20, cy + wing_offset - 5),
            (cx - 15, cy + wing_offset + 5),
            (cx - 2, cy + 5)
        ]
        pygame.draw.polygon(bird_surf, BIRD_WING, wing_points)

        # Eye white
        pygame.draw.circle(bird_surf, BIRD_EYE_WHITE,
                           (cx + BIRD_SIZE * 0.5, cy - BIRD_SIZE * 0.15), 8)
        # Eye pupil
        pygame.draw.circle(bird_surf, BIRD_EYE_BLACK,
                           (cx + BIRD_SIZE * 0.6, cy - BIRD_SIZE * 0.15), 4)
        # Eye shine
        pygame.draw.circle(bird_surf, WHITE,
                           (cx + BIRD_SIZE * 0.65, cy - BIRD_SIZE * 0.25), 2)

        # Beak
        beak_points = [
            (cx + BIRD_SIZE, cy),
            (cx + BIRD_SIZE + 12, cy + 4),
            (cx + BIRD_SIZE, cy + 8)
        ]
        pygame.draw.polygon(bird_surf, BIRD_BEAK, beak_points)
        pygame.draw.polygon(bird_surf, (200, 80, 30), [
            (cx + BIRD_SIZE, cy + 4),
            (cx + BIRD_SIZE + 12, cy + 4),
            (cx + BIRD_SIZE, cy + 8)
        ])

        # Rotate
        rotated = pygame.transform.rotate(bird_surf, self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(rotated, rect)

    def get_rect(self):
        return pygame.Rect(self.x - BIRD_SIZE * 0.6, self.y - BIRD_SIZE * 0.5,
                           BIRD_SIZE * 1.2, BIRD_SIZE)


# ─────────────────────────────────────────────
# PIPE
# ─────────────────────────────────────────────
class Pipe:
    def __init__(self, x):
        self.x = x
        min_top = 80
        max_top = GROUND_Y - PIPE_GAP - 80
        self.top_height = random.randint(min_top, max_top)
        self.bottom_y = self.top_height + PIPE_GAP
        self.scored = False
        self.passed = False

    def update(self):
        self.x -= PIPE_SPEED

    def draw(self, surface):
        cap_h = 20
        cap_overhang = 6

        # ── TOP PIPE ──
        # Main body
        pygame.draw.rect(surface, PIPE_COLOR,
                         (self.x, 0, PIPE_WIDTH, self.top_height))
        # Highlight stripe
        pygame.draw.rect(surface, PIPE_HIGHLIGHT,
                         (self.x + 5, 0, 10, self.top_height))
        # Dark edge
        pygame.draw.rect(surface, PIPE_DARK,
                         (self.x + PIPE_WIDTH - 8, 0, 8, self.top_height))
        # Cap
        pygame.draw.rect(surface, PIPE_CAP_COLOR,
                         (self.x - cap_overhang, self.top_height - cap_h,
                          PIPE_WIDTH + cap_overhang * 2, cap_h))
        pygame.draw.rect(surface, PIPE_HIGHLIGHT,
                         (self.x - cap_overhang + 3, self.top_height - cap_h + 3,
                          8, cap_h - 6))
        # Cap border
        pygame.draw.rect(surface, PIPE_DARK,
                         (self.x - cap_overhang, self.top_height - cap_h,
                          PIPE_WIDTH + cap_overhang * 2, cap_h), 2)

        # ── BOTTOM PIPE ──
        bottom_h = GROUND_Y - self.bottom_y
        # Main body
        pygame.draw.rect(surface, PIPE_COLOR,
                         (self.x, self.bottom_y, PIPE_WIDTH, bottom_h))
        # Highlight stripe
        pygame.draw.rect(surface, PIPE_HIGHLIGHT,
                         (self.x + 5, self.bottom_y, 10, bottom_h))
        # Dark edge
        pygame.draw.rect(surface, PIPE_DARK,
                         (self.x + PIPE_WIDTH - 8, self.bottom_y, 8, bottom_h))
        # Cap
        pygame.draw.rect(surface, PIPE_CAP_COLOR,
                         (self.x - cap_overhang, self.bottom_y,
                          PIPE_WIDTH + cap_overhang * 2, cap_h))
        pygame.draw.rect(surface, PIPE_HIGHLIGHT,
                         (self.x - cap_overhang + 3, self.bottom_y + 3,
                          8, cap_h - 6))
        # Cap border
        pygame.draw.rect(surface, PIPE_DARK,
                         (self.x - cap_overhang, self.bottom_y,
                          PIPE_WIDTH + cap_overhang * 2, cap_h), 2)

    def get_rects(self):
        top_rect = pygame.Rect(self.x, 0, PIPE_WIDTH, self.top_height)
        bottom_rect = pygame.Rect(self.x, self.bottom_y,
                                  PIPE_WIDTH, GROUND_Y - self.bottom_y)
        return top_rect, bottom_rect

    @property
    def off_screen(self):
        return self.x + PIPE_WIDTH < 0


# ─────────────────────────────────────────────
# DRAW HELPERS
# ─────────────────────────────────────────────
def draw_gradient_sky(surface):
    """Draw a smooth gradient background."""
    for y in range(GROUND_Y):
        ratio = y / GROUND_Y
        r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * ratio)
        g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * ratio)
        b = int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


# Pre-render sky for performance
sky_surface = pygame.Surface((WIDTH, GROUND_Y))
draw_gradient_sky(sky_surface)


def draw_ground(surface, offset):
    """Draw the scrolling ground."""
    # Main ground
    pygame.draw.rect(surface, GROUND_COLOR,
                     (0, GROUND_Y, WIDTH, GROUND_HEIGHT))

    # Ground pattern (stripes)
    stripe_width = 30
    for i in range(-1, WIDTH // stripe_width + 2):
        x = (i * stripe_width - int(offset) % stripe_width)
        if i % 2 == 0:
            pygame.draw.rect(surface, GROUND_DARK,
                             (x, GROUND_Y, stripe_width, 15))

    # Ground top edge
    pygame.draw.line(surface, (139, 115, 85),
                     (0, GROUND_Y), (WIDTH, GROUND_Y), 3)

    # Grass
    grass_colors = [(80, 180, 60), (60, 160, 40), (100, 200, 80)]
    for i in range(-1, WIDTH // 12 + 2):
        x = (i * 12 - int(offset) % 12)
        color = grass_colors[i % 3]
        points = [(x, GROUND_Y), (x + 6, GROUND_Y - 10), (x + 12, GROUND_Y)]
        pygame.draw.polygon(surface, color, points)


def draw_score(surface, score, x, y, size="large"):
    """Draw score with shadow effect."""
    f = font_large if size == "large" else font_medium
    # Shadow
    shadow = f.render(str(score), True, BLACK)
    surface.blit(shadow, (x + 2, y + 2))
    # Main
    text = f.render(str(score), True, WHITE)
    surface.blit(text, (x, y))
    # Gold outline effect
    outline = f.render(str(score), True, SCORE_GOLD)
    surface.blit(outline, (x - 1, y - 1))


def draw_text_centered(surface, text, font, color, y, shadow=True):
    """Draw centered text with optional shadow."""
    rendered = font.render(text, True, color)
    x = (WIDTH - rendered.get_width()) // 2
    if shadow:
        shadow_surf = font.render(text, True, BLACK)
        surface.blit(shadow_surf, (x + 2, y + 2))
    surface.blit(rendered, (x, y))


def draw_button(surface, text, rect, hover=False):
    """Draw a styled button."""
    color = (80, 200, 120) if not hover else (100, 230, 140)
    border_color = (40, 120, 70) if not hover else (60, 160, 90)

    # Shadow
    shadow_rect = rect.copy()
    shadow_rect.y += 3
    pygame.draw.rect(surface, (0, 0, 0, 80), shadow_rect, border_radius=12)

    # Button body
    pygame.draw.rect(surface, color, rect, border_radius=12)
    pygame.draw.rect(surface, border_color, rect, 3, border_radius=12)

    # Highlight
    highlight = pygame.Rect(rect.x + 4, rect.y + 4, rect.width - 8, rect.height // 2 - 4)
    highlight_surf = pygame.Surface((highlight.width, highlight.height), pygame.SRCALPHA)
    pygame.draw.rect(highlight_surf, (255, 255, 255, 50), (0, 0, highlight.width, highlight.height),
                     border_radius=8)
    surface.blit(highlight_surf, highlight)

    # Text
    txt = font_small.render(text, True, WHITE)
    tx = rect.x + (rect.width - txt.get_width()) // 2
    ty = rect.y + (rect.height - txt.get_height()) // 2
    surface.blit(txt, (tx, ty))


# ─────────────────────────────────────────────
# GAME CLASS
# ─────────────────────────────────────────────
class Game:
    def __init__(self):
        self.state = "menu"  # menu, playing, dead
        self.bird = Bird()
        self.pipes = []
        self.particles = []
        self.score = 0
        self.best_score = 0
        self.frame = 0
        self.ground_offset = 0
        self.pipe_timer = 0
        self.shake = 0
        self.flash = 0

        # Background elements
        self.stars = [Star() for _ in range(30)]
        self.clouds = [Cloud(random.randint(0, WIDTH)) for _ in range(5)]

        # Menu animation
        self.menu_bird_y = HEIGHT // 2 - 40
        self.menu_bird_phase = 0

    def reset(self):
        self.bird = Bird()
        self.pipes = []
        self.particles = []
        self.score = 0
        self.frame = 0
        self.pipe_timer = 0
        self.shake = 0
        self.flash = 0

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_UP):
                if self.state == "menu":
                    self.state = "playing"
                    self.reset()
                    self.bird.flap()
                elif self.state == "playing":
                    self.bird.flap()
                elif self.state == "dead":
                    self.state = "menu"

            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.state == "menu":
                self.state = "playing"
                self.reset()
                self.bird.flap()
            elif self.state == "playing":
                self.bird.flap()
            elif self.state == "dead":
                self.state = "menu"

    def update(self):
        self.frame += 1

        # Clouds always move
        for cloud in self.clouds:
            cloud.update()

        if self.state == "menu":
            self.menu_bird_phase += 0.04
            self.menu_bird_y = HEIGHT // 2 - 40 + math.sin(self.menu_bird_phase) * 20
            self.ground_offset += 1
            return

        if self.state != "playing":
            # Update particles even when dead
            self.particles = [p for p in self.particles if p.alive]
            for p in self.particles:
                p.update()
            if self.shake > 0:
                self.shake -= 1
            if self.flash > 0:
                self.flash -= 1
            return

        # ── PLAYING STATE ──
        self.ground_offset += PIPE_SPEED

        # Bird
        self.bird.update()

        # Spawn pipes
        self.pipe_timer += 1
        if self.pipe_timer >= PIPE_SPAWN_INTERVAL:
            self.pipe_timer = 0
            self.pipes.append(Pipe(WIDTH + 20))

        # Update pipes
        for pipe in self.pipes:
            pipe.update()

        # Remove off-screen pipes
        self.pipes = [p for p in self.pipes if not p.off_screen]

        # Score check
        for pipe in self.pipes:
            if not pipe.scored and pipe.x + PIPE_WIDTH < self.bird.x:
                pipe.scored = True
                self.score += 1
                if sounds_ok:
                    snd_score.play()
                # Score particles
                for _ in range(10):
                    self.particles.append(
                        Particle(self.bird.x, self.bird.y,
                                 random.choice([(255, 215, 0), (255, 255, 100)]))
                    )

        # Update particles
        self.particles = [p for p in self.particles if p.alive]
        for p in self.particles:
            p.update()

        # ── COLLISION ──
        bird_rect = self.bird.get_rect()

        # Ground / ceiling
        if self.bird.y + BIRD_SIZE * 0.5 >= GROUND_Y or self.bird.y - BIRD_SIZE * 0.5 <= 0:
            self.die()
            return

        # Pipes
        for pipe in self.pipes:
            top_rect, bottom_rect = pipe.get_rects()
            if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect):
                self.die()
                return

    def die(self):
        self.bird.alive = False
        self.state = "dead"
        if self.score > self.best_score:
            self.best_score = self.score
        self.shake = 15
        self.flash = 8
        if sounds_ok:
            snd_hit.play()

        # Death particles
        for _ in range(25):
            self.particles.append(
                Particle(self.bird.x, self.bird.y,
                         random.choice([(255, 50, 50), (255, 100, 50), (255, 200, 50)]))
            )

    def draw(self):
        # Screen shake offset
        sx = random.randint(-self.shake, self.shake) if self.shake > 0 else 0
        sy = random.randint(-self.shake, self.shake) if self.shake > 0 else 0

        # Sky
        screen.blit(sky_surface, (sx, sy))

        # Stars
        for star in self.stars:
            star.draw(screen, self.frame)

        # Clouds
        for cloud in self.clouds:
            cloud.draw(screen)

        if self.state == "menu":
            self._draw_menu()
        elif self.state == "playing":
            self._draw_game(sx, sy)
        elif self.state == "dead":
            self._draw_game(sx, sy)
            self._draw_game_over()

        # Flash effect
        if self.flash > 0:
            flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            flash_alpha = int(200 * (self.flash / 8))
            flash_surf.fill((255, 255, 255, flash_alpha))
            screen.blit(flash_surf, (0, 0))

        pygame.display.flip()

    def _draw_menu(self):
        # Title
        draw_text_centered(screen, "FLAPPY BIRD", font_large, SCORE_GOLD, 120)
        draw_text_centered(screen, "Python Edition", font_small, WHITE, 190)

        # Animated bird on menu
        menu_bird = Bird()
        menu_bird.x = WIDTH // 2
        menu_bird.y = self.menu_bird_y
        menu_bird.wing_frame = self.menu_bird_phase * 3
        menu_bird.angle = math.sin(self.menu_bird_phase) * 10
        menu_bird.draw(screen)

        # Instructions
        alpha = int(128 + 127 * math.sin(self.frame * 0.05))
        instruction_color = (alpha, alpha, alpha)
        draw_text_centered(screen, "Press SPACE or Click to Play",
                           font_small, instruction_color, HEIGHT - 200, shadow=False)

        # Best score
        if self.best_score > 0:
            draw_text_centered(screen, f"Best: {self.best_score}",
                               font_medium, SCORE_GOLD, HEIGHT - 260)

        # Controls info
        draw_text_centered(screen, "SPACE / Click = Flap  |  ESC = Quit",
                           font_tiny, (150, 150, 170), HEIGHT - 130, shadow=False)

        # Ground
        draw_ground(screen, self.ground_offset)

    def _draw_game(self, sx, sy):
        # Pipes
        for pipe in self.pipes:
            pipe.draw(screen)

        # Ground
        draw_ground(screen, self.ground_offset)

        # Particles
        for p in self.particles:
            p.draw(screen)

        # Bird
        self.bird.draw(screen)

        # Score
        score_x = (WIDTH - font_large.size(str(self.score))[0]) // 2
        draw_score(screen, self.score, score_x, 30)

    def _draw_game_over(self):
        # Overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 130))
        screen.blit(overlay, (0, 0))

        # Game Over text
        draw_text_centered(screen, "GAME OVER", font_large, (255, 80, 80), 150)

        # Score panel
        panel_w, panel_h = 260, 180
        panel_x = (WIDTH - panel_w) // 2
        panel_y = 240

        # Panel background
        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (30, 30, 50, 220), (0, 0, panel_w, panel_h),
                         border_radius=15)
        pygame.draw.rect(panel, (100, 100, 140, 180), (0, 0, panel_w, panel_h),
                         2, border_radius=15)
        screen.blit(panel, (panel_x, panel_y))

        # Score
        draw_text_centered(screen, "Score", font_small, (180, 180, 200), panel_y + 15)
        draw_text_centered(screen, str(self.score), font_medium, WHITE, panel_y + 45)

        # Best
        draw_text_centered(screen, "Best", font_small, (180, 180, 200), panel_y + 95)
        best_color = SCORE_GOLD if self.score >= self.best_score else WHITE
        draw_text_centered(screen, str(self.best_score), font_medium, best_color, panel_y + 125)

        # New best indicator
        if self.score >= self.best_score and self.score > 0:
            glow = int(128 + 127 * math.sin(self.frame * 0.1))
            draw_text_centered(screen, "★ NEW BEST! ★", font_small,
                               (255, 215, glow), panel_y - 35)

        # Restart instruction
        alpha = int(128 + 127 * math.sin(self.frame * 0.06))
        draw_text_centered(screen, "Click or Press SPACE to Restart",
                           font_small, (alpha, alpha, alpha), HEIGHT - 160, shadow=False)


# ─────────────────────────────────────────────
# MAIN LOOP
# ─────────────────────────────────────────────
def main():
    game = Game()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            game.handle_input(event)

        game.update()
        game.draw()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
