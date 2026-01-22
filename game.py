"""
Endless Runner Game - Game Logic
Integrates with gesture detection from main.py
"""

import pygame
import random
import math

# Game constants
GAME_WIDTH = 800
GAME_HEIGHT = 600
NUM_LANES = 2
LANE_WIDTH = GAME_WIDTH // NUM_LANES
LANE_CENTERS = [LANE_WIDTH // 2, LANE_WIDTH + LANE_WIDTH // 2]

# Enhanced color palette
BLACK = (0, 0, 0)
DARK_GRAY = (40, 40, 40)
LIGHT_GRAY = (200, 200, 200)
WHITE = (255, 255, 255)
BRIGHT_BLUE = (50, 150, 255)
DARK_BLUE = (30, 100, 200)
BRIGHT_RED = (255, 80, 80)
DARK_RED = (200, 20, 20)
BRIGHT_ORANGE = (255, 140, 0)
DARK_ORANGE = (200, 100, 0)
YELLOW = (255, 255, 100)
GOLD = (255, 215, 0)
GREEN = (50, 255, 100)
ROAD_COLOR = (30, 30, 40)
LANE_MARKER = (200, 200, 200)

class Player:
    def __init__(self, lane=0):
        self.lane = lane  # 0 or 1
        self.x = LANE_CENTERS[lane]
        self.y = GAME_HEIGHT - 120
        self.width = 50
        self.height = 70
        self.jump_speed = 0
        self.is_jumping = False
        self.is_rolling = False
        self.roll_duration = 0
        self.roll_max_duration = 40  # frames
        self.ground_y = self.y
        self.jump_peak = 120  # pixels above ground
        self.animation_frame = 0
        
    def update(self):
        # Smooth lane transition
        target_x = LANE_CENTERS[self.lane]
        if abs(self.x - target_x) > 2:
            self.x += (target_x - self.x) * 0.25
        
        # Jump physics
        if self.is_jumping:
            self.y -= self.jump_speed
            self.jump_speed -= 0.9  # gravity
            if self.y >= self.ground_y:
                self.y = self.ground_y
                self.is_jumping = False
                self.jump_speed = 0
        
        # Roll animation
        if self.is_rolling:
            self.roll_duration += 1
            if self.roll_duration >= self.roll_max_duration:
                self.is_rolling = False
                self.roll_duration = 0
        
        self.animation_frame += 1
    
    def move_left(self):
        if self.lane > 0:
            self.lane -= 1
    
    def move_right(self):
        if self.lane < NUM_LANES - 1:
            self.lane += 1
    
    def jump(self):
        if not self.is_jumping and not self.is_rolling:
            self.is_jumping = True
            self.jump_speed = 14
    
    def roll(self):
        if not self.is_jumping and not self.is_rolling:
            self.is_rolling = True
            self.roll_duration = 0
    
    def get_rect(self):
        # Get collision rect - accounts for jump/roll states
        if self.is_rolling:
            # When rolling, player is lower and shorter
            height = self.height // 2
            y_pos = self.ground_y - height // 2
        elif self.is_jumping:
            # When jumping, player is higher
            height = self.height
            y_pos = self.y
        else:
            # Normal state
            height = self.height
            y_pos = self.y
        
        return pygame.Rect(self.x - self.width // 2, y_pos, self.width, height)
    
    def can_avoid_obstacle(self, obstacle):
        """Check if player can avoid obstacle based on jump/roll state and position"""
        obstacle_rect = obstacle.get_rect()
        player_rect = self.get_rect()
        
        if obstacle.type == "barrier":
            # Barrier: can jump over if jumping AND player's bottom is above obstacle's top
            if self.is_jumping:
                # Player's bottom edge
                player_bottom = player_rect.bottom
                # Obstacle's top edge
                obstacle_top = obstacle_rect.top
                # Player must be above the obstacle
                return player_bottom < obstacle_top
            return False
        elif obstacle.type == "low":
            # Low obstacle: can roll under if rolling AND player's top is below obstacle's top
            if self.is_rolling:
                # Player's top edge
                player_top = player_rect.top
                # Obstacle's top edge (low obstacles are near the ground)
                obstacle_top = obstacle_rect.top
                # Player must be low enough (top below or at obstacle top)
                return player_top >= obstacle_top - 10  # Small tolerance
            return False
        return False
    
    def draw(self, screen):
        # Draw shadow
        shadow_y = self.ground_y + 5
        shadow_alpha = max(50, 200 - abs(self.y - self.ground_y) * 2)
        shadow_surf = pygame.Surface((self.width + 10, 15), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, shadow_alpha), shadow_surf.get_rect())
        screen.blit(shadow_surf, (self.x - self.width // 2 - 5, shadow_y))
        
        # Draw player body
        if self.is_rolling:
            # Draw as rolling ellipse
            roll_height = self.height // 2
            roll_rect = pygame.Rect(self.x - self.width // 2, 
                                   self.ground_y - roll_height // 2,
                                   self.width, roll_height)
            # Gradient effect
            pygame.draw.ellipse(screen, BRIGHT_BLUE, roll_rect)
            pygame.draw.ellipse(screen, DARK_BLUE, roll_rect, 3)
        elif self.is_jumping:
            # Draw jumping player with slight rotation effect
            body_rect = pygame.Rect(self.x - self.width // 2, self.y, self.width, self.height)
            # Main body
            pygame.draw.rect(screen, BRIGHT_BLUE, body_rect)
            pygame.draw.rect(screen, DARK_BLUE, body_rect, 3)
            # Head
            head_y = self.y + 15
            pygame.draw.circle(screen, (255, 220, 180), (self.x, head_y), 12)
            pygame.draw.circle(screen, DARK_BLUE, (self.x, head_y), 12, 2)
            # Eyes
            pygame.draw.circle(screen, (0, 0, 0), (self.x - 5, head_y), 2)
            pygame.draw.circle(screen, (0, 0, 0), (self.x + 5, head_y), 2)
        else:
            # Normal running player
            body_rect = pygame.Rect(self.x - self.width // 2, self.y, self.width, self.height)
            # Main body with gradient effect
            pygame.draw.rect(screen, BRIGHT_BLUE, body_rect)
            pygame.draw.rect(screen, DARK_BLUE, body_rect, 3)
            # Head
            head_y = self.y + 15
            pygame.draw.circle(screen, (255, 220, 180), (self.x, head_y), 12)
            pygame.draw.circle(screen, DARK_BLUE, (self.x, head_y), 12, 2)
            # Eyes
            eye_offset = int(3 * math.sin(self.animation_frame * 0.3))
            pygame.draw.circle(screen, (0, 0, 0), (self.x - 5, head_y + eye_offset), 2)
            pygame.draw.circle(screen, (0, 0, 0), (self.x + 5, head_y + eye_offset), 2)
            # Arms (animated)
            arm_swing = int(8 * math.sin(self.animation_frame * 0.5))
            pygame.draw.line(screen, BRIGHT_BLUE, (self.x - self.width // 2, self.y + 25),
                           (self.x - self.width // 2 - 10, self.y + 25 + arm_swing), 4)
            pygame.draw.line(screen, BRIGHT_BLUE, (self.x + self.width // 2, self.y + 25),
                           (self.x + self.width // 2 + 10, self.y + 25 - arm_swing), 4)
            # Legs (animated)
            leg_swing = int(6 * math.sin(self.animation_frame * 0.5 + math.pi))
            pygame.draw.line(screen, DARK_BLUE, (self.x - 10, self.y + self.height - 10),
                           (self.x - 10, self.y + self.height + leg_swing), 5)
            pygame.draw.line(screen, DARK_BLUE, (self.x + 10, self.y + self.height - 10),
                           (self.x + 10, self.y + self.height - leg_swing), 5)

class Obstacle:
    def __init__(self, lane, obstacle_type="barrier"):
        self.lane = lane
        self.x = LANE_CENTERS[lane]
        self.y = -80
        self.type = obstacle_type  # "barrier" (jump over) or "low" (roll under)
        self.width = 60
        self.height = 100 if obstacle_type == "barrier" else 50
        self.speed = 5
        self.animation_frame = 0
        
    def update(self, game_speed):
        self.y += self.speed + game_speed
        self.animation_frame += 1
    
    def is_off_screen(self):
        return self.y > GAME_HEIGHT + 100
    
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y, self.width, self.height)
    
    def draw(self, screen):
        rect = self.get_rect()
        
        if self.type == "barrier":
            # Draw barrier with 3D effect
            # Main body
            pygame.draw.rect(screen, BRIGHT_RED, rect)
            # Top highlight
            highlight_rect = pygame.Rect(rect.x, rect.y, rect.width, rect.height // 3)
            pygame.draw.rect(screen, (255, 150, 150), highlight_rect)
            # Shadow/depth
            shadow_rect = pygame.Rect(rect.x + 3, rect.y + 3, rect.width, rect.height)
            pygame.draw.rect(screen, DARK_RED, shadow_rect)
            pygame.draw.rect(screen, BRIGHT_RED, rect)
            # Border
            pygame.draw.rect(screen, DARK_RED, rect, 4)
            # Warning stripes
            for i in range(3):
                stripe_y = rect.y + i * (rect.height // 3)
                pygame.draw.rect(screen, YELLOW, 
                               (rect.x, stripe_y, rect.width, 5))
        else:
            # Low obstacle - draw as a low bar with spikes
            low_rect = pygame.Rect(rect.x, rect.y + rect.height - 20, rect.width, 20)
            # Main bar
            pygame.draw.rect(screen, BRIGHT_ORANGE, low_rect)
            pygame.draw.rect(screen, DARK_ORANGE, low_rect, 3)
            # Spikes on top
            spike_width = rect.width // 5
            for i in range(5):
                spike_x = rect.x + i * spike_width
                points = [(spike_x, low_rect.y),
                         (spike_x + spike_width // 2, low_rect.y - 10),
                         (spike_x + spike_width, low_rect.y)]
                pygame.draw.polygon(screen, DARK_ORANGE, points)
            # Glow effect
            glow_surf = pygame.Surface((rect.width + 10, 30), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (255, 200, 0, 50), glow_surf.get_rect())
            screen.blit(glow_surf, (rect.x - 5, low_rect.y - 5))

class Game:
    def __init__(self):
        self.player = Player()
        self.obstacles = []
        self.score = 0
        self.game_speed = 0
        self.game_speed_increment = 0.01
        self.obstacle_spawn_timer = 0
        self.obstacle_spawn_interval = 80  # frames
        self.game_over = False
        self.power_active = False
        self.power_duration = 0
        self.power_max_duration = 180  # 3 seconds at 60 FPS
        self.invincible = False
        self.background_offset = 0
        self.last_gesture_action = "None"
        
    def update(self, gesture_action, double_pinch):
        if self.game_over:
            return
        
        # Handle power activation
        if double_pinch and not self.power_active:
            self.power_active = True
            self.power_duration = 0
            self.invincible = True
        
        if self.power_active:
            self.power_duration += 1
            if self.power_duration >= self.power_max_duration:
                self.power_active = False
                self.invincible = False
        
        # Handle gestures - only trigger on gesture start (not continuously)
        if gesture_action != self.last_gesture_action:
            # Gesture just started
            if gesture_action == "MOVE LEFT":
                self.player.move_left()
            elif gesture_action == "MOVE RIGHT":
                self.player.move_right()
            elif gesture_action == "JUMP":
                self.player.jump()
            elif gesture_action == "ROLL":
                self.player.roll()
        
        self.last_gesture_action = gesture_action
        
        # Update player
        self.player.update()
        
        # Update game speed
        self.game_speed += self.game_speed_increment
        
        # Update background scroll
        self.background_offset += self.game_speed + 5
        
        # Spawn obstacles
        self.obstacle_spawn_timer += 1
        if self.obstacle_spawn_timer >= self.obstacle_spawn_interval:
            self.obstacle_spawn_timer = 0
            lane = random.randint(0, NUM_LANES - 1)
            obstacle_type = random.choice(["barrier", "low"])
            self.obstacles.append(Obstacle(lane, obstacle_type))
        
        # Update obstacles
        for obstacle in self.obstacles[:]:
            obstacle.update(self.game_speed)
            if obstacle.is_off_screen():
                self.obstacles.remove(obstacle)
                self.score += 10
        
        # Check collisions - FIXED: account for jump/roll states and positions
        if not self.invincible:
            for obstacle in self.obstacles:
                obstacle_rect = obstacle.get_rect()
                player_rect = self.player.get_rect()
                
                # Check if rectangles overlap (same lane and vertical overlap)
                if player_rect.colliderect(obstacle_rect):
                    # They're in the same position, check if player can avoid
                    if obstacle.type == "barrier":
                        # For barriers: player must be jumping AND bottom above obstacle top
                        if self.player.is_jumping:
                            player_bottom = player_rect.bottom
                            obstacle_top = obstacle_rect.top
                            if player_bottom < obstacle_top:
                                continue  # Successfully jumping over
                        # Otherwise, collision
                        self.game_over = True
                        break
                    elif obstacle.type == "low":
                        # For low obstacles: player must be rolling AND top below obstacle top
                        if self.player.is_rolling:
                            player_top = player_rect.top
                            obstacle_top = obstacle_rect.top
                            # Low obstacles are near ground, player rolling should be below them
                            if player_top >= obstacle_top - 15:  # Tolerance for rolling position
                                continue  # Successfully rolling under
                        # Otherwise, collision
                        self.game_over = True
                        break
        
        # Increase score
        self.score += 1
    
    def draw(self, screen):
        # Draw background with scrolling effect
        screen.fill(ROAD_COLOR)
        
        # Draw road lanes with scrolling markers
        for i in range(NUM_LANES + 1):
            x = i * LANE_WIDTH
            pygame.draw.line(screen, LANE_MARKER, (x, 0), (x, GAME_HEIGHT), 3)
        
        # Draw dashed lane markers (scrolling)
        dash_length = 30
        dash_gap = 20
        for i in range(NUM_LANES):
            lane_center = LANE_CENTERS[i]
            y_offset = int(self.background_offset) % (dash_length + dash_gap)
            y = y_offset - dash_length
            while y < GAME_HEIGHT:
                if y >= 0:
                    pygame.draw.line(screen, YELLOW, 
                                   (lane_center - 2, y),
                                   (lane_center - 2, y + dash_length), 3)
                y += dash_length + dash_gap
        
        # Draw obstacles
        for obstacle in self.obstacles:
            obstacle.draw(screen)
        
        # Draw player
        if self.invincible:
            # Flash effect when invincible
            if (self.power_duration // 8) % 2 == 0:
                self.player.draw(screen)
            else:
                # Draw with glow effect
                glow_rect = pygame.Rect(self.player.x - self.player.width // 2 - 5,
                                       self.player.y - 5,
                                       self.player.width + 10,
                                       self.player.height + 10)
                glow_surf = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
                pygame.draw.ellipse(glow_surf, (255, 255, 0, 100), glow_surf.get_rect())
                screen.blit(glow_surf, glow_rect.topleft)
                self.player.draw(screen)
        else:
            self.player.draw(screen)
        
        # Draw power indicator with better graphics
        if self.power_active:
            remaining = (self.power_max_duration - self.power_duration) / self.power_max_duration
            bar_width = int(GAME_WIDTH * remaining)
            # Power bar background
            pygame.draw.rect(screen, DARK_GRAY, (0, 0, GAME_WIDTH, 15))
            # Power bar
            if bar_width > 0:
                bar_rect = pygame.Rect(0, 0, bar_width, 15)
                # Gradient effect
                for i in range(bar_width):
                    alpha = int(255 * (1 - i / GAME_WIDTH))
                    color = (255, 255 - alpha // 3, 0)
                    pygame.draw.line(screen, color, (i, 0), (i, 15))
            
            # Power text with glow
            font = pygame.font.Font(None, 42)
            text = font.render("POWER ACTIVE!", True, GOLD)
            text_rect = text.get_rect(center=(GAME_WIDTH // 2, 35))
            # Glow effect
            for offset in [(2, 2), (-2, 2), (2, -2), (-2, -2)]:
                glow_text = font.render("POWER ACTIVE!", True, YELLOW)
                screen.blit(glow_text, (text_rect.x + offset[0], text_rect.y + offset[1]))
            screen.blit(text, text_rect)
        
        # Draw score with better styling
        font_large = pygame.font.Font(None, 56)
        score_text = font_large.render(f"Score: {self.score}", True, WHITE)
        # Shadow effect
        shadow_text = font_large.render(f"Score: {self.score}", True, DARK_GRAY)
        screen.blit(shadow_text, (12, 12))
        screen.blit(score_text, (10, 10))
        
        # Draw speed indicator
        speed_text = f"Speed: {int(self.game_speed * 10)}"
        font_small = pygame.font.Font(None, 32)
        speed_surface = font_small.render(speed_text, True, LIGHT_GRAY)
        screen.blit(speed_surface, (GAME_WIDTH - 150, 10))
        
        # Draw game over with better graphics
        if self.game_over:
            # Dark overlay
            overlay = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            # Game over text
            font_large = pygame.font.Font(None, 84)
            game_over_text = font_large.render("GAME OVER", True, BRIGHT_RED)
            text_rect = game_over_text.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2 - 40))
            # Glow effect
            for offset in [(3, 3), (-3, 3), (3, -3), (-3, -3)]:
                glow = font_large.render("GAME OVER", True, DARK_RED)
                screen.blit(glow, (text_rect.x + offset[0], text_rect.y + offset[1]))
            screen.blit(game_over_text, text_rect)
            
            # Final score
            font_medium = pygame.font.Font(None, 48)
            final_score = font_medium.render(f"Final Score: {self.score}", True, GOLD)
            score_rect = final_score.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2 + 20))
            screen.blit(final_score, score_rect)
            
            # Restart instruction
            font_small = pygame.font.Font(None, 36)
            restart_text = font_small.render("Press R to Restart", True, WHITE)
            restart_rect = restart_text.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2 + 70))
            screen.blit(restart_text, restart_rect)
    
    def reset(self):
        self.player = Player()
        self.obstacles = []
        self.score = 0
        self.game_speed = 0
        self.obstacle_spawn_timer = 0
        self.game_over = False
        self.power_active = False
        self.power_duration = 0
        self.invincible = False
        self.background_offset = 0
        self.last_gesture_action = "None"
