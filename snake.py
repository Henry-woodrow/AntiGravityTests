import pygame
import random
import sys

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Colors (Neon Palette)
BLACK = (10, 10, 16)  # Very dark blue-black
NEON_GREEN = (57, 255, 20)
DARK_GREEN = (0, 100, 0)
WHITE = (220, 255, 220)
RED = (255, 50, 50)

# Game States
STATE_MENU = 0
STATE_PLAYING = 1
STATE_GAMEOVER = 2

class SnakeGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("NEON SNAKE // TERMINAL UPLINK")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.SysFont("monospace", 60, bold=True)
        self.font_small = pygame.font.SysFont("monospace", 24)
        
        self.state = STATE_MENU
        self.reset_game()
        
        # CRT Scanline surface
        self.scanlines = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.scanlines.set_colorkey((0,0,0))
        self.scanlines.set_alpha(30)
        for y in range(0, SCREEN_HEIGHT, 4):
            pygame.draw.line(self.scanlines, (255, 255, 255), (0, y), (SCREEN_WIDTH, y))

    def reset_game(self):
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.food = self.spawn_food()
        self.score = 0
        self.speed = 10
        self.dash_active = False

    def spawn_food(self):
        while True:
            pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if pos not in self.snake:
                return pos

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if self.state == STATE_MENU:
                    if event.key == pygame.K_RETURN:
                        self.state = STATE_PLAYING
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()
                
                elif self.state == STATE_PLAYING:
                    if event.key == pygame.K_UP and self.direction != (0, 1):
                        self.next_direction = (0, -1)
                    elif event.key == pygame.K_DOWN and self.direction != (0, -1):
                        self.next_direction = (0, 1)
                    elif event.key == pygame.K_LEFT and self.direction != (1, 0):
                        self.next_direction = (-1, 0)
                    elif event.key == pygame.K_RIGHT and self.direction != (-1, 0):
                        self.next_direction = (1, 0)
                    elif event.key == pygame.K_SPACE:
                        self.dash_active = True
                
                elif self.state == STATE_GAMEOVER:
                    if event.key == pygame.K_RETURN:
                        self.state = STATE_PLAYING
                        self.reset_game()
                    elif event.key == pygame.K_m:
                        self.state = STATE_MENU

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_SPACE:
                    self.dash_active = False

    def update(self):
        if self.state != STATE_PLAYING:
            return

        self.direction = self.next_direction
        
        # Move head
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = ((head_x + dx) % GRID_WIDTH, (head_y + dy) % GRID_HEIGHT)
        
        # Check collision with self
        if new_head in self.snake:
            self.state = STATE_GAMEOVER
            return

        self.snake.insert(0, new_head)
        
        # Check food
        if new_head == self.food:
            self.score += 10
            self.speed = min(25, 10 + (self.score // 50))
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def draw_glow_rect(self, surface, color, rect, glow_size=5):
        # Simple glow effect by drawing multiple rects with decreasing alpha
        # Main rect
        pygame.draw.rect(surface, color, rect)
        # Glow
        # Note: Real-time gaussian blur is expensive, so we fake it with a larger transparent rect
        # For performance in this simple loop, we'll just draw the main crisp shape
        # and maybe a 1px border
        pygame.draw.rect(surface, (200, 255, 200), rect, 1)

    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw Grid (faint)
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, (0, 30, 0), (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, (0, 30, 0), (0, y), (SCREEN_WIDTH, y))

        if self.state == STATE_MENU:
            self.draw_text_centered("NEON SNAKE", -50, self.font_large, NEON_GREEN)
            self.draw_text_centered("PRESS ENTER TO START", 20, self.font_small, WHITE)
            self.draw_text_centered("PRESS Q TO QUIT", 60, self.font_small, WHITE)
            
        elif self.state == STATE_PLAYING:
            # Draw Food
            fx, fy = self.food
            food_rect = (fx * GRID_SIZE, fy * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(self.screen, RED, food_rect)
            pygame.draw.rect(self.screen, WHITE, food_rect, 2)
            
            # Draw Snake
            for i, (sx, sy) in enumerate(self.snake):
                rect = (sx * GRID_SIZE, sy * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                color = NEON_GREEN if i == 0 else DARK_GREEN
                if i == 0:
                    pygame.draw.rect(self.screen, WHITE, rect) # Bright head
                else:
                    pygame.draw.rect(self.screen, color, rect)
                    pygame.draw.rect(self.screen, NEON_GREEN, rect, 1) # Outline

            # Draw Score
            score_surf = self.font_small.render(f"SCORE: {self.score}", True, NEON_GREEN)
            self.screen.blit(score_surf, (10, 10))
            
        elif self.state == STATE_GAMEOVER:
            self.draw_text_centered("SYSTEM FAILURE", -50, self.font_large, RED)
            self.draw_text_centered(f"FINAL SCORE: {self.score}", 10, self.font_small, WHITE)
            self.draw_text_centered("PRESS ENTER TO REBOOT", 60, self.font_small, NEON_GREEN)
            self.draw_text_centered("PRESS M FOR MENU", 90, self.font_small, WHITE)

        # Apply CRT Scanlines
        self.screen.blit(self.scanlines, (0,0))
        
        pygame.display.flip()

    def draw_text_centered(self, text, y_offset, font, color):
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + y_offset))
        self.screen.blit(surf, rect)

    def run(self):
        while True:
            self.handle_input()
            self.update()
            self.draw()
            
            current_speed = self.speed * 2 if self.dash_active else self.speed
            self.clock.tick(current_speed)

if __name__ == "__main__":
    game = SnakeGame()
    game.run()
