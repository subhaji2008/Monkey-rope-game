import pygame
import random
import math
import sys

# Initialize pygame
pygame.init()

# Screen setup
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🐒 Monkey Rope Adventure")

# Colors
WHITE = (255, 255, 255)
GREEN = (34, 139, 34)
BROWN = (139, 69, 19)
BLUE = (70, 130, 180)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)

# Clock & Font
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 28)

# Game Variables
gravity = 0.8
jump_strength = 16
rope_length = 150
swing_speed = 0.05
monkey_speed = 7
ground_height = HEIGHT - 60

# Monkey
monkey_width, monkey_height = 50, 60
monkey_x = 100
monkey_y = ground_height - monkey_height
monkey_vel_y = 0
on_ground = True
on_rope = False
rope_angle = 0
rope_anchor = (WIDTH // 2, 200)
score = 0
game_over = False

# Platforms
platforms = [
    pygame.Rect(0, ground_height, WIDTH, 60),
    pygame.Rect(250, HEIGHT - 200, 150, 20),
    pygame.Rect(600, HEIGHT - 300, 150, 20),
]

# Bananas (collectibles)
bananas = []
for _ in range(5):
    x = random.randint(200, WIDTH - 100)
    y = random.randint(200, HEIGHT - 150)
    bananas.append(pygame.Rect(x, y, 20, 20))

# Monkey rect
monkey_rect = pygame.Rect(monkey_x, monkey_y, monkey_width, monkey_height)

def reset_game():
    global monkey_x, monkey_y, monkey_vel_y, on_ground, on_rope, score, game_over, bananas
    monkey_x = 100
    monkey_y = ground_height - monkey_height
    monkey_vel_y = 0
    on_ground = True
    on_rope = False
    score = 0
    game_over = False
    bananas.clear()
    for _ in range(5):
        x = random.randint(200, WIDTH - 100)
        y = random.randint(200, HEIGHT - 150)
        bananas.append(pygame.Rect(x, y, 20, 20))

def draw_scene():
    screen.fill(BLUE)
    pygame.draw.rect(screen, GREEN, (0, ground_height, WIDTH, 60))

    # Platforms
    for p in platforms:
        pygame.draw.rect(screen, BROWN, p)

    # Rope (if swinging)
    if on_rope:
        rope_end_x = rope_anchor[0] + math.sin(rope_angle) * rope_length
        rope_end_y = rope_anchor[1] + math.cos(rope_angle) * rope_length
        pygame.draw.line(screen, BLACK, rope_anchor, (rope_end_x, rope_end_y), 3)
        pygame.draw.circle(screen, YELLOW, (int(rope_end_x), int(rope_end_y)), 25)
    else:
        pygame.draw.circle(screen, YELLOW, (int(monkey_rect.centerx), int(monkey_rect.centery)), 25)

    # Bananas
    for b in bananas:
        pygame.draw.rect(screen, YELLOW, b)

    # Score
    text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(text, (20, 20))

    if game_over:
        game_text = font.render("GAME OVER! Press R to Restart", True, (255, 0, 0))
        screen.blit(game_text, (WIDTH // 2 - 250, HEIGHT // 2))

def handle_movement(keys):
    global monkey_x, monkey_y, monkey_vel_y, on_ground, on_rope, rope_angle

    if on_rope:
        if keys[pygame.K_LEFT]:
            rope_angle -= swing_speed
        if keys[pygame.K_RIGHT]:
            rope_angle += swing_speed
        if keys[pygame.K_SPACE]:
            release_from_rope()
    else:
        if keys[pygame.K_LEFT]:
            monkey_x -= monkey_speed
        if keys[pygame.K_RIGHT]:
            monkey_x += monkey_speed
        if keys[pygame.K_UP] and on_ground:
            monkey_vel_y = -jump_strength
            on_ground = False

def apply_gravity():
    global monkey_y, monkey_vel_y, on_ground
    if not on_ground and not on_rope:
        monkey_vel_y += gravity
        monkey_y += monkey_vel_y
        if monkey_y >= ground_height - monkey_height:
            monkey_y = ground_height - monkey_height
            monkey_vel_y = 0
            on_ground = True

def check_platform_collision():
    global monkey_y, monkey_vel_y, on_ground
    monkey_rect.x = monkey_x
    monkey_rect.y = monkey_y
    on_ground = False
    for p in platforms:
        if monkey_rect.colliderect(p):
            if monkey_vel_y > 0:
                monkey_y = p.top - monkey_height
                monkey_vel_y = 0
                on_ground = True

def handle_rope_swing():
    global monkey_x, monkey_y
    rope_end_x = rope_anchor[0] + math.sin(rope_angle) * rope_length
    rope_end_y = rope_anchor[1] + math.cos(rope_angle) * rope_length
    monkey_x = rope_end_x - monkey_width // 2
    monkey_y = rope_end_y - monkey_height // 2

def grab_rope():
    global on_rope
    monkey_center = (monkey_rect.centerx, monkey_rect.centery)
    dist = math.dist(monkey_center, rope_anchor)
    if dist < rope_length + 30:
        on_rope = True

def release_from_rope():
    global on_rope, monkey_vel_y
    on_rope = False
    monkey_vel_y = -jump_strength / 2

def collect_bananas():
    global score
    for b in bananas[:]:
        if monkey_rect.colliderect(b):
            bananas.remove(b)
            score += 1

def main():
    global game_over
    running = True
    while running:
        clock.tick(60)
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and game_over:
                    reset_game()
                if event.key == pygame.K_h:
                    grab_rope()

        if not game_over:
            handle_movement(keys)
            apply_gravity()
            check_platform_collision()

            if on_rope:
                handle_rope_swing()

            collect_bananas()

            # End game condition
            if score >= 10:
                game_over = True

        draw_scene()
        pygame.display.flip()

main()

