import pygame
import random

WIDTH = 1280
HEIGHT = 720
FPS = 60
HOUR_LENGTH = 15000      # milliseconds per in-game hour, full night (15000 is 90 seconds,, for testing 7500)
POWER_DRAIN = 0.25      # % of drain per thing used during the night
CLOCK_LABELS = ["12 AM", "1 AM", "2 AM", "3 AM", "4 AM", "5 AM", "6 AM"]

# the connecting rooms for the map
ROOMS = {
    "Stage": {"color": (70, 40, 90), "exits": ["Dining Hall", "Backstage"]},
    "Dining Hall": {"color": (90, 65, 40), "exits": ["Stage", "Kitchen", "West Hall", "East Hall"]},
    "Backstage": {"color": (45, 45, 55), "exits": ["Stage", "West Hall"]},
    "Kitchen": {"color": (50, 80, 80), "exits": ["Dining Hall", "East Hall"]},
    "West Hall": {"color": (45, 75, 45), "exits": ["Dining Hall", "Backstage", "Supply Closet", "Left Door"]},
    "Supply Closet": {"color": (80, 50, 50), "exits": ["West Hall"]},
    "East Hall": {"color": (45, 55, 90), "exits": ["Dining Hall", "Kitchen", "Right Door"]},
    "Left Door": {"color": (30, 30, 30), "exits": ["West Hall"]},
    "Right Door": {"color": (30, 30, 30), "exits": ["East Hall"]},
}

CAMERAS = ["Stage", "Dining Hall", "Backstage", "Kitchen", "West Hall", "Supply Closet", "East Hall"]
CAMERA_VIEW = pygame.Rect(40, 80, 1200, 440)
MONITOR_BUTTON = pygame.Rect(540, 640, 200, 50)
LEFT_DOOR_AREA = pygame.Rect(60, 120, 200, 420)
RIGHT_DOOR_AREA = pygame.Rect(1020, 120, 200, 420)
LEFT_DOOR_BUTTON = pygame.Rect(60, 560, 200, 50)
LEFT_LIGHT_BUTTON = pygame.Rect(60, 620, 200, 50)
RIGHT_DOOR_BUTTON = pygame.Rect(1020, 560, 200, 50)
RIGHT_LIGHT_BUTTON = pygame.Rect(1020, 620, 200, 50)

def camera_buttons_make():
    buttons = {}
    x = 50
    for name in CAMERAS:
        buttons[name] = pygame.Rect(x, 540, 160, 50)
        x +=  170
    return buttons

CAMERA_BUTTONS = camera_buttons_make()

class Enemy:
    def __init__(self, name, color, move_buffer):
        self.name = name
        self.color = color
        self.move_buffer = move_buffer
        self.room = "Stage"
        self.last_move = 0

    def ready_to_move(self, now):
            return now - self.last_move >= self.move_buffer
    
    def move_to_random_room(self, now):
        self.last_move = now
        self.room = random.choice(ROOMS[self.room]["exits"])

    def retreat(self, now):
            self.last_move = now
            self.room = ROOMS[self.room]["exits"][0]

    def reset(self, now):
        self.room = "Stage"
        self.last_move = now

def new_game():
    game = {
        "monitor": False,
        "game_state": "title",
        "message": "",
        "camera": "Stage",
        "left_door": False,
        "right_door": False,
        "left_light": False,
        "right_light": False,
        "power": 100.0,
        "start_time": 0,
        "enemies": [
            Enemy("Enemy1", (200, 50, 50), 7000),
            Enemy("Enemy2", (90, 90, 220), 10000)
        ],
    }
    return game

def start_game(game, now):
    game["game_state"] = "playing"
    game["message"] = ""
    game["start_time"] = now
    game["power"] = 100.0
    game["monitor"] = False
    game["camera"] = "Stage"
    game["left_door"] = False
    game["right_door"] = False
    game["left_light"] = False
    game["right_light"] = False
    for enemy in game["enemies"]:
        enemy.reset(now)

def lose_game(game, message):
    game["game_state"] = "you lose"
    game["message"] = message

def win_game(game):
    game["game_state"] = "win"
    game["message"] = "Power left: " + str(int(game["power"])) + "%"

def get_power_usage(game):
    usage = 1                   # passive drain
    if game["left_door"]:
        usage += 1
    if game["right_door"]:
        usage += 1
    if game["left_light"]:
        usage += 1
    if game["right_light"]:
        usage += 1
    if game["monitor"]:
        usage += 1
    return usage

def get_hour(game, now):
    hour = (now - game["start_time"]) // HOUR_LENGTH
    if hour > 6:
        hour = 6
    return hour

def update_game(game, now, dt):
    game["power"] -= get_power_usage(game) * POWER_DRAIN * dt
    if game["power"] <= 0:
        game["power"] = 0
        lose_game(game, "VRRRRR... The lights went out...")
        return

    update_enemies(game, now)
    if game["game_state"] != "playing":
        return                              #someone got inside office

    if get_hour(game, now) >= 6:
        win_game(game)

def update_enemies(game, now):
    for enemy in game["enemies"]:
        if not enemy.ready_to_move(now):
            continue    
        if enemy.room == "Left Door":
            if game["left_door"]:
                enemy.retreat(now)
            else:
                lose_game(game, enemy.name + " entered through left door")
                return
        elif enemy.room == "Right Door":
            if game["right_door"]:
                enemy.retreat(now)
            else:
                lose_game(game, enemy.name + " entered through right door")
                return
        else:
            enemy.move_to_random_room(now)

def draw_text(screen, font, text, x, y, color=(255, 255, 255)):
    image = font.render(text, True, color)
    screen.blit(image, (x, y))

def draw_button(screen, font, rect, label, active=False):
    if active:
        color = (120, 120, 40)
    else:
        color = (60, 60, 70)
    pygame.draw.rect(screen, color, rect)
    pygame.draw.rect(screen, (200, 200, 200), rect, 2)
    draw_text(screen, font, label, rect.x +10, rect.y + 15)

def draw_door(screen, area, closed):
    if closed:
        pygame.draw.rect(screen, (110, 110, 125), area)
    else:
        pygame.draw.rect(screen, (5, 5, 10), area)
    pygame.draw.rect(screen, (180, 180, 190), area, 4)

def draw_invaded(screen, font, game, door_room, area):
    for enemy in game["enemies"]:
        if enemy.room == door_room:
            pygame.draw.rect(screen, enemy.color, (area.x + 40, area.y + 100, 120, 220))
            draw_text(screen, font, enemy.name, area.x + 50, area.y + 330)

def draw_enemies_in_room(screen, font, game, room):
    x = CAMERA_VIEW.x + 100
    for enemy in game["enemies"]:
        if enemy.room == room:
            pygame.draw.rect(screen, enemy.color, (x, CAMERA_VIEW.y + 150, 100, 160))
            draw_text(screen, font, enemy.name, x, CAMERA_VIEW.y + 320)
            x += 150

def draw_office(screen, font, game):
    screen.fill((25, 25, 35))
    draw_text(screen, font, "Office", 590, 300)
    draw_door(screen, LEFT_DOOR_AREA, game["left_door"])
    draw_door(screen, RIGHT_DOOR_AREA, game["right_door"])

    if game["left_light"]:
        pygame.draw.rect(screen, (240, 230, 150), LEFT_DOOR_AREA, 8)
        if not game["left_door"]:
            draw_invaded(screen, font, game, "Left Door", LEFT_DOOR_AREA)
    if game["right_light"]:
        pygame.draw.rect(screen, (240, 230, 150), RIGHT_DOOR_AREA, 8)
        if not game["right_door"]:
            draw_invaded(screen, font, game, "Right Door", RIGHT_DOOR_AREA)

    draw_button(screen, font, LEFT_DOOR_BUTTON, "Left Door", game["left_door"])
    draw_button(screen, font, LEFT_LIGHT_BUTTON, "Left Light", game["left_light"])
    draw_button(screen, font, RIGHT_DOOR_BUTTON, "Right Door", game["right_door"])
    draw_button(screen, font, RIGHT_LIGHT_BUTTON, "Right Light", game["right_light"])

def draw_enemies(screen, font, game, room):
    x = CAMERA_VIEW.x + 100
    for enemy in game["enemies"]:
        if enemy.room == room:
            pygame.draw.rect(screen, enemy.color, (x, CAMERA_VIEW.y + 150, 100, 160))
            draw_text(screen, font, enemy.name, x, CAMERA_VIEW.y + 320)
            x += 150

def draw_cameras(screen, font, game):
    screen.fill((10, 10, 10))
    room = game["camera"]
    pygame.draw.rect(screen, ROOMS[room]["color"], CAMERA_VIEW)
    pygame.draw.rect(screen, (200, 200, 200), CAMERA_VIEW, 3)
    draw_text(screen, font, "CAM - " + room, CAMERA_VIEW.x + 20, CAMERA_VIEW.y + 15)
    draw_enemies(screen, font, game, room)

    for name, rect in CAMERA_BUTTONS.items():
        draw_button(screen, font, rect, name, name == room)

def draw_hud(screen, font, game, now):
    draw_text(screen, font, "Power: " + str(int(game["power"])) + "%", 20, 20)
    draw_text(screen, font, "Usage: " + str(get_power_usage(game)), 20, 50)
    draw_text(screen, font, CLOCK_LABELS[get_hour(game, now)], WIDTH - 120, 20)

def draw_centered_text(screen, font, text, y, color=(255, 255, 255)):
    image = font.render(text, True, color)
    rect = image.get_rect(center=(WIDTH // 2, y))
    screen.blit(image, rect)

def draw_title(screen, font, big_font, game):
    screen.fill((10, 10, 20))
    draw_centered_text(screen, big_font, "NIGHT SHIFT", 250, (220, 60, 60))
    draw_centered_text(screen, font, "Survive from 12 AM until 6 AM", 340)
    draw_centered_text(screen, font, "Press ENTER to start", 420)

def draw_end_screen(screen, font, big_font, game):
    screen.fill((10, 10, 20))
    if game["game_state"] == "win":
        draw_centered_text(screen, big_font, "6 AM - You survived!", 250, (80, 220, 100))
    else:
        draw_centered_text(screen, big_font, "GAME OVER", 250, (220, 60, 60))
    draw_centered_text(screen, font, game["message"], 340)
    draw_centered_text(screen, font, "Press ENTER to play again", 420)

def draw_game(screen, font, big_font, game, now):
    if game["game_state"] == "title":
        draw_title(screen, font, big_font, game)
    elif game["game_state"] == "playing":
        if game["monitor"]:
            draw_cameras(screen, font, game)
            label = "Close Cameras"
        else:
            draw_office(screen, font, game)
            label = "Cameras (SPACE)"
        draw_hud(screen, font, game, now)
        draw_button(screen, font, MONITOR_BUTTON, label, game["monitor"])
    else:
        draw_end_screen(screen, font, big_font, game)

def handle_click(game, pos):
    if game["game_state"] != "playing":
        return

    if MONITOR_BUTTON.collidepoint(pos):
        game["monitor"] = not game["monitor"]
    elif game["monitor"]:
        for name, rect in CAMERA_BUTTONS.items():
            if rect.collidepoint(pos):
                game["camera"] = name
    else:
        if LEFT_DOOR_BUTTON.collidepoint(pos):
            game["left_door"] = not game["left_door"]
        elif LEFT_LIGHT_BUTTON.collidepoint(pos):
            game["left_light"] = not game["left_light"]
        elif RIGHT_DOOR_BUTTON.collidepoint(pos):
            game["right_door"] = not game["right_door"]
        elif RIGHT_LIGHT_BUTTON.collidepoint(pos):
            game["right_light"] = not game["right_light"]

def handle_key(game, key, now):
    if game["game_state"] == "playing":
        if key == pygame.K_SPACE:
            game["monitor"] = not game["monitor"]
    elif key == pygame.K_RETURN:
        start_game(game, now)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Night Shift")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 30)
    big_font = pygame.font.SysFont(None, 96)
    game = new_game()
    running = True
    while running:
        dt = clock.tick(FPS) / 1000
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                handle_key(game, event.key, now)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                handle_click(game, event.pos)

        if game["game_state"] == "playing":
            update_game(game, now, dt)

        draw_game(screen, font, big_font, game, now)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
            