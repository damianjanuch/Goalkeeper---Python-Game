import pygame
import random
import sys
import os

# Konštanty
FPS = 60
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600
GOALKEEPER_WIDTH = 110
GOALKEEPER_HEIGHT = 24
BALL_RADIUS = 14

# Farby
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (34, 139, 34)
DARK_GREEN = (0, 110, 0)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
YELLOW = (255, 215, 0)
ORANGE = (255, 140, 0)
PURPLE = (147, 112, 219)
GOLD = (255, 215, 0)
CYAN = (0, 255, 255)
GRAY = (200, 200, 200)

pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Brankár - Futsal")
clock = pygame.time.Clock()
font_big = pygame.font.Font(None, 70)
font = pygame.font.Font(None, 40)
font_small = pygame.font.Font(None, 28)

def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))

def load_sound(filename):
    base = get_base_path()
    path = os.path.join(base, "sound", filename)
    if os.path.exists(path):
        try:
            return pygame.mixer.Sound(path)
        except:
            return None
    return None

sound_catch = load_sound("catch.wav")
sound_gold = load_sound("gold.wav")
sound_power = load_sound("powerup.wav")
sound_bounce = load_sound("bounce.wav")
sound_whistle = load_sound("whistle.wav")
sound_end = load_sound("end.wav")

for snd, vol in [(sound_catch, 0.7), (sound_gold, 0.7), (sound_power, 0.7),
                 (sound_bounce, 0.4), (sound_whistle, 0.6), (sound_end, 0.5)]:
    if snd:
        snd.set_volume(vol)

KEEPER_COLORS = [
    ("Modrá", BLUE),
    ("Červená", RED),
    ("Oranžová", ORANGE),
    ("Fialová", PURPLE),
]

LEVELS = [
    ("Ľahká", 1, 3.8, 6.2, 60),
    ("Stredná", 1, 4.8, 7.8, 50),
    ("Ťažká", 2, 5.8, 9.2, 45),
    ("Expert", 2, 6.8, 11.0, 40),
]

class Goalkeeper:
    def __init__(self, x, y, color, controls, field_left, field_right):
        self.base_width = GOALKEEPER_WIDTH
        self.rect = pygame.Rect(x, y, self.base_width, GOALKEEPER_HEIGHT)
        self.color = color
        self.speed = 7
        self.controls = controls
        self.score = 0
        self.caught = 0
        self.field_left = field_left
        self.field_right = field_right
        self.big_timer = 0

    def move(self, keys):
        if self.controls == 'arrows':
            if keys[pygame.K_LEFT] and self.rect.left > self.field_left + 10:
                self.rect.x -= self.speed
            if keys[pygame.K_RIGHT] and self.rect.right < self.field_right - 10:
                self.rect.x += self.speed
        elif self.controls == 'wasd':
            if keys[pygame.K_a] and self.rect.left > self.field_left + 10:
                self.rect.x -= self.speed
            if keys[pygame.K_d] and self.rect.right < self.field_right - 10:
                self.rect.x += self.speed

        if self.big_timer > 0:
            self.big_timer -= 1
            if self.big_timer == 0:
                center = self.rect.centerx
                self.rect.width = self.base_width
                self.rect.centerx = center

    def activate_big(self):
        self.big_timer = 300
        center = self.rect.centerx
        self.rect.width = int(self.base_width * 1.6)
        self.rect.centerx = center

    def draw(self):
        color = CYAN if self.big_timer > 0 else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=10)

class Ball:
    def __init__(self, min_speed, max_speed, field_left, field_right):
        self.min_speed = min_speed
        self.max_speed = max_speed
        self.field_left = field_left
        self.field_right = field_right
        self.reset()

    def reset(self):
        margin = 40
        self.x = random.randint(int(self.field_left + margin), int(self.field_right - margin))
        self.y = 50
        self.speed_y = random.uniform(self.min_speed, self.max_speed)
        self.speed_x = random.uniform(-self.speed_y * 0.7, self.speed_y * 0.7)
        self.active = True

        roll = random.random()
        if roll < 0.12:
            self.type = "gold"
            self.color = GOLD
        elif roll < 0.22:
            self.type = "power"
            self.color = CYAN
        elif roll < 0.32:
            self.type = "fast"
            self.color = ORANGE
            self.speed_y *= 1.4
        else:
            self.type = "normal"
            self.color = WHITE

    def update(self):
        if not self.active:
            return
        self.x += self.speed_x
        self.y += self.speed_y

        bounced = False
        if self.x <= self.field_left + BALL_RADIUS:
            self.x = self.field_left + BALL_RADIUS
            self.speed_x = abs(self.speed_x) * random.uniform(0.95, 1.05)
            bounced = True
        elif self.x >= self.field_right - BALL_RADIUS:
            self.x = self.field_right - BALL_RADIUS
            self.speed_x = -abs(self.speed_x) * random.uniform(0.95, 1.05)
            bounced = True

        if self.y <= BALL_RADIUS + 25:
            self.y = BALL_RADIUS + 25
            self.speed_y = abs(self.speed_y)
            bounced = True

        if bounced and sound_bounce and random.random() < 0.5:
            sound_bounce.play()

        if self.y > WINDOW_HEIGHT - 45:
            self.active = False

    def draw(self):
        if self.active:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), BALL_RADIUS)
            pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), BALL_RADIUS, 2)
            if self.type == "gold":
                pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), 5)

    def get_rect(self):
        return pygame.Rect(self.x - BALL_RADIUS, self.y - BALL_RADIUS,
                           BALL_RADIUS * 2, BALL_RADIUS * 2)

def play_catch_sound(ball_type):
    if ball_type == "gold" and sound_gold:
        sound_gold.play()
    elif ball_type == "power" and sound_power:
        sound_power.play()
    elif sound_catch:
        sound_catch.play()

def draw_field(multiplayer):
    screen.fill(GREEN)
    for i in range(0, WINDOW_HEIGHT, 40):
        if (i // 40) % 2 == 0:
            pygame.draw.rect(screen, DARK_GREEN, (0, i, WINDOW_WIDTH, 40))

    if multiplayer:
        pygame.draw.rect(screen, WHITE, (25, 50, WINDOW_WIDTH // 2 - 40, WINDOW_HEIGHT - 70), 4)
        pygame.draw.line(screen, WHITE, (25, WINDOW_HEIGHT - 55), (WINDOW_WIDTH // 2 - 15, WINDOW_HEIGHT - 55), 3)
        pygame.draw.rect(screen, WHITE, (WINDOW_WIDTH // 2 + 15, 50, WINDOW_WIDTH // 2 - 40, WINDOW_HEIGHT - 70), 4)
        pygame.draw.line(screen, WHITE, (WINDOW_WIDTH // 2 + 15, WINDOW_HEIGHT - 55), (WINDOW_WIDTH - 25, WINDOW_HEIGHT - 55), 3)
        pygame.draw.line(screen, WHITE, (WINDOW_WIDTH // 2, 50), (WINDOW_WIDTH // 2, WINDOW_HEIGHT - 20), 3)
    else:
        pygame.draw.rect(screen, WHITE, (40, 50, WINDOW_WIDTH - 80, WINDOW_HEIGHT - 70), 4)
        pygame.draw.line(screen, WHITE, (40, WINDOW_HEIGHT - 55), (WINDOW_WIDTH - 40, WINDOW_HEIGHT - 55), 4)
        pygame.draw.rect(screen, WHITE, (WINDOW_WIDTH // 2 - 140, WINDOW_HEIGHT - 55, 280, 30), 4)

def draw_menu(multiplayer, color_index, level_index):
    screen.fill((0, 90, 0))
    title = font_big.render("BRANKÁR", True, WHITE)
    screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 60))

    mode = font.render(f"Režim: {'Multiplayer' if multiplayer else 'Singleplayer'}   (M)", True, WHITE)
    screen.blit(mode, (WINDOW_WIDTH // 2 - mode.get_width() // 2, 170))

    cname, cval = KEEPER_COLORS[color_index]
    col = font.render(f"Farba brankára: {cname}   (C)", True, cval)
    screen.blit(col, (WINDOW_WIDTH // 2 - col.get_width() // 2, 230))

    lname = LEVELS[level_index][0]
    lvl = font.render(f"Úroveň: {lname}   (L)", True, YELLOW)
    screen.blit(lvl, (WINDOW_WIDTH // 2 - lvl.get_width() // 2, 290))

    start = font.render("ENTER - Štart hry", True, WHITE)
    screen.blit(start, (WINDOW_WIDTH // 2 - start.get_width() // 2, 380))

    info = font_small.render("Zlatá = 3 body | Cyan = väčší brankár | Oranžová = rýchla", True, GRAY)
    screen.blit(info, (WINDOW_WIDTH // 2 - info.get_width() // 2, 450))

    hint = font_small.render("Vľavo: WASD     |     Vpravo: šípky", True, WHITE)
    screen.blit(hint, (WINDOW_WIDTH // 2 - hint.get_width() // 2, 510))

def draw_end_screen(total_score, total_caught, total_balls, multiplayer, score_left, score_right, caught_left, caught_right):
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    screen.blit(overlay, (0, 0))

    msg = font_big.render("KONIEC ČASU", True, YELLOW)
    screen.blit(msg, (WINDOW_WIDTH // 2 - msg.get_width() // 2, 140))

    if multiplayer:
        res = font.render(f"WASD: {score_left}b ({caught_left})    Šípky: {score_right}b ({caught_right})", True, WHITE)
        screen.blit(res, (WINDOW_WIDTH // 2 - res.get_width() // 2, 230))
        ratio = font.render(f"Body: {total_score}   |   Chytené: {total_caught} / {total_balls}", True, CYAN)
    else:
        ratio = font.render(f"Body: {total_score}   |   Chytené: {total_caught} / {total_balls}", True, CYAN)
    screen.blit(ratio, (WINDOW_WIDTH // 2 - ratio.get_width() // 2, 290))

    if total_balls > 0:
        percent = int((total_caught / total_balls) * 100)
        perc_text = font_small.render(f"Úspešnosť: {percent}%", True, WHITE)
        screen.blit(perc_text, (WINDOW_WIDTH // 2 - perc_text.get_width() // 2, 340))

    restart = font.render("R - návrat do menu", True, WHITE)
    screen.blit(restart, (WINDOW_WIDTH // 2 - restart.get_width() // 2, 400))

def main():
    multiplayer = False
    color_index = 0
    level_index = 0
    in_menu = True
    game_over = False
    end_sound_played = False

    gk_left = gk_right = None
    balls_left = []
    balls_right = []
    start_ticks = 0
    level_duration = 60
    max_balls = 1
    min_speed = 4
    max_speed = 6
    spawn_cd_left = 0
    spawn_cd_right = 0
    total_balls_spawned = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if in_menu:
                    if event.key == pygame.K_m:
                        multiplayer = not multiplayer
                    elif event.key == pygame.K_c:
                        color_index = (color_index + 1) % len(KEEPER_COLORS)
                    elif event.key == pygame.K_l:
                        level_index = (level_index + 1) % len(LEVELS)
                    elif event.key == pygame.K_RETURN:
                        in_menu = False
                        game_over = False
                        end_sound_played = False
                        _, max_balls, min_speed, max_speed, level_duration = LEVELS[level_index]
                        _, color = KEEPER_COLORS[color_index]
                        total_balls_spawned = 0

                        if multiplayer:
                            gk_left = Goalkeeper(80, WINDOW_HEIGHT - 105, color, 'wasd', 25, WINDOW_WIDTH // 2 - 15)
                            balls_left = [Ball(min_speed, max_speed, 25, WINDOW_WIDTH // 2 - 15)]
                            gk_right = Goalkeeper(WINDOW_WIDTH // 2 + 80, WINDOW_HEIGHT - 105, RED, 'arrows', WINDOW_WIDTH // 2 + 15, WINDOW_WIDTH - 25)
                            balls_right = [Ball(min_speed, max_speed, WINDOW_WIDTH // 2 + 15, WINDOW_WIDTH - 25)]
                            total_balls_spawned = 2
                        else:
                            gk_left = Goalkeeper(WINDOW_WIDTH // 2 - 55, WINDOW_HEIGHT - 105, color, 'arrows', 40, WINDOW_WIDTH - 40)
                            gk_right = None
                            balls_left = [Ball(min_speed, max_speed, 40, WINDOW_WIDTH - 40)]
                            balls_right = []
                            total_balls_spawned = 1

                        start_ticks = pygame.time.get_ticks()
                        spawn_cd_left = spawn_cd_right = 0

                elif game_over and event.key == pygame.K_r:
                    in_menu = True

        if in_menu:
            draw_menu(multiplayer, color_index, level_index)
        else:
            elapsed = (pygame.time.get_ticks() - start_ticks) // 1000
            time_left = max(0, level_duration - elapsed)

            if not game_over:
                keys = pygame.key.get_pressed()
                if gk_left:
                    gk_left.move(keys)
                if gk_right:
                    gk_right.move(keys)

                # Spawn
                spawn_cd_left += 1
                if len([b for b in balls_left if b.active]) < max_balls and spawn_cd_left > 60:
                    if multiplayer:
                        balls_left.append(Ball(min_speed, max_speed, 25, WINDOW_WIDTH // 2 - 15))
                    else:
                        balls_left.append(Ball(min_speed, max_speed, 40, WINDOW_WIDTH - 40))
                    total_balls_spawned += 1
                    spawn_cd_left = 0

                if multiplayer:
                    spawn_cd_right += 1
                    if len([b for b in balls_right if b.active]) < max_balls and spawn_cd_right > 60:
                        balls_right.append(Ball(min_speed, max_speed, WINDOW_WIDTH // 2 + 15, WINDOW_WIDTH - 25))
                        total_balls_spawned += 1
                        spawn_cd_right = 0

                # Kolízie vľavo
                for ball in balls_left:
                    ball.update()
                    if ball.active and gk_left and ball.get_rect().colliderect(gk_left.rect):
                        gk_left.caught += 1
                        if ball.type == "gold":
                            gk_left.score += 3
                        elif ball.type == "power":
                            gk_left.score += 1
                            gk_left.activate_big()
                        else:
                            gk_left.score += 1
                        play_catch_sound(ball.type)
                        ball.active = False
                        spawn_cd_left = 15

                # Kolízie vpravo
                if multiplayer:
                    for ball in balls_right:
                        ball.update()
                        if ball.active and gk_right and ball.get_rect().colliderect(gk_right.rect):
                            gk_right.caught += 1
                            if ball.type == "gold":
                                gk_right.score += 3
                            elif ball.type == "power":
                                gk_right.score += 1
                                gk_right.activate_big()
                            else:
                                gk_right.score += 1
                            play_catch_sound(ball.type)
                            ball.active = False
                            spawn_cd_right = 15

                if time_left <= 0:
                    game_over = True
                    if sound_whistle:
                        sound_whistle.play()
                    if sound_end and not end_sound_played:
                        sound_end.play()
                        end_sound_played = True

            # Kreslenie
            draw_field(multiplayer)
            if gk_left:
                gk_left.draw()
            if gk_right:
                gk_right.draw()
            for ball in balls_left:
                ball.draw()
            for ball in balls_right:
                ball.draw()

            score_left = gk_left.score if gk_left else 0
            score_right = gk_right.score if gk_right else 0
            caught_left = gk_left.caught if gk_left else 0
            caught_right = gk_right.caught if gk_right else 0
            total_score = score_left + score_right
            total_caught = caught_left + caught_right

            if multiplayer:
                screen.blit(font.render(f"WASD: {score_left}", True, WHITE), (30, 8))
                txt = font.render(f"Šípky: {score_right}", True, WHITE)
                screen.blit(txt, (WINDOW_WIDTH - txt.get_width() - 30, 8))
                time_txt = font.render(f"{time_left}s", True, YELLOW)
                screen.blit(time_txt, (WINDOW_WIDTH // 2 - time_txt.get_width() // 2, 8))
            else:
                screen.blit(font.render(f"Skóre: {total_score}", True, WHITE), (50, 8))
                time_txt = font.render(f"Čas: {time_left}s", True, WHITE)
                screen.blit(time_txt, (WINDOW_WIDTH - time_txt.get_width() - 50, 8))

            if game_over:
                draw_end_screen(total_score, total_caught, total_balls_spawned, multiplayer,
                                score_left, score_right, caught_left, caught_right)

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()