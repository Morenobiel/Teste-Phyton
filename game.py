import random
from pygame import Rect
from pgzero.actor import Actor
import pgzrun
import pygame  

# Window size
WIDTH = 800
HEIGHT = 600

# Game states
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game_over"
STATE_VICTORY = "victory"
STATE_FINAL_VICTORY = "final_victory"

# Globals
game_state = STATE_MENU
music_on = True
current_level = 1  


def load_animation_frames(prefix, count):
    return [f"{prefix}{i}" for i in range(1, count + 1)]


class AnimatedSprite:
    def __init__(self, frame_names, pos=(0, 0), fps=6):
        self.frame_names = frame_names[:]
        self.actor = Actor(self.frame_names[0], pos=pos)
        self.frame_index = 0
        self.fps = fps
        self.time_per_frame = 1.0 / fps
        self._acc = 0.0

    def update(self, dt):
        self._acc += dt
        if self._acc >= self.time_per_frame:
            self._acc -= self.time_per_frame
            self.frame_index = (self.frame_index + 1) % len(self.frame_names)
            self.actor.image = self.frame_names[self.frame_index]

    def draw(self):
        self.actor.draw()

    @property
    def rect(self):
        return self.actor.rect


class Hero:
    def __init__(self, pos):
        self.idle_frames = load_animation_frames("hero_idle", 2)
        self.walk_frames = load_animation_frames("hero_walk", 2)
        self.animation = AnimatedSprite(self.idle_frames, pos=pos, fps=6)
        self.speed = 200
        self.vy = 0.0
        self.on_ground = False
        self.jump_strength = -350
        self.width = self.animation.actor.width
        self.height = self.animation.actor.height
        self.facing = "right"

    def update(self, dt, platforms):
        dx = 0
        if keyboard.left:
            dx -= self.speed * dt
            self.facing = "left"
        if keyboard.right:
            dx += self.speed * dt
            self.facing = "right"

        self.animation.actor.x += dx
        self.vy += 900 * dt
        self.animation.actor.y += self.vy * dt

        self.on_ground = False
        hero_rect = Rect(self.animation.actor.left, self.animation.actor.top,
                         self.width, self.height)
        for plat in platforms:
            if hero_rect.colliderect(plat.rect):
                if self.vy >= 0 and hero_rect.bottom - plat.rect.top < 40:
                    self.animation.actor.y = plat.rect.top - self.height / 2
                    self.vy = 0
                    self.on_ground = True

        if keyboard.space and self.on_ground:
            self.vy = self.jump_strength
            try:
                sounds.jump.play()
            except:
                pass

        if abs(dx) > 0.1:
            self.animation.frame_names = self.walk_frames
        else:
            self.animation.frame_names = self.idle_frames

        self.animation.update(dt)
        self.animation.actor.x = max(self.width / 2, min(WIDTH - self.width / 2, self.animation.actor.x))

    def draw(self):
        self.animation.draw()


class Enemy:
    def __init__(self, pos, patrol_min_x, patrol_max_x):
        self.idle_frames = load_animation_frames("enemy_idle", 2)
        self.walk_frames = load_animation_frames("enemy_walk", 2)
        self.animation = AnimatedSprite(self.idle_frames, pos=pos, fps=6)
        self.patrol_min_x = patrol_min_x
        self.patrol_max_x = patrol_max_x
        self.speed = random.uniform(60, 120)
        self.direction = random.choice([-1, 1])
        self.pause_time = 0.0

    def update(self, dt):
        if self.pause_time > 0:
            self.pause_time -= dt
            self.animation.frame_names = self.idle_frames
        else:
            self.animation.actor.x += self.direction * self.speed * dt
            self.animation.frame_names = self.walk_frames
            if self.animation.actor.x < self.patrol_min_x:
                self.animation.actor.x = self.patrol_min_x
                self.direction = 1
                self.pause_time = 0.3
            if self.animation.actor.x > self.patrol_max_x:
                self.animation.actor.x = self.patrol_max_x
                self.direction = -1
                self.pause_time = 0.3
        self.animation.update(dt)

    def draw(self):
        self.animation.draw()


class Platform:
    def __init__(self, x, y, width, height):
        self.rect = Rect(x, y, width, height)

    def draw(self):
        screen.draw.filled_rect(self.rect, (100, 60, 30))


class Button:
    def __init__(self, image_name, pos):
        self.actor = Actor(image_name, pos=pos)

    def draw(self):
        self.actor.draw()

    def clicked(self, mouse_pos):
        return self.actor.collidepoint(mouse_pos)


# MENU & GAME SETUP
background = Actor("background", pos=(WIDTH // 2, HEIGHT // 2))
button_start = Button("button_start", pos=(WIDTH // 2, HEIGHT // 2 - 30))
button_music_on = Button("button_music_on", pos=(WIDTH // 20, HEIGHT // 2 - 250))
button_music_off = Button("button_music_off", pos=(WIDTH // 20, HEIGHT // 2 - 250))
button_exit = Button("button_exit", pos=(WIDTH // 1.1, HEIGHT // 2 - 250))


# --- LEVELS ---
def create_level1():
    global hero, platforms, enemies, current_level
    current_level = 1
    hero = Hero(pos=(WIDTH // 2, HEIGHT - 120))
    platforms = [
        Platform(0, HEIGHT - 40, WIDTH, 40),
        Platform(105, HEIGHT - 120, 220, 20),
        Platform(400, HEIGHT - 200, 225, 20)
    ]
    enemies = [
        Enemy(pos=(200, platforms[1].rect.top - 16), patrol_min_x=120, patrol_max_x=320),
        Enemy(pos=(520, platforms[2].rect.top - 16), patrol_min_x=420, patrol_max_x=620),
    ]


def create_level2():
    global hero, platforms, enemies, current_level
    current_level = 2
    hero.animation.actor.pos = (WIDTH // 2, HEIGHT - 120)
    hero.vy = 0
    hero.on_ground = False
    platforms = [
        Platform(0, HEIGHT - 40, WIDTH, 40),
        Platform(105, HEIGHT - 120, 220, 20),
        Platform(400, HEIGHT - 200, 225, 20),
        Platform(225, HEIGHT - 280, 180, 20)
    ]
    enemies = [
        Enemy(pos=(200, platforms[1].rect.top - 16), patrol_min_x=120, patrol_max_x=320),
        Enemy(pos=(520, platforms[2].rect.top - 16), patrol_min_x=420, patrol_max_x=620),
        Enemy(pos=(300, platforms[3].rect.top - 16), patrol_min_x=250, patrol_max_x=400)
    ]


def start_music():
    if music_on:
        try:
            music.play("bg_music")
            music.set_volume(0.5)
        except:
            pass


def stop_music():
    music.stop()


def reset_game():
    global game_state
    create_level1()
    game_state = STATE_PLAYING


def reset_next_level():
    global game_state
    if current_level == 1:
        create_level2()
        game_state = STATE_PLAYING
    else:
        game_state = STATE_FINAL_VICTORY


create_level1()


# --- DRAW ---
def draw():
    screen.clear()
    if game_state == STATE_MENU:
        background.draw()
        screen.draw.text("Simple Platformer", center=(WIDTH // 2, 100), fontsize=48, color="white")
        button_start.draw()
        if music_on:
            button_music_on.draw()
        else:
            button_music_off.draw()
        button_exit.draw()

    elif game_state == STATE_PLAYING:
        background.draw()
        for plat in platforms:
            plat.draw()
        hero.draw()
        for e in enemies:
            e.draw()
       
        screen.draw.text(f"LEVEL {current_level}", topright=(WIDTH - 20, 20), fontsize=36, color="yellow")

    elif game_state == STATE_GAME_OVER:
        background.draw()
        screen.draw.text("Game Over", center=(WIDTH // 2, HEIGHT // 2 - 40), fontsize=64, color="red")
        screen.draw.text("Click to return to menu", center=(WIDTH // 2, HEIGHT // 2 + 40), fontsize=28)

    elif game_state == STATE_VICTORY:
        background.draw()
        screen.draw.text(f"Level {current_level} Complete!", center=(WIDTH // 2, HEIGHT // 2 - 40), fontsize=64, color="yellow")
        screen.draw.text("Click to next level or hold Shift for menu", center=(WIDTH // 2, HEIGHT // 2 + 40), fontsize=28)

    elif game_state == STATE_FINAL_VICTORY:
        background.draw()
        screen.draw.text("Congratulations! Game completed!",center=(WIDTH // 2, HEIGHT // 2 - 40), fontsize=52, color="lime")
        screen.draw.text("Clique para voltar ao menu principal", center=(WIDTH // 2, HEIGHT // 2 + 40), fontsize=28)


# --- UPDATE ---
def update(dt):
    global game_state
    if game_state == STATE_PLAYING:
        hero.update(dt, platforms)
        for e in enemies:
            e.update(dt)

        for e in enemies[:]:
            if hero.animation.actor.colliderect(e.animation.actor):
                hero_rect = hero.animation.actor
                enemy_rect = e.animation.actor
                is_stomping = hero.vy > 0 and (hero_rect.bottom - enemy_rect.top) < 25 and hero_rect.centery < enemy_rect.centery
                if is_stomping:
                    try:
                        sounds.stomp.play()
                    except:
                        pass
                    enemies.remove(e)
                    hero.vy = hero.jump_strength / 2
                else:
                    try:
                        sounds.hit.play()
                    except:
                        pass
                    game_state = STATE_GAME_OVER
                    stop_music()
                    break

        # check victory
        if len(enemies) == 0:
            game_state = STATE_VICTORY
            stop_music()


# --- MOUSE CLICK ---
def on_mouse_down(pos):
    global game_state, music_on
    if game_state == STATE_MENU:
        if button_start.clicked(pos):
            try:
                sounds.click.play()
            except:
                pass
            reset_game()
            start_music()
        elif (music_on and button_music_on.clicked(pos)) or (not music_on and button_music_off.clicked(pos)):
            music_on = not music_on
            try:
                sounds.click.play()
            except:
                pass
            if music_on:
                start_music()
            else:
                stop_music()
        elif button_exit.clicked(pos):
            try:
                sounds.click.play()
            except:
                pass
            exit()
    elif game_state == STATE_GAME_OVER:
        try:
            sounds.click.play()
        except:
            pass
        game_state = STATE_MENU
    elif game_state == STATE_VICTORY:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            game_state = STATE_MENU
            reset_game()
        else:
            reset_next_level()
    elif game_state == STATE_FINAL_VICTORY:
        game_state = STATE_MENU


# Preload sounds
try:
    sounds.jump
    sounds.hit
    sounds.click
    sounds.stomp
except Exception:
    import types
    sounds.jump = types.SimpleNamespace(play=lambda: None)
    sounds.hit = types.SimpleNamespace(play=lambda: None)
    sounds.click = types.SimpleNamespace(play=lambda: None)
    sounds.stomp = types.SimpleNamespace(play=lambda: None)

pgzrun.go()
