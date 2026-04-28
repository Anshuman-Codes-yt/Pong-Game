import pygame
import sys
import math
import json
import os

# Initialize Pygame
pygame.init()

# --- CONSTANTS ---
WIDTH, HEIGHT = 800, 600
FPS = 60

# Colors (Modern Dark Theme)
BG_COLOR = (30, 30, 36)
PADDLE_COLOR = (0, 255, 127) # Neon Green
BALL_COLOR = (255, 100, 100) # Soft Red
TEXT_COLOR = (240, 240, 240)
UI_ACCENT = (70, 70, 80)

# Game Settings
PADDLE_WIDTH, PADDLE_HEIGHT = 15, 100
BALL_RADIUS = 10
MAX_BOUNCE_ANGLE = math.pi / 3  # 60 degrees max bounce angle

# --- SETUP ---
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Physics Pong - Survival")
clock = pygame.time.Clock()
font_large = pygame.font.SysFont("Segoe UI", 48, bold=True)
font_medium = pygame.font.SysFont("Segoe UI", 32)
font_small = pygame.font.SysFont("Segoe UI", 24)

# --- HIGH SCORE SYSTEM ---
SCORE_FILE = "pong_highscores.json"

def load_high_scores():
    if os.path.exists(SCORE_FILE):
        with open(SCORE_FILE, "r") as f:
            return json.load(f)
    return {"1": 0, "2": 0, "3": 0}

def save_high_scores(scores):
    with open(SCORE_FILE, "w") as f:
        json.dump(scores, f)

high_scores = load_high_scores()

# --- CLASSES ---
class Paddle:
    def __init__(self):
        self.rect = pygame.Rect(30, HEIGHT//2 - PADDLE_HEIGHT//2, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.speed = 8

    def move(self, up, down):
        if up and self.rect.top > 0:
            self.rect.y -= self.speed
        if down and self.rect.bottom < HEIGHT:
            self.rect.y += self.speed

    def draw(self):
        pygame.draw.rect(screen, PADDLE_COLOR, self.rect, border_radius=5)

class Ball:
    def __init__(self, speed_multiplier):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.base_speed = 5 + (speed_multiplier * 3) # Lvl 1: 8, Lvl 2: 11, Lvl 3: 14
        self.speed = self.base_speed
        self.radius = BALL_RADIUS
        
        # Start moving right with a slight random angle
        angle = math.radians(pygame.math.Vector2().angle_to((1, 0))) 
        self.vx = self.speed * math.cos(0)
        self.vy = self.speed * math.sin(0)
        self.rect = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (int(self.x), int(self.y))

        # Bounce off top and bottom
        if self.rect.top <= 0:
            self.y = self.radius
            self.vy *= -1
        elif self.rect.bottom >= HEIGHT:
            self.y = HEIGHT - self.radius
            self.vy *= -1

        # Bounce off right wall (Survival mechanic)
        if self.rect.right >= WIDTH:
            self.x = WIDTH - self.radius
            self.vx *= -1

    def draw(self):
        pygame.draw.circle(screen, BALL_COLOR, (int(self.x), int(self.y)), self.radius)

# --- HELPER FUNCTIONS ---
def draw_text(text, font, color, x, y, center=False, top_right=False):
    surface = font.render(text, True, color)
    rect = surface.get_rect()
    if center:
        rect.center = (x, y)
    elif top_right:
        rect.topright = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(surface, rect)

# --- GAME STATES ---
def menu():
    while True:
        screen.fill(BG_COLOR)
        draw_text("SURVIVAL PONG", font_large, PADDLE_COLOR, WIDTH//2, HEIGHT//3, center=True)
        draw_text("Select Level:", font_medium, TEXT_COLOR, WIDTH//2, HEIGHT//2, center=True)
        
        # Draw levels and high scores
        draw_text(f"Press 1: Slow (High: {high_scores['1']})", font_small, TEXT_COLOR, WIDTH//2, HEIGHT//2 + 40, center=True)
        draw_text(f"Press 2: Medium (High: {high_scores['2']})", font_small, TEXT_COLOR, WIDTH//2, HEIGHT//2 + 80, center=True)
        draw_text(f"Press 3: Fast (High: {high_scores['3']})", font_small, TEXT_COLOR, WIDTH//2, HEIGHT//2 + 120, center=True)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: return 1
                if event.key == pygame.K_2: return 2
                if event.key == pygame.K_3: return 3

def game_loop(level):
    paddle = Paddle()
    ball = Ball(level)
    score = 0
    running = True
    level_key = str(level)

    while running:
        screen.fill(BG_COLOR)

        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return # Back to menu

        # Input
        keys = pygame.key.get_pressed()
        paddle.move(keys[pygame.K_UP] or keys[pygame.K_w], keys[pygame.K_DOWN] or keys[pygame.K_s])

        # Physics & Updates
        ball.update()

        # Paddle Collision (Realistic Physics)
        if ball.rect.colliderect(paddle.rect) and ball.vx < 0:
            # Prevent getting stuck in paddle
            ball.x = paddle.rect.right + ball.radius
            
            # Calculate where the ball hit the paddle
            relative_intersect_y = (paddle.rect.y + (PADDLE_HEIGHT / 2)) - ball.y
            normalized_intersect = relative_intersect_y / (PADDLE_HEIGHT / 2)
            
            # Calculate new bounce angle
            bounce_angle = normalized_intersect * MAX_BOUNCE_ANGLE
            
            # Apply new velocities based on angle
            ball.vx = ball.speed * math.cos(bounce_angle)
            ball.vy = ball.speed * -math.sin(bounce_angle)
            
            # Increase speed slightly to make it progressively harder
            ball.speed += 0.2
            score += 1

        # Check Game Over (Ball passes left side)
        if ball.rect.left < 0:
            if score > high_scores[level_key]:
                high_scores[level_key] = score
                save_high_scores(high_scores)
            running = False # End game loop

        # Draw UI
        pygame.draw.line(screen, UI_ACCENT, (WIDTH//2, 0), (WIDTH//2, HEIGHT), 2) # Center line
        
        # Draw Score on Top Right
        score_text = f"Score: {score} | High: {max(score, high_scores[level_key])}"
        draw_text(score_text, font_medium, TEXT_COLOR, WIDTH - 20, 20, top_right=True)
        draw_text(f"Level {level}", font_small, UI_ACCENT, 20, 20)

        # Draw Entities
        paddle.draw()
        ball.draw()

        pygame.display.flip()
        clock.tick(FPS)

def game_over_screen():
    screen.fill(BG_COLOR)
    draw_text("GAME OVER", font_large, BALL_COLOR, WIDTH//2, HEIGHT//2 - 20, center=True)
    draw_text("Press SPACE to return to Menu", font_small, TEXT_COLOR, WIDTH//2, HEIGHT//2 + 30, center=True)
    pygame.display.flip()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                waiting = False

# --- MAIN ENGINE ---
while True:
    selected_level = menu()
    game_loop(selected_level)
    game_over_screen()