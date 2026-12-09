import pygame
import random
import sys
import math

# Initialize pygame
pygame.init()
pygame.mixer.init()

# Window
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Treasure Hunter - Dungeon Quest")
clock = pygame.time.Clock()

# ── COLORS ──
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (34, 177, 76)
DARK_GREEN = (0, 60, 0)
DUNGEON_GREEN = (8, 40, 8)
STONE_GRAY = (60, 60, 60)
STONE_DARK = (40, 40, 40)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
GOLD = (255, 215, 0)
BROWN = (139, 69, 19)
HEART_RED = (220, 20, 60)
KEY_YELLOW = (200, 170, 50)
CYAN = (0, 255, 255)
MAGENTA = (200, 0, 255)

# ── WINDOW CONSTANTS ──
DUNGEON_HEIGHT = 130
PLAY_TOP = DUNGEON_HEIGHT
PLAY_BOTTOM = HEIGHT - 10
PLAY_LEFT = 10
PLAY_RIGHT = WIDTH - 10

# ── TIMER ──
TIME_LIMIT_MS = 60 * 60 * 1000  # 60 minutes

# ── LEVEL THRESHOLDS (based on total treasures collected) ──
LEVEL_2_AT = 5    # collect 5 treasures → advance to level 2
LEVEL_3_AT = 10   # collect 10 treasures → advance to level 3
LEVEL_3_WIN = 15  # collect 15 treasures → victory in level 3

# ── LOAD IMAGES ──
player_img = pygame.image.load("images/player.png").convert_alpha()
player_img = pygame.transform.scale(player_img, (60, 60))
enemy_img = pygame.image.load("images/enemy.png").convert_alpha()
enemy_img = pygame.transform.scale(enemy_img, (60, 60))
coin_img = pygame.image.load("images/coin.png").convert_alpha()
coin_img = pygame.transform.scale(coin_img, (40, 40))

# ── LOAD SOUNDS ──
coin_sound = pygame.mixer.Sound("sounds/coin.mp3")
gameover_sound = pygame.mixer.Sound("sounds/gameover.mp3")
pygame.mixer.music.load("sounds/background.mp3")

# ── FONTS ──
font_large = pygame.font.SysFont("Arial", 38)
font_medium = pygame.font.SysFont("Arial", 28)
font_small = pygame.font.SysFont("Arial", 20)
font_tiny = pygame.font.SysFont("Arial", 16)

# ── GENERATE LEVEL BACKGROUNDS ─────────────────────────────────

def make_level1_bg():
    bg = pygame.image.load("images/background.jpg").convert()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
    dark = pygame.Surface((WIDTH, HEIGHT))
    dark.set_alpha(150)
    dark.fill(BLACK)
    bg.blit(dark, (0, 0))
    dark.set_alpha(255)
    return bg


def make_level2_bg():
    """Cyber / neon city background."""
    surf = pygame.Surface((WIDTH, HEIGHT))
    surf.fill((6, 3, 18))
    # Cyan grid
    for x in range(0, WIDTH, 50):
        pygame.draw.line(surf, (12, 8, 40), (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, 50):
        pygame.draw.line(surf, (12, 8, 40), (0, y), (WIDTH, y), 1)
    # Neon dots
    for _ in range(250):
        px = random.randint(0, WIDTH)
        py = random.randint(0, HEIGHT)
        c = random.choice([(0, 180, 255), (180, 0, 255), (0, 255, 140)])
        pygame.draw.circle(surf, c, (px, py), random.randint(1, 3))
    # Horizontal neon scan lines
    for y in range(0, HEIGHT, 6):
        a = random.randint(0, 20)
        pygame.draw.line(surf, (0, 200, 255, a), (0, y), (WIDTH, y), 1)
    # Darken
    dark = pygame.Surface((WIDTH, HEIGHT))
    dark.set_alpha(90)
    dark.fill(BLACK)
    surf.blit(dark, (0, 0))
    return surf


def make_level3_bg():
    """Inferno / volcanic background."""
    surf = pygame.Surface((WIDTH, HEIGHT))
    surf.fill((12, 0, 0))
    # Lava cracks
    for _ in range(100):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)
        for _ in range(random.randint(10, 30)):
            c = random.choice([(140, 15, 0), (180, 40, 0), (230, 70, 0), (255, 160, 30)])
            r = random.randint(2, 6)
            pygame.draw.circle(surf, c, (x, y), r)
            x += random.randint(-6, 6)
            y += random.randint(-4, 4)
            x = max(0, min(WIDTH - 1, x))
            y = max(0, min(HEIGHT - 1, y))
    # Ember particles
    for _ in range(400):
        px = random.randint(0, WIDTH)
        py = random.randint(0, HEIGHT)
        b = random.randint(100, 255)
        pygame.draw.circle(surf, (b, b // 4, 0), (px, py), random.randint(1, 2))
    # Darken
    dark = pygame.Surface((WIDTH, HEIGHT))
    dark.set_alpha(70)
    dark.fill(BLACK)
    surf.blit(dark, (0, 0))
    return surf


# Pre-generate all level backgrounds
level_bgs = {
    1: make_level1_bg(),
    2: make_level2_bg(),
    3: make_level3_bg(),
}

# ── PLAYER ──
player = player_img.get_rect()
player.x = 120
player.y = PLAY_TOP + 60
player_speed = 5

lives = 3
max_lives = 3
invincible = False
invincible_timer = 0
INVINCIBLE_FRAMES = 60  # ~1 second

# ── ENEMIES ──
enemies = []          # list of enemy dicts
enemy_bullets = []    # shared bullet list
bullet_speed = 7
BULLET_W = 12
BULLET_H = 5
shoot_delay = 50      # frames between shots (decreases per level)

# ── COINS ──
coin = coin_img.get_rect()
score = 0           # display score (points)
treasures_collected = 0  # tracks ALL pickups for level progression
game_level = 1

# ── TREASURE CHESTS ──
treasures = []
TREASURE_SPAWN_DELAY = 360
treasure_spawn_timer = 0
MAX_TREASURES = 3

# ── KEYS (extra life power-up) ──
powerup_keys = []
KEY_SPAWN_DELAY = 600
key_spawn_timer = 0
key_on_screen = False

# ── PARTICLES ──
particles = []

# ── DUNGEON DECORATION DATA ──
pillar_positions = [80, 230, 380, 530, 680]

dungeon_stars = []
for _ in range(50):
    dungeon_stars.append({
        'x': random.randint(0, WIDTH),
        'y': random.randint(0, DUNGEON_HEIGHT),
        'size': random.uniform(1, 3),
        'speed': random.uniform(0.2, 0.8),
    })

# ── PAUSE & TIMER STATE ──
paused = False
game_start_time = 0
total_paused_time = 0
pause_start_time = 0

# ── LEVEL TRANSITION STATE ──
level_transition = False
level_transition_timer = 0
TRANSITION_DURATION = 90   # ~1.5 seconds

# ── CURRENT BACKGROUND ──
current_bg = level_bgs[1]

# ── HELPERS ──────────────────────────────────────────────────────

def clamp(val, lo, hi):
    return max(lo, min(val, hi))


def reset_game():
    global player, coin, score, lives, enemy_bullets
    global invincible, invincible_timer, treasures
    global powerup_keys, key_on_screen, particles, game_level
    global treasure_spawn_timer, key_spawn_timer, shoot_delay
    global enemies, paused, total_paused_time, game_start_time
    global pause_start_time, level_transition, level_transition_timer
    global current_bg, treasures_collected

    player.x = 120
    player.y = PLAY_TOP + 60
    coin.x = random.randint(60, 740)
    coin.y = random.randint(PLAY_TOP + 30, PLAY_BOTTOM - 40)
    score = 0
    treasures_collected = 0
    lives = 3
    game_level = 1
    current_bg = level_bgs[1]
    shoot_delay = 50
    bullet_speed = 7

    enemy_bullets.clear()
    invincible = False
    invincible_timer = 0
    treasures.clear()
    powerup_keys.clear()
    key_on_screen = False
    particles.clear()
    treasure_spawn_timer = 0
    key_spawn_timer = 0
    level_transition = False
    level_transition_timer = 0

    # Set up enemies for level 1
    setup_enemies(1)

    # Reset timers
    paused = False
    total_paused_time = 0
    game_start_time = pygame.time.get_ticks()
    pause_start_time = 0

    pygame.mixer.music.play(-1)


def setup_enemies(level):
    """Create enemies based on the current level."""
    global enemies, shoot_delay

    enemies.clear()
    enemy_bullets.clear()

    count = 2 if level >= 3 else 1

    for i in range(count):
        e = {
            'rect': enemy_img.get_rect(),
            'speed': 1.5 + (level - 1) * 0.8,
            'shoot_cooldown': random.randint(0, 40),
            'direction': 1 if i % 2 == 0 else -1,
            'y_float': 0.0,  # float-tracked y to avoid integer truncation bug
        }
        if i == 0:
            e['rect'].x = 680
        else:
            e['rect'].x = 520
        y_init = random.randint(PLAY_TOP + 20, PLAY_BOTTOM - 60)
        e['rect'].y = y_init
        e['y_float'] = float(y_init)
        enemies.append(e)

    shoot_delay = max(18, 90 - (level - 1) * 20)


def start_level_transition(new_level):
    global level_transition, level_transition_timer, game_level, current_bg

    level_transition = True
    level_transition_timer = TRANSITION_DURATION
    game_level = new_level
    current_bg = level_bgs[new_level]
    setup_enemies(new_level)

    # Reset player position
    player.x = 120
    player.y = PLAY_TOP + 60

    # Clear bullets and reposition coin
    enemy_bullets.clear()
    coin.x = random.randint(60, 740)
    coin.y = random.randint(PLAY_TOP + 30, PLAY_BOTTOM - 40)

    # Clear existing treasures/keys
    treasures.clear()
    powerup_keys.clear()
    key_on_screen = False


def spawn_particles(x, y, color, count=8):
    for _ in range(count):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1, 4)
        particles.append({
            'x': x, 'y': y,
            'dx': math.cos(angle) * speed,
            'dy': math.sin(angle) * speed,
            'life': 30,
            'color': color,
            'size': random.randint(2, 5),
        })


def update_particles():
    for p in particles[:]:
        p['x'] += p['dx']
        p['y'] += p['dy']
        p['dy'] += 0.15   # gravity
        p['life'] -= 1
        p['size'] *= 0.96
        if p['life'] <= 0 or p['size'] < 0.5:
            particles.remove(p)


def draw_particles():
    for p in particles:
        alpha = int(255 * (p['life'] / 30))
        color = (min(p['color'][0], alpha),
                 min(p['color'][1], alpha),
                 min(p['color'][2], alpha))
        pygame.draw.circle(screen, color,
                           (int(p['x']), int(p['y'])),
                           int(p['size']))


def draw_hearts():
    hx = 12
    hy = DUNGEON_HEIGHT + 16
    spacing = 22

    for i in range(max_lives):
        cx = hx + i * spacing + 8
        cy = hy + 7
        if i < lives:
            color = HEART_RED
            outline = (255, 100, 100)
        else:
            color = (60, 10, 10)
            outline = (80, 20, 20)
        points = [
            (cx, cy + 3),
            (cx - 6, cy - 3),
            (cx - 4, cy - 7),
            (cx, cy - 4),
            (cx + 4, cy - 7),
            (cx + 6, cy - 3),
        ]
        pygame.draw.polygon(screen, color, points)
        pygame.draw.polygon(screen, outline, points, 1)


def draw_dungeon():
    """Draw the dark-green structured dungeon zone at the top."""
    dungeon_rect = pygame.Rect(0, 0, WIDTH, DUNGEON_HEIGHT)
    pygame.draw.rect(screen, DUNGEON_GREEN, dungeon_rect)

    # Bottom border
    pygame.draw.line(screen, (20, 50, 20), (0, DUNGEON_HEIGHT - 2), (WIDTH, DUNGEON_HEIGHT - 2), 5)
    pygame.draw.line(screen, (0, 30, 0), (0, DUNGEON_HEIGHT - 1), (WIDTH, DUNGEON_HEIGHT - 1), 2)

    # Brick wall pattern
    brick_w = 48
    brick_h = 18
    for row in range(7):
        for col in range(18):
            offset = (brick_w // 2) if row % 2 == 1 else 0
            bx = col * brick_w + offset
            by = row * brick_h
            if bx > WIDTH or by > DUNGEON_HEIGHT - brick_h:
                continue
            shade = 1.0 - (row * 0.06)
            r = int(12 * shade)
            g = int(55 * shade)
            b = int(12 * shade)
            color = (r, g, b)
            pygame.draw.rect(screen, color, (bx + 1, by + 1, brick_w - 2, brick_h - 2))
            pygame.draw.rect(screen, (0, 70, 0), (bx + 1, by + 1, brick_w - 2, brick_h - 2), 1)

    # Stone pillars
    for px in pillar_positions:
        pygame.draw.rect(screen, (0, 20, 0), (px - 6, 4, 16, DUNGEON_HEIGHT - 6))
        pillar = pygame.Rect(px - 8, 4, 16, DUNGEON_HEIGHT - 6)
        pygame.draw.rect(screen, (25, 70, 25), pillar)
        pygame.draw.rect(screen, (50, 120, 50), pillar, 2)
        cap_top = pygame.Rect(px - 12, 0, 24, 10)
        pygame.draw.rect(screen, (30, 80, 30), cap_top)
        pygame.draw.rect(screen, (60, 140, 60), cap_top, 2)
        cap_bot = pygame.Rect(px - 12, DUNGEON_HEIGHT - 12, 24, 10)
        pygame.draw.rect(screen, (30, 80, 30), cap_bot)
        pygame.draw.rect(screen, (60, 140, 60), cap_bot, 2)

        # Torch flames on pillars
        torch_x = px + math.sin(pygame.time.get_ticks() * 0.004 + px) * 2
        for fi in range(2):
            ty = 30 + fi * 50
            glow_size = 14 + int(math.sin(pygame.time.get_ticks() * 0.01 + fi + px) * 3)
            glow = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
            for r in range(glow_size, 0, -1):
                alpha = max(0, 60 - (glow_size - r) * 4)
                pygame.draw.circle(glow, (200, 150, 50, alpha), (glow_size, glow_size), r)
            screen.blit(glow, (int(torch_x) - glow_size, ty - glow_size))
            pygame.draw.ellipse(screen, (255, 180, 50), (torch_x - 4, ty - 4, 10, 10))
            pygame.draw.ellipse(screen, (255, 255, 200), (torch_x - 1, ty - 1, 4, 6))

    # Twinkling stars
    now = pygame.time.get_ticks()
    for star in dungeon_stars:
        twinkle = (math.sin(now * 0.002 + star['x'] * 0.1) + 1) * 0.5
        bright = int(80 + 140 * twinkle)
        pygame.draw.circle(screen, (0, bright, 0),
                           (int(star['x']), int(star['y'])), star['size'])

    # Title text
    title = font_large.render("TREASURE HUNTER", True, GOLD)
    shadow = font_large.render("TREASURE HUNTER", True, (60, 40, 0))
    tx = WIDTH // 2 - title.get_width() // 2
    ty = 12
    screen.blit(shadow, (tx + 2, ty + 2))
    screen.blit(title, (tx, ty))

    # Level badge
    level_names = {1: "LEVEL 1 - DUNGEON", 2: "LEVEL 2 - NEON CITY", 3: "LEVEL 3 - INFERNO"}
    level_text = level_names.get(game_level, f"LEVEL {game_level}")
    level_badge = font_small.render(level_text, True, (200, 255, 200))
    badge_bg = pygame.Rect(WIDTH - 190, 8, 182, 26)
    pygame.draw.rect(screen, (10, 30, 10), badge_bg)
    pygame.draw.rect(screen, (0, 80, 0), badge_bg, 2)
    screen.blit(level_badge, (WIDTH - 182, 12))


def spawn_treasure():
    t = pygame.Rect(
        random.randint(60, 740),
        random.randint(PLAY_TOP + 30, PLAY_BOTTOM - 40),
        36, 36
    )
    treasures.append({'rect': t, 'life': 480})


def draw_treasure(t):
    rect = t['rect']
    pygame.draw.rect(screen, BROWN, rect)
    pygame.draw.rect(screen, GOLD, rect, 3)
    pygame.draw.line(screen, GOLD,
                     (rect.x + 4, rect.y + rect.height // 2 - 1),
                     (rect.x + rect.width - 4, rect.y + rect.height // 2 - 1), 3)
    pygame.draw.rect(screen, GOLD, (rect.x + rect.width // 2 - 3,
                                    rect.y + rect.height // 2 - 3, 6, 6))
    if t['life'] < 120 and (t['life'] // 8) % 2 == 0:
        pygame.draw.rect(screen, RED, rect, 2)
    hint = font_tiny.render("?", True, GOLD)
    screen.blit(hint, (rect.x + rect.width // 2 - 4,
                       rect.y + rect.height // 2 - 10))


def spawn_key():
    k = pygame.Rect(
        random.randint(60, 740),
        random.randint(PLAY_TOP + 30, PLAY_BOTTOM - 40),
        20, 20
    )
    powerup_keys.append({'rect': k, 'life': 600})


def draw_key(k):
    rect = k['rect']
    cx = rect.centerx
    cy = rect.centery
    pygame.draw.circle(screen, KEY_YELLOW, (cx - 4, cy), 6)
    pygame.draw.circle(screen, (180, 140, 0), (cx - 4, cy), 6, 2)
    pygame.draw.line(screen, KEY_YELLOW, (cx + 1, cy), (cx + 11, cy), 3)
    pygame.draw.line(screen, KEY_YELLOW, (cx + 11, cy), (cx + 11, cy + 4), 3)
    pygame.draw.line(screen, KEY_YELLOW, (cx + 8, cy), (cx + 8, cy + 3), 3)
    if k['life'] < 120 and (k['life'] // 8) % 2 == 0:
        pygame.draw.rect(screen, RED, rect, 2)


# ── SCREENS ──────────────────────────────────────────────────────

def game_over_screen(final_score, reason=""):
    gameover_sound.play()
    pygame.mixer.music.stop()

    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(200)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))

    title = font_large.render("☠ GAME OVER ☠", True, RED)
    score_text = font_medium.render(f"Final Score: {final_score}", True, WHITE)
    level_text = font_medium.render(f"Level Reached: {game_level}", True, GOLD)
    reason_text = font_medium.render(reason, True, ORANGE)
    restart_text = font_small.render("Press R to Restart  |  ESC to Quit", True, YELLOW)

    title_rect = title.get_rect(center=(WIDTH // 2, 160))
    reason_rect = reason_text.get_rect(center=(WIDTH // 2, 220))
    score_rect = score_text.get_rect(center=(WIDTH // 2, 270))
    level_rect = level_text.get_rect(center=(WIDTH // 2, 310))
    restart_rect = restart_text.get_rect(center=(WIDTH // 2, 370))

    screen.blit(title, title_rect)
    screen.blit(reason_text, reason_rect)
    screen.blit(score_text, score_rect)
    screen.blit(level_text, level_rect)
    screen.blit(restart_text, restart_rect)

    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_r:
                    reset_game()
                    return True
        clock.tick(60)
    return False


def draw_transition_screen():
    """Draw a 'LEVEL X' overlay during level transitions."""
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))

    level_names = {
        1: "TREASURE HUNTER",
        2: "NEON CITY",
        3: "INFERNO",
    }
    name = level_names.get(game_level, "")

    heading = font_large.render(f"⚔ LEVEL {game_level} ⚔", True, GOLD)
    subtitle = font_medium.render(name, True, ORANGE)

    heading_rect = heading.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))
    subtitle_rect = subtitle.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20))

    screen.blit(heading, heading_rect)
    screen.blit(subtitle, subtitle_rect)

    # Progress toward next level
    if game_level == 1:
        needed = LEVEL_2_AT - treasures_collected
        if needed < 0: needed = 0
        prog = font_tiny.render(f"Collect {needed} more treasure{'s' if needed != 1 else ''} to advance!", True, YELLOW)
        prog_rect = prog.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60))
        screen.blit(prog, prog_rect)
    elif game_level == 2:
        needed = LEVEL_3_AT - treasures_collected
        if needed < 0: needed = 0
        prog = font_tiny.render(f"Collect {needed} more treasure{'s' if needed != 1 else ''} to advance!", True, YELLOW)
        prog_rect = prog.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60))
        screen.blit(prog, prog_rect)
    else:
        needed = LEVEL_3_WIN - treasures_collected
        if needed < 0: needed = 0
        prog = font_tiny.render(f"Collect {needed} more treasure{'s' if needed != 1 else ''} to win!", True, YELLOW)
        prog_rect = prog.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60))
        screen.blit(prog, prog_rect)


def draw_pause_screen():
    """Draw a PAUSED overlay."""
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(160)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))

    pause_text = font_large.render("⏸ PAUSED", True, WHITE)
    resume_text = font_small.render("Press P or SPACE to Resume", True, YELLOW)

    pause_rect = pause_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
    resume_rect = resume_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30))

    screen.blit(pause_text, pause_rect)
    screen.blit(resume_text, resume_rect)


def lose_life():
    global lives, invincible, invincible_timer
    lives -= 1
    invincible = True
    invincible_timer = INVINCIBLE_FRAMES
    return lives <= 0  # True if game over


def format_time(ms):
    """Format milliseconds as MM:SS."""
    total_seconds = ms // 1000
    minutes = total_seconds // 60
    seconds = total_seconds % 60
    return f"{minutes:02d}:{seconds:02d}"


# ── MAIN GAME LOOP ──────────────────────────────────────────────

running = True
reset_game()  # initial setup

while running:
    clock.tick(60)

    # ── EVENT HANDLING ──
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            # Pause / Resume — works even during gameplay or transition
            if event.key == pygame.K_p:
                if not paused:
                    paused = True
                    pause_start_time = pygame.time.get_ticks()
                else:
                    # Resume
                    total_paused_time += pygame.time.get_ticks() - pause_start_time
                    paused = False
                    pause_start_time = 0

            # Space to resume when paused
            if event.key == pygame.K_SPACE and paused:
                total_paused_time += pygame.time.get_ticks() - pause_start_time
                paused = False
                pause_start_time = 0

    keys = pygame.key.get_pressed()

    # ── CALCULATE ELAPSED TIME ──
    now = pygame.time.get_ticks()
    effective_elapsed = now - game_start_time - total_paused_time
    time_remaining = max(0, TIME_LIMIT_MS - effective_elapsed)

    # ── TIME'S UP CHECK ──
    if time_remaining <= 0 and not paused and not level_transition:
        if not game_over_screen(score, "Time's up! You ran out of time"):
            running = False
        continue

    # ── SKIP GAME LOGIC WHEN PAUSED ──
    if paused:
        # Still draw everything but skip updates
        screen.blit(current_bg, (0, 0))
        draw_dungeon()
        pygame.draw.line(screen, (0, 35, 0), (0, DUNGEON_HEIGHT + 3), (WIDTH, DUNGEON_HEIGHT + 3), 5)
        pygame.draw.line(screen, (0, 80, 0), (0, DUNGEON_HEIGHT + 1), (WIDTH, DUNGEON_HEIGHT + 1), 2)

        # Draw game elements (static)
        if not invincible or (invincible and (invincible_timer // 6) % 2 == 0):
            screen.blit(player_img, player)
        for e in enemies:
            screen.blit(enemy_img, e['rect'])
        for bullet in enemy_bullets:
            pygame.draw.rect(screen, ORANGE, bullet)
            pygame.draw.rect(screen, YELLOW, (bullet.x + 3, bullet.y, BULLET_W - 6, BULLET_H))
        bob = math.sin(pygame.time.get_ticks() * 0.004) * 3
        coin_bob = coin.copy()
        coin_bob.y += bob
        screen.blit(coin_img, coin_bob)
        for t in treasures:
            draw_treasure(t)
        for k in powerup_keys:
            draw_key(k)
        draw_particles()

        # HUD
        score_surf = font_medium.render(f"Treasures: {score}", True, WHITE)
        screen.blit(score_surf, (12, DUNGEON_HEIGHT + 45))
        draw_hearts()

        # Timer
        timer_color = RED if time_remaining < 60000 else YELLOW
        timer_surf = font_medium.render(f"⏱ {format_time(time_remaining)}", True, timer_color)
        screen.blit(timer_surf, (WIDTH - 150, DUNGEON_HEIGHT + 12))

        # Border
        pygame.draw.rect(screen, (30, 30, 30), (0, PLAY_TOP, WIDTH, HEIGHT - PLAY_TOP), 4)
        pygame.draw.rect(screen, (80, 80, 80), (2, PLAY_TOP + 2, WIDTH - 4, HEIGHT - PLAY_TOP - 4), 1)

        draw_pause_screen()
        pygame.display.flip()
        continue

    # ── LEVEL TRANSITION ──
    if level_transition:
        level_transition_timer -= 1
        if level_transition_timer <= 0:
            level_transition = False

        # Draw everything during transition
        screen.blit(current_bg, (0, 0))
        draw_dungeon()
        pygame.draw.line(screen, (0, 35, 0), (0, DUNGEON_HEIGHT + 3), (WIDTH, DUNGEON_HEIGHT + 3), 5)
        pygame.draw.line(screen, (0, 80, 0), (0, DUNGEON_HEIGHT + 1), (WIDTH, DUNGEON_HEIGHT + 1), 2)

        # Static game elements
        screen.blit(player_img, player)
        for e in enemies:
            screen.blit(enemy_img, e['rect'])

        # Coin
        bob = math.sin(pygame.time.get_ticks() * 0.004) * 3
        coin_bob = coin.copy()
        coin_bob.y += bob
        screen.blit(coin_img, coin_bob)

        for t in treasures:
            draw_treasure(t)
        for k in powerup_keys:
            draw_key(k)
        draw_particles()

        # HUD
        score_surf = font_medium.render(f"Treasures: {score}", True, WHITE)
        screen.blit(score_surf, (12, DUNGEON_HEIGHT + 45))
        draw_hearts()
        timer_color = RED if time_remaining < 60000 else YELLOW
        timer_surf = font_medium.render(f"⏱ {format_time(time_remaining)}", True, timer_color)
        screen.blit(timer_surf, (WIDTH - 150, DUNGEON_HEIGHT + 12))

        pygame.draw.rect(screen, (30, 30, 30), (0, PLAY_TOP, WIDTH, HEIGHT - PLAY_TOP), 4)
        pygame.draw.rect(screen, (80, 80, 80), (2, PLAY_TOP + 2, WIDTH - 4, HEIGHT - PLAY_TOP - 4), 1)

        draw_transition_screen()
        pygame.display.flip()
        continue

    # ── PLAYER MOVEMENT ──
    dx = dy = 0
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        dx = -player_speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        dx = player_speed
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        dy = -player_speed
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        dy = player_speed

    if dx != 0 and dy != 0:
        dx *= 0.7071
        dy *= 0.7071

    player.x += dx
    player.y += dy
    player.x = clamp(player.x, PLAY_LEFT, PLAY_RIGHT - player.width)
    player.y = clamp(player.y, PLAY_TOP + 5, PLAY_BOTTOM - player.height)

    # ── INVINCIBILITY ──
    if invincible:
        invincible_timer -= 1
        if invincible_timer <= 0:
            invincible = False

    # ── ENEMY MOVEMENT ──
    for e in enemies:
        e['y_float'] += e['speed'] * e['direction']
        # Track y as float and only assign to rect after clamping,
        # so integer truncation doesn't cause boundary oscillation.
        if e['y_float'] < PLAY_TOP:
            e['y_float'] = PLAY_TOP
            e['direction'] = 1
        elif e['y_float'] + e['rect'].height > PLAY_BOTTOM:
            e['y_float'] = PLAY_BOTTOM - e['rect'].height
            e['direction'] = -1
        e['rect'].y = int(e['y_float'])

    # ── ENEMY SHOOTING ──
    for e in enemies:
        e['shoot_cooldown'] -= 1
        if e['shoot_cooldown'] <= 0:
            bullet = pygame.Rect(e['rect'].left, e['rect'].centery - BULLET_H // 2,
                                 BULLET_W, BULLET_H)
            enemy_bullets.append(bullet)
            e['shoot_cooldown'] = shoot_delay + random.randint(-10, 10)

    # Move bullets
    for bullet in enemy_bullets[:]:
        bullet.x -= bullet_speed
        if bullet.right < 0:
            enemy_bullets.remove(bullet)

    # ── BULLET VS PLAYER COLLISION → LOSE A LIFE ──
    bullet_hit = False
    for bullet in enemy_bullets[:]:
        if player.colliderect(bullet) and not invincible:
            enemy_bullets.remove(bullet)
            spawn_particles(player.centerx, player.centery, (255, 100, 0))
            bullet_hit = True
            if lose_life():
                if not game_over_screen(score, "Hit by shooting blazer"):
                    running = False
                bullet_hit = True
            break

    if bullet_hit:
        continue

    # ── COIN COLLISION ──
    if player.colliderect(coin):
        coin_sound.play()
        spawn_particles(coin.centerx, coin.centery, (255, 255, 0))
        score += 1
        treasures_collected += 1
        coin.x = random.randint(60, 740)
        coin.y = random.randint(PLAY_TOP + 30, PLAY_BOTTOM - 40)

        # ── LEVEL PROGRESSION CHECK ──
        if game_level == 1 and treasures_collected >= LEVEL_2_AT:
            start_level_transition(2)
            continue
        elif game_level == 2 and treasures_collected >= LEVEL_3_AT:
            start_level_transition(3)
            continue
        elif game_level == 3 and treasures_collected >= LEVEL_3_WIN:
            if not game_over_screen(score, "You collected all treasures! YOU WIN!"):
                running = False
            continue

    # ── TREASURE CHEST SPAWNING ──
    treasure_spawn_timer += 1
    if treasure_spawn_timer >= TREASURE_SPAWN_DELAY and len(treasures) < MAX_TREASURES:
        spawn_treasure()
        treasure_spawn_timer = 0

    # ── TREASURE CHEST LOGIC ──
    for t in treasures[:]:
        t['life'] -= 1
        if t['life'] <= 0:
            treasures.remove(t)
            continue
        if player.colliderect(t['rect']):
            coin_sound.play()
            spawn_particles(t['rect'].centerx, t['rect'].centery, (255, 215, 0), 14)
            score += 3
            treasures_collected += 1
            treasures.remove(t)

            # ── LEVEL PROGRESSION CHECK ──
            if game_level == 1 and treasures_collected >= LEVEL_2_AT:
                start_level_transition(2)
                continue
            elif game_level == 2 and treasures_collected >= LEVEL_3_AT:
                start_level_transition(3)
                continue
            elif game_level == 3 and treasures_collected >= LEVEL_3_WIN:
                if not game_over_screen(score, "You collected all treasures! YOU WIN!"):
                    running = False
                continue

    # ── KEY SPAWNING ──
    if not key_on_screen:
        key_spawn_timer += 1
        if key_spawn_timer >= KEY_SPAWN_DELAY:
            spawn_key()
            key_on_screen = True
            key_spawn_timer = 0

    # ── KEY LOGIC ──
    for k in powerup_keys[:]:
        k['life'] -= 1
        if k['life'] <= 0:
            powerup_keys.remove(k)
            key_on_screen = False
            continue
        if player.colliderect(k['rect']):
            coin_sound.play()
            spawn_particles(k['rect'].centerx, k['rect'].centery, (0, 255, 128), 10)
            lives = min(lives + 1, max_lives)
            treasures_collected += 1
            powerup_keys.remove(k)
            key_on_screen = False

            # ── LEVEL PROGRESSION CHECK ──
            if game_level == 1 and treasures_collected >= LEVEL_2_AT:
                start_level_transition(2)
                continue
            elif game_level == 2 and treasures_collected >= LEVEL_3_AT:
                start_level_transition(3)
                continue
            elif game_level == 3 and treasures_collected >= LEVEL_3_WIN:
                if not game_over_screen(score, "You collected all treasures! YOU WIN!"):
                    running = False
                continue

    # ── UPDATE PARTICLES ──
    update_particles()

    # ── ENEMY COLLISION (after all other updates) ──
    enemy_collided = False
    for e in enemies:
        if player.colliderect(e['rect']):
            if not game_over_screen(score, "Bumped into an Enemy Lair"):
                running = False
            enemy_collided = True
            break

    if enemy_collided:
        continue

    # ── DRAW EVERYTHING ──
    screen.blit(current_bg, (0, 0))
    draw_dungeon()

    # Divider
    pygame.draw.line(screen, (0, 35, 0), (0, DUNGEON_HEIGHT + 3), (WIDTH, DUNGEON_HEIGHT + 3), 5)
    pygame.draw.line(screen, (0, 80, 0), (0, DUNGEON_HEIGHT + 1), (WIDTH, DUNGEON_HEIGHT + 1), 2)

    # Player (flashes when invincible)
    if not invincible or (invincible and (invincible_timer // 6) % 2 == 0):
        screen.blit(player_img, player)
    else:
        ghost = player_img.copy()
        ghost.set_alpha(80)
        screen.blit(ghost, player)

    # Enemies
    for e in enemies:
        screen.blit(enemy_img, e['rect'])

    # Bullets
    for bullet in enemy_bullets:
        pygame.draw.rect(screen, ORANGE, bullet)
        pygame.draw.rect(screen, YELLOW, (bullet.x + 3, bullet.y, BULLET_W - 6, BULLET_H))
        glow_rect = bullet.inflate(6, 6)
        pygame.draw.rect(screen, (255, 140, 0, 60), glow_rect, 1)

    # Coin with bob
    bob = math.sin(pygame.time.get_ticks() * 0.004) * 3
    coin_bob = coin.copy()
    coin_bob.y += bob
    screen.blit(coin_img, coin_bob)

    # Treasure chests
    for t in treasures:
        draw_treasure(t)

    # Keys
    for k in powerup_keys:
        draw_key(k)

    # Particles
    draw_particles()

    # ── HUD ──
    # Score
    score_surf = font_medium.render(f"Treasures: {score}", True, WHITE)
    screen.blit(score_surf, (12, DUNGEON_HEIGHT + 45))

    # Hearts
    draw_hearts()

    # Timer
    timer_color = RED if time_remaining < 60000 else YELLOW
    timer_surf = font_medium.render(f"⏱ {format_time(time_remaining)}", True, timer_color)
    screen.blit(timer_surf, (WIDTH - 150, DUNGEON_HEIGHT + 12))

    # Treasures to next level hint
    if game_level == 1:
        next_lvl = LEVEL_2_AT - treasures_collected
    elif game_level == 2:
        next_lvl = LEVEL_3_AT - treasures_collected
    else:
        next_lvl = LEVEL_3_WIN - treasures_collected

    if next_lvl is not None and next_lvl > 0:
        hint = font_tiny.render(f"{next_lvl} treasures to next level", True, (180, 180, 180))
        screen.blit(hint, (12, DUNGEON_HEIGHT + 72))
    elif game_level == 3 and treasures_collected >= LEVEL_3_WIN:
        win_hint = font_tiny.render("You have all treasures!", True, GOLD)
        screen.blit(win_hint, (12, DUNGEON_HEIGHT + 72))

    # Pause hint
    pause_hint = font_tiny.render("Press P to Pause", True, (120, 120, 120))
    screen.blit(pause_hint, (WIDTH - 140, DUNGEON_HEIGHT + 75))

    # Play area border
    pygame.draw.rect(screen, (30, 30, 30), (0, PLAY_TOP, WIDTH, HEIGHT - PLAY_TOP), 4)
    pygame.draw.rect(screen, (80, 80, 80), (2, PLAY_TOP + 2, WIDTH - 4, HEIGHT - PLAY_TOP - 4), 1)

    pygame.display.flip()

pygame.quit()
sys.exit()
