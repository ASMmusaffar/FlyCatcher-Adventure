import pygame
import random
import math
import sys
import os

# Initialize pygame and mixer
pygame.init()
pygame.mixer.init()

# Screen setup
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("FlyCatcher Adventure")

# Clock for controlling frame rate
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 120, 255)
YELLOW = (255, 255, 0)
GOLD = (255, 215, 0)
PURPLE = (128, 0, 128)
BACKGROUND = (50, 50, 80)
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (0, 0, 139)

# Fonts
font_large = pygame.font.SysFont('Arial', 48, bold=True)
font_medium = pygame.font.SysFont('Arial', 32, bold=True)
font_small = pygame.font.SysFont('Arial', 24)
font_tiny = pygame.font.SysFont('Arial', 18)


class AudioManager:
    def __init__(self):
        self.muted = False
        self.sounds = {}
        self.load_sounds()

    def load_sounds(self):
        try:
            # Load sound effects
            sound_files = {
                "catch": "sounds/Catch.mp3",
                "hit": "sounds/Hit.mp3",
                "game_over": "sounds/Gameover.mp3",
                "game_start": "sounds/GameStart.mp3"
            }

            for name, path in sound_files.items():
                if os.path.exists(path):
                    self.sounds[name] = pygame.mixer.Sound(path)
                else:
                    print(f"Sound file {path} not found. Using placeholder.")
                    self.sounds[name] = self.generate_placeholder_sound()

        except Exception as e:
            print(f"Error loading sounds: {e}")
            # Create placeholder sounds if files aren't found
            self.generate_placeholder_sounds()

    def generate_placeholder_sound(self):
        # Create a simple placeholder sound
        return pygame.mixer.Sound(buffer=bytearray([127] * 4410))

    def generate_placeholder_sounds(self):
        # Create simple placeholder sounds
        self.sounds["catch"] = pygame.mixer.Sound(buffer=bytearray([127] * 4410))
        self.sounds["hit"] = pygame.mixer.Sound(buffer=bytearray([127] * 4410))
        self.sounds["game_over"] = pygame.mixer.Sound(buffer=bytearray([127] * 8820))
        self.sounds["game_start"] = pygame.mixer.Sound(buffer=bytearray([127] * 4410))

    def play_music(self):
        if not self.muted:
            # Try to load and play background music
            try:
                if os.path.exists("sounds/background_music.mp3"):
                    pygame.mixer.music.load("sounds/background_music.mp3")
                    pygame.mixer.music.play(-1)  # Loop indefinitely
                else:
                    print("Background music file not found.")
            except Exception as e:
                print(f"Error playing music: {e}")

    def play_sound(self, sound_name):
        if not self.muted and sound_name in self.sounds:
            try:
                self.sounds[sound_name].play()
            except Exception as e:
                print(f"Error playing sound {sound_name}: {e}")

    def toggle_mute(self):
        self.muted = not self.muted
        if self.muted:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
        pygame.draw.circle(self.image, GOLD, (25, 25), 25)  # Gold circle
        # Draw simple face
        pygame.draw.circle(self.image, BLACK, (15, 15), 5)  # Left eye
        pygame.draw.circle(self.image, BLACK, (35, 15), 5)  # Right eye
        pygame.draw.arc(self.image, BLACK, (10, 20, 30, 20), 0, math.pi, 3)  # Smile

        self.rect = self.image.get_rect()
        self.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.speed = 5
        self.health = 100
        self.score = 0
        self.invulnerable = 0  # Invulnerability frames after being hit

    def update(self, keys):
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
        if keys[pygame.K_UP] and self.rect.top > 0:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] and self.rect.bottom < SCREEN_HEIGHT:
            self.rect.y += self.speed

        # Update invulnerability
        if self.invulnerable > 0:
            self.invulnerable -= 1

    def draw_health_bar(self, surface):
        # Draw health bar
        bar_width = 200
        bar_height = 20
        fill_width = (self.health / 100) * bar_width
        outline_rect = pygame.Rect(10, 10, bar_width, bar_height)
        fill_rect = pygame.Rect(10, 10, fill_width, bar_height)

        # Change color based on health
        color = GREEN
        if self.health < 30:
            color = RED
        elif self.health < 70:
            color = YELLOW

        pygame.draw.rect(surface, color, fill_rect)
        pygame.draw.rect(surface, WHITE, outline_rect, 2)

        # Health text
        health_text = font_small.render(f"Health: {self.health}", True, WHITE)
        surface.blit(health_text, (15, 35))


class Fly(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.size = random.randint(10, 20)
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)

        # Draw fly body
        pygame.draw.circle(self.image, BLACK, (self.size, self.size), self.size)

        # Draw wings
        wing_size = self.size // 2
        pygame.draw.ellipse(self.image, (200, 200, 255),
                            (self.size - wing_size, self.size - wing_size - 2,
                             wing_size * 2, wing_size))

        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
        self.rect.y = random.randint(0, SCREEN_HEIGHT - self.rect.height)
        self.speed_x = random.choice([-2, -1, 1, 2])
        self.speed_y = random.choice([-2, -1, 1, 2])
        self.value = 30 - self.size  # Smaller flies are worth more points

    def update(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y

        # Bounce off edges
        if self.rect.left < 0 or self.rect.right > SCREEN_WIDTH:
            self.speed_x *= -1
        if self.rect.top < 0 or self.rect.bottom > SCREEN_HEIGHT:
            self.speed_y *= -1

        # Randomly change direction occasionally
        if random.random() < 0.02:
            self.speed_x = random.choice([-2, -1, 1, 2])
            self.speed_y = random.choice([-2, -1, 1, 2])


class Enemy(pygame.sprite.Sprite):
    def __init__(self, enemy_type):
        super().__init__()
        self.type = enemy_type
        self.size = random.randint(30, 50)

        if enemy_type == "wasp":
            self.color = YELLOW
            self.speed = 3
            self.damage = 10
        else:  # mosquito
            self.color = PURPLE
            self.speed = 2
            self.damage = 5

        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, self.color, (self.size, self.size), self.size)

        # Draw eyes
        eye_size = self.size // 5
        pygame.draw.circle(self.image, BLACK, (self.size - eye_size, self.size - eye_size), eye_size)
        pygame.draw.circle(self.image, BLACK, (self.size + eye_size, self.size - eye_size), eye_size)

        # Draw angry eyebrows for wasps
        if enemy_type == "wasp":
            pygame.draw.line(self.image, BLACK,
                             (self.size - eye_size * 2, self.size - eye_size * 2),
                             (self.size - eye_size // 2, self.size - eye_size), 2)
            pygame.draw.line(self.image, BLACK,
                             (self.size + eye_size * 2, self.size - eye_size * 2),
                             (self.size + eye_size // 2, self.size - eye_size), 2)

        self.rect = self.image.get_rect()

        # Start from a random edge
        side = random.choice(["top", "right", "bottom", "left"])
        if side == "top":
            self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
            self.rect.y = -self.rect.height
        elif side == "right":
            self.rect.x = SCREEN_WIDTH
            self.rect.y = random.randint(0, SCREEN_HEIGHT - self.rect.height)
        elif side == "bottom":
            self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
            self.rect.y = SCREEN_HEIGHT
        else:  # left
            self.rect.x = -self.rect.width
            self.rect.y = random.randint(0, SCREEN_HEIGHT - self.rect.height)

        # Set movement direction (toward player initially)
        self.direction_x = 0
        self.direction_y = 0
        self.change_direction_counter = 0

    def update(self, player_x, player_y):
        # Change direction occasionally
        self.change_direction_counter += 1
        if self.change_direction_counter >= 60:  # Change direction every 60 frames
            self.change_direction_counter = 0

            # Calculate direction toward player
            dx = player_x - self.rect.centerx
            dy = player_y - self.rect.centery
            dist = max(1, math.sqrt(dx * dx + dy * dy))  # Avoid division by zero

            # Normalize and set direction
            self.direction_x = dx / dist
            self.direction_y = dy / dist

            # Add some randomness to movement
            self.direction_x += random.uniform(-0.3, 0.3)
            self.direction_y += random.uniform(-0.3, 0.3)

            # Normalize again
            dist = max(1, math.sqrt(self.direction_x * self.direction_x +
                                    self.direction_y * self.direction_y))
            self.direction_x /= dist
            self.direction_y /= dist

        # Move in the current direction
        self.rect.x += self.direction_x * self.speed
        self.rect.y += self.direction_y * self.speed

        # Keep on screen
        if self.rect.left < 0:
            self.rect.left = 0
            self.direction_x *= -1
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            self.direction_x *= -1
        if self.rect.top < 0:
            self.rect.top = 0
            self.direction_y *= -1
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.direction_y *= -1


class Game:
    def __init__(self):
        self.audio_manager = AudioManager()
        self.player = Player()
        self.fly_group = pygame.sprite.Group()
        self.enemy_group = pygame.sprite.Group()
        self.game_over = False
        self.game_started = False
        self.spawn_timer = 0
        self.enemy_spawn_timer = 0
        self.score = 0
        self.animation_timer = 0
        self.space_text_size = 60  # Initial size for the "Press SPACE" text

        # Create initial flies
        for _ in range(5):
            self.spawn_fly()

        # Create initial enemies
        for _ in range(2):
            self.spawn_enemy()

        # Play game start sound
        self.audio_manager.play_sound("game_start")

    def spawn_fly(self):
        new_fly = Fly()
        self.fly_group.add(new_fly)

    def spawn_enemy(self):
        enemy_type = random.choice(["wasp", "mosquito"])
        new_enemy = Enemy(enemy_type)
        self.enemy_group.add(new_enemy)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    self.audio_manager.toggle_mute()
                if event.key == pygame.K_r and self.game_over:
                    self.__init__()  # Reset the game
                if event.key == pygame.K_SPACE and not self.game_started:
                    self.game_started = True
                if event.key == pygame.K_ESCAPE:
                    return False

            # Check for mouse click on mute button
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                mute_rect = pygame.Rect(SCREEN_WIDTH - 50, 10, 40, 40)
                if mute_rect.collidepoint(mouse_pos):
                    self.audio_manager.toggle_mute()

        return True

    def update(self):
        if self.game_over or not self.game_started:
            # Update animation timer for the "Press SPACE" text
            self.animation_timer += 1
            # Create a pulsing effect (0 to 1 and back)
            pulse = (math.sin(self.animation_timer * 0.1) + 1) / 2  # Value between 0 and 1
            # Scale text size between 50 and 70
            self.space_text_size = 50 + pulse * 20
            return

        # Get keyboard state
        keys = pygame.key.get_pressed()
        self.player.update(keys)

        # Update flies
        self.fly_group.update()

        # Update enemies (pass player position for tracking)
        self.enemy_group.update(self.player.rect.centerx, self.player.rect.centery)

        # Check for collisions with flies
        fly_collisions = pygame.sprite.spritecollide(self.player, self.fly_group, True)
        for fly in fly_collisions:
            self.player.score += fly.value
            self.audio_manager.play_sound("catch")

        # Check for collisions with enemies
        if self.player.invulnerable == 0:
            enemy_collisions = pygame.sprite.spritecollide(self.player, self.enemy_group, False)
            for enemy in enemy_collisions:
                self.player.health -= enemy.damage
                self.player.invulnerable = 30  # Set invulnerability frames
                self.audio_manager.play_sound("hit")

                # Flash the player when hit
                self.player.image.fill((255, 100, 100, 128), special_flags=pygame.BLEND_RGBA_MULT)

        # Reset player appearance if not invulnerable
        elif self.player.invulnerable == 1:
            # Redraw the player
            self.player.image.fill(WHITE, special_flags=pygame.BLEND_RGBA_MULT)
            pygame.draw.circle(self.player.image, GOLD, (25, 25), 25)
            pygame.draw.circle(self.player.image, BLACK, (15, 15), 5)
            pygame.draw.circle(self.player.image, BLACK, (35, 15), 5)
            pygame.draw.arc(self.player.image, BLACK, (10, 20, 30, 20), 0, math.pi, 3)

        # Spawn new flies periodically
        self.spawn_timer += 1
        if self.spawn_timer >= 120:  # Spawn every 2 seconds (60 frames = 1 second)
            self.spawn_timer = 0
            if len(self.fly_group) < 15:  # Max 15 flies
                self.spawn_fly()

        # Spawn new enemies periodically
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= 180:  # Spawn every 3 seconds
            self.enemy_spawn_timer = 0
            if len(self.enemy_group) < 5 + (self.player.score // 100):  # Scale with score
                self.spawn_enemy()

        # Check for game over
        if self.player.health <= 0:
            self.game_over = True
            self.audio_manager.play_sound("game_over")

    def draw_mute_button(self):
        # Draw mute/unmute button
        mute_rect = pygame.Rect(SCREEN_WIDTH - 50, 10, 40, 40)
        pygame.draw.rect(screen, LIGHT_BLUE, mute_rect, border_radius=5)
        pygame.draw.rect(screen, DARK_BLUE, mute_rect, 2, border_radius=5)

        # Draw speaker icon
        if self.audio_manager.muted:
            # Muted icon (speaker with X)
            pygame.draw.polygon(screen, DARK_BLUE, [
                (SCREEN_WIDTH - 40, 20), (SCREEN_WIDTH - 30, 30),
                (SCREEN_WIDTH - 20, 20), (SCREEN_WIDTH - 30, 30),
                (SCREEN_WIDTH - 40, 40), (SCREEN_WIDTH - 30, 30)
            ])
            pygame.draw.line(screen, RED, (SCREEN_WIDTH - 45, 15), (SCREEN_WIDTH - 15, 45), 3)
        else:
            # Unmuted icon (speaker)
            pygame.draw.polygon(screen, DARK_BLUE, [
                (SCREEN_WIDTH - 40, 20), (SCREEN_WIDTH - 30, 30),
                (SCREEN_WIDTH - 40, 40)
            ])
            pygame.draw.circle(screen, DARK_BLUE, (SCREEN_WIDTH - 25, 30), 8, 2)

        # Add tooltip on hover
        mouse_pos = pygame.mouse.get_pos()
        if mute_rect.collidepoint(mouse_pos):
            tooltip = font_tiny.render("Click to toggle sound", True, WHITE)
            tooltip_bg = pygame.Rect(SCREEN_WIDTH - 150, 55, 140, 25)
            pygame.draw.rect(screen, BLACK, tooltip_bg, border_radius=3)
            screen.blit(tooltip, (SCREEN_WIDTH - 145, 58))

    def draw_instructions(self):
        # Draw game title
        title_text = font_large.render("FLY CATCHER ADVENTURE", True, YELLOW)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 80))

        # Draw game instructions in two columns
        left_instructions = [
            "CONTROLS:",
            "ARROW KEYS - Move",
            "M KEY - Toggle sound",
            "ESC - Quit game",
            "R - Restart (after game over)"
        ]

        right_instructions = [
            "HOW TO PLAY:",
            "Catch flies to score points",
            "Smaller flies = more points",
            "Avoid wasps (yellow)",
            "Avoid mosquitoes (purple)"
        ]

        # Draw left column
        for i, line in enumerate(left_instructions):
            color = YELLOW if i == 0 else WHITE
            text_size = font_medium if i == 0 else font_small
            text = text_size.render(line, True, color)
            screen.blit(text, (SCREEN_WIDTH // 4 - text.get_width() // 2, 180 + i * 35))

        # Draw right column
        for i, line in enumerate(right_instructions):
            color = YELLOW if i == 0 else WHITE
            text_size = font_medium if i == 0 else font_small
            text = text_size.render(line, True, color)
            screen.blit(text, (3 * SCREEN_WIDTH // 4 - text.get_width() // 2, 180 + i * 35))


        # Add a pulsing glow effect
        glow_size = self.space_text_size + 10
        glow_font = pygame.font.SysFont('Arial', int(glow_size), bold=True)
        glow_text = glow_font.render("Press SPACE to start", True, (255, 255, 150))

        # Draw the text with glow effect at the bottom of the screen
        screen.blit(glow_text, (SCREEN_WIDTH // 2 - glow_text.get_width() // 2,
                                SCREEN_HEIGHT - 120))

    def draw(self):
        # Draw background
        screen.fill(BACKGROUND)

        # Draw some decorative elements
        for i in range(20):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(1, 3)
            pygame.draw.circle(screen, (100, 100, 150), (x, y), size)

        # Draw game objects if game has started
        if self.game_started and not self.game_over:
            self.fly_group.draw(screen)
            self.enemy_group.draw(screen)
            screen.blit(self.player.image, self.player.rect)

        # Draw UI elements
        if self.game_started and not self.game_over:
            self.player.draw_health_bar(screen)

            # Draw score
            score_text = font_medium.render(f"Score: {self.player.score}", True, WHITE)
            screen.blit(score_text, (SCREEN_WIDTH - score_text.get_width() - 60, 10))

        # Draw mute button
        self.draw_mute_button()

        # Draw start screen if game hasn't started
        if not self.game_started:
            self.draw_instructions()

        # Draw game over screen if needed
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            game_over_text = font_large.render("GAME OVER", True, RED)
            screen.blit(game_over_text,
                        (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2,
                         SCREEN_HEIGHT // 2 - 50))

            final_score_text = font_medium.render(f"Final Score: {self.player.score}", True, WHITE)
            screen.blit(final_score_text,
                        (SCREEN_WIDTH // 2 - final_score_text.get_width() // 2,
                         SCREEN_HEIGHT // 2 + 20))

            restart_text = font_small.render("Press R to Restart or ESC to Quit", True, YELLOW)
            screen.blit(restart_text,
                        (SCREEN_WIDTH // 2 - restart_text.get_width() // 2,
                         SCREEN_HEIGHT // 2 + 80))

        # Update display
        pygame.display.flip()

    def run(self):
        self.audio_manager.play_music()
        running = True

        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            clock.tick(60)  # 60 FPS

        pygame.quit()
        sys.exit()


# Start the game
if __name__ == "__main__":
    game = Game()
    game.run()