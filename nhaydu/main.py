import pygame
import sys
import random
import time
import math
import os
import csv

# Lưu lịch sử chơi
def save_history(ket_qua, so_xu):
    os.makedirs("nhaydu", exist_ok=True)
    history_file = "nhaydu/lich_su_choi.csv"
    with open(history_file, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), ket_qua, so_xu])

# Hàm hiển thị lịch sử
def draw_history(screen, font):
    history_file = "nhaydu/lich_su_choi.csv"
    if not os.path.exists(history_file):
        return

    pygame.draw.rect(screen, (0, 0, 0), (200, 100, 400, 400))
    pygame.draw.rect(screen, (255, 255, 255), (200, 100, 400, 400), 3)
    title = font.render("HISTORY", True, (255, 255, 0))
    screen.blit(title, (400 - title.get_width() // 2, 110))

    with open(history_file, "r", encoding="utf-8") as file:
        reader = list(csv.reader(file))[-8:]
        for idx, row in enumerate(reversed(reader)):
            time_text, ket_qua, so_xu = row
            line = f"{time_text} | {ket_qua} | {so_xu} xu"
            entry = font.render(line, True, (255, 255, 255))
            screen.blit(entry, (210, 150 + idx * 30))

pygame.init()

pygame.mixer.music.load("nhaydu/thienlyoi.mp3")
pygame.mixer.music.play(-1)
pygame.mixer.music.set_volume(0.3)

screen_width, screen_height = 1000, 800
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Game J99-2")

background_image = pygame.image.load("nhaydu/background_dom.jpg")
background_image = pygame.transform.scale(background_image, (screen_width, screen_height))

second_image = pygame.image.load("nhaydu/domdom.png")
second_image = pygame.transform.scale(second_image, (120, 120))

explosion1 = pygame.image.load("nhaydu/no1.png")
explosion2 = pygame.image.load("nhaydu/no2.png")
explosion1 = pygame.transform.scale(explosion1, (120, 120))
explosion2 = pygame.transform.scale(explosion2, (140, 140))

du_image = pygame.image.load("nhaydu/Baby.png")
du_image = pygame.transform.scale(du_image, (60, 60))

pygame.mixer.init()
explosion_sound = pygame.mixer.Sound("nhaydu/huge-explosion-87823.mp3")

font = pygame.font.SysFont(None, 30)
big_font = pygame.font.SysFont(None, 60)

button_rect = pygame.Rect(30, 70, 150, 40)
button_color = (0, 120, 220)
button_text = font.render("RUN!", True, (255, 255, 255))

menu_button_rect = pygame.Rect(700, 10, 80, 40)
menu_button_text = font.render("History", True, (255, 255, 255))
show_history = False

bet_buttons = {
    100: pygame.Rect(30, 115, 100, 35),
    200: pygame.Rect(30, 160, 100, 35),
    500: pygame.Rect(30, 205, 100, 35),
    'all': pygame.Rect(30, 250, 100, 35),
    'cancel': pygame.Rect(30, 295, 100, 35),
}

jump_button_rect = pygame.Rect(180, 70, 100, 40)
jump_button_text = font.render("JUMP!", True, (255, 255, 255))

balance = 1000
current_bet = 0
original_bet = 0
buttons_locked = False
bet_bonus_time = None
bonus_given = False
last_bonus_time = None
jumped = False
show_bonus_effect = False
show_loss_effect = False
bonus_effect_time = 0
is_jumping = False

start_x, start_y = int(screen_width * 0.2), int(screen_height * 0.7)
end_x, end_y = int(screen_width * 0.5), int(screen_height * 0.3)
current_x, current_y = start_x, start_y
is_moving = False
step_count = 0
steps = 80
dx = (end_x - start_x) / steps
dy = (end_y - start_y) / steps

bg_scroll_active = False
bg_x = 0
bg_speed = 2

explosion_timer_started = False
explosion_trigger_time = 0
explosion_start_time = 0
exploded = False
explosion_frame = 0

explosion_occur_time = 0
show_end_message = False
show_start_message = False

du_x = du_y = du_dx = du_dy = 0
du_target_x = int(screen_width * 0.35)
du_target_y = int(screen_height * 0.8)

clock = pygame.time.Clock()

def reset_game():
    global current_x, current_y, is_moving, step_count, bg_scroll_active, bg_x
    global explosion_timer_started, explosion_trigger_time, exploded, explosion_frame
    global show_end_message, show_start_message, explosion_occur_time
    global bonus_given, bet_bonus_time, last_bonus_time, jumped, show_bonus_effect, show_loss_effect
    global is_jumping, du_x, du_y, du_dx, du_dy, buttons_locked

    current_x = start_x
    current_y = start_y
    is_moving = False
    step_count = 0
    bg_scroll_active = False
    bg_x = 0
    explosion_timer_started = False
    explosion_trigger_time = 0
    exploded = False
    explosion_frame = 0
    show_end_message = False
    show_start_message = False
    explosion_occur_time = 0
    bonus_given = False
    bet_bonus_time = None
    last_bonus_time = None
    jumped = False
    show_bonus_effect = False
    show_loss_effect = False
    is_jumping = False
    du_x = du_y = du_dx = du_dy = 0
    buttons_locked = False

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if menu_button_rect.collidepoint(event.pos):
                show_history = not show_history

            if not buttons_locked and button_rect.collidepoint(event.pos):
                if current_bet > 0:
                    original_bet = current_bet
                    reset_game()
                    is_moving = True
                    buttons_locked = True

            if jump_button_rect.collidepoint(event.pos) and bg_scroll_active and not exploded and not jumped:
                jumped = True
                is_jumping = True
                du_x = current_x
                du_y = current_y
                dist = max(1, math.hypot(du_target_x - du_x, du_target_y - du_y))
                speed = 5
                du_dx = speed * (du_target_x - du_x) / dist
                du_dy = speed * (du_target_y - du_y) / dist

                if not bonus_given:
                    bonus = current_bet - original_bet
                    balance += original_bet + bonus
                    save_history("WIN", bonus)
                    show_bonus_effect = True
                    bonus_effect_time = time.time()
                    current_bet = 0
                    bonus_given = True

            for amount, rect in bet_buttons.items():
                if not buttons_locked and rect.collidepoint(event.pos):
                    if amount == 'cancel':
                        balance += current_bet
                        current_bet = 0
                    elif amount == 'all':
                        balance += current_bet
                        current_bet = balance
                        balance = 0
                    else:
                        balance += current_bet
                        if balance >= amount:
                            balance -= amount
                            current_bet = amount
                        else:
                            current_bet = 0

    if is_moving and step_count < steps:
        current_x += dx
        current_y += dy
        step_count += 1
    elif step_count >= steps and not bg_scroll_active:
        is_moving = False
        bg_scroll_active = True
        explosion_trigger_time = random.randint(3, 10)
        explosion_start_time = time.time()
        explosion_timer_started = True
        bet_bonus_time = time.time()
        last_bonus_time = time.time()

    if bg_scroll_active:
        bg_x -= bg_speed
        if bg_x <= -screen_width:
            bg_x = 0

    if bg_scroll_active and current_bet > 0 and not jumped and not exploded and last_bonus_time:
        if time.time() - last_bonus_time >= 1:
            current_bet = int(current_bet * 1.1)
            last_bonus_time = time.time()

    if explosion_timer_started and not exploded:
        if time.time() - explosion_start_time >= explosion_trigger_time:
            exploded = True
            explosion_frame = 0
            explosion_occur_time = time.time()
            explosion_sound.play()
            if not jumped:
                save_history("LOSE", 0)
                current_bet = 0
                show_loss_effect = True
                bonus_effect_time = time.time()

    screen.blit(background_image, (bg_x, 0))
    screen.blit(background_image, (bg_x + screen_width, 0))

    pygame.draw.rect(screen, button_color, button_rect)
    screen.blit(button_text, (button_rect.x + 20, button_rect.y + 8))

    pygame.draw.rect(screen, (100, 180, 0), jump_button_rect)
    screen.blit(jump_button_text, (jump_button_rect.x + 20, jump_button_rect.y + 8))

    pygame.draw.rect(screen, (50, 50, 150), menu_button_rect)
    screen.blit(menu_button_text, (menu_button_rect.x + 5, menu_button_rect.y + 10))

    for amount, rect in bet_buttons.items():
        label = "Cancel" if amount == 'cancel' else ("ALL" if amount == 'all' else f"Bet {amount}")
        pygame.draw.rect(screen, (180, 100, 0), rect)
        text = font.render(label, True, (255, 255, 255))
        screen.blit(text, (rect.x + 5, rect.y + 5))

    screen.blit(font.render(f"Balance: {balance} coin", True, (255, 255, 0)), (10, 10))
    screen.blit(font.render(f"Bet: {current_bet} coin", True, (255, 255, 0)), (10, 40))

    if exploded:
        if explosion_frame < 15:
            screen.blit(explosion1, (current_x - 10, current_y - 10))
        elif explosion_frame < 30:
            screen.blit(explosion2, (current_x - 20, current_y - 20))
        explosion_frame += 1
        if time.time() - explosion_occur_time >= 4:
            reset_game()
    else:
        screen.blit(second_image, (current_x, current_y))

    if is_jumping:
        du_x += du_dx
        du_y += du_dy
        screen.blit(du_image, (du_x, du_y))
        if abs(du_x - du_target_x) < 10 and abs(du_y - du_target_y) < 10:
            is_jumping = False

    if (show_bonus_effect or show_loss_effect) and time.time() - bonus_effect_time < 0.5:
        color = (0, 255, 0) if show_bonus_effect else (255, 0, 0)
        msg = "+ Coins received!" if show_bonus_effect else "- Coin is lost!"
        effect_text = big_font.render(msg, True, color)
        screen.blit(effect_text, (screen_width // 2 - effect_text.get_width() // 2, 50))

    if show_history:
        draw_history(screen, font)

    pygame.display.update()

pygame.quit()
sys.exit()
