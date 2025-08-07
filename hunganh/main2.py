# ======================= IMPORT CÁC THƯ VIỆN CẦN THIẾT =======================
import pygame
import sys
import os
import random
import time

# ======================= KHỞI TẠO PYGAME VÀ CỬA SỔ GAME ======================
pygame.init()
pygame.mixer.init()

SCREEN_WIDTH = 860
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Game Hứng Ảnh - Bước 7")

# ======================= NHẠC NỀN =======================
pygame.mixer.music.load("hunganh/assets/sounds/nhacnen_hong_nhan.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)  # Lặp vô hạn

# ======================= THƯ MỤC TÀI NGUYÊN =======================
ASSET_DIR = os.path.join("hunganh", "assets")

# ======================= LOAD HÌNH ẢNH VÀ ÂM THANH =======================
def load_image(filename):
    return pygame.image.load(os.path.join(ASSET_DIR, filename)).convert_alpha()

coin_sound = pygame.mixer.Sound(os.path.join(ASSET_DIR, "sounds", "coin.mp3"))
lose_sound = pygame.mixer.Sound(os.path.join(ASSET_DIR, "sounds", "lose.mp3"))

background_img = load_image("background1.png")
anhchinh_img = load_image("anhchinh.png")
anh1_img = load_image("anh1.png")   # Hình ảnh +10 xu
anh2_img = load_image("anh2.png")   # Hình ảnh -20 xu nếu không hứng được
anh3_img = load_image("anh3.png")   # Hình ảnh -5 xu nếu hứng trúng
giado_img = load_image("giado.png")

# ======================= SCALE KÍCH THƯỚC HÌNH ẢNH =======================
anhchinh_img = pygame.transform.scale(anhchinh_img, (100, 100))
anh1_img = pygame.transform.scale(anh1_img, (40, 40))
anh2_img = pygame.transform.scale(anh2_img, (40, 40))
anh3_img = pygame.transform.scale(anh3_img, (40, 40))
giado_img = pygame.transform.scale(giado_img, (120, 60))

# ======================= KHỞI TẠO FONT CHỮ =======================
font = pygame.font.SysFont(None, 28)

# ======================= BIẾN TOÀN CỤC CHO TIỀN VÀ CƯỢC =======================
so_du_xu = 1000
xu_cuoc = 0

# ======================= TẠO NÚT CƯỢC VÀ CHƠI =======================
btn_cuoc_100 = pygame.Rect(20, 80, 100, 30)
btn_cuoc_300 = pygame.Rect(140, 80, 100, 30)
btn_cuoc_all = pygame.Rect(260, 80, 100, 30)
btn_play = pygame.Rect(380, 80, 100, 30)
btn_replay = pygame.Rect(SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 40, 160, 40)

# ======================= THỜI GIAN CHƠI MỖI LƯỢT =======================
THOI_GIAN_CHOI = 30

# ======================= HÀM KHỞI TẠO LẠI TRẠNG THÁI =======================
def khoi_tao_luot_choi():
    global anhchinh_rect, giado_rect, falling_objects, hieu_ung_xu
    global speed, direction, giado_speed
    global da_bat_dau, chon_cuoc, game_over
    global start_time, next_fall_time, thong_bao_text, xu_cuoc

    # Tọa độ và hướng di chuyển
    anhchinh_rect = anhchinh_img.get_rect(topleft=(0, SCREEN_HEIGHT // 2 - 50))
    giado_rect = giado_img.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 20))

    speed = 3
    direction = 1
    giado_speed = 6

    falling_objects = []     # Danh sách ảnh rơi
    hieu_ung_xu = []         # Danh sách hiệu ứng xu (+10, -20...)

    da_bat_dau = False
    chon_cuoc = False
    game_over = False
    thong_bao_text = ""
    xu_cuoc = 0

    start_time = 0
    next_fall_time = 0

# ======================= KHỞI TẠO TRÒ CHƠI BAN ĐẦU =======================
khoi_tao_luot_choi()
clock = pygame.time.Clock()
running = True

# ======================= HÀM RESET KHI NEW GAME =======================
def reset_game():
    global so_du_xu, anhchinh_rect, direction, anhchinh_img
    so_du_xu = 1000
    falling_objects.clear()

    direction = 1
    anhchinh_img_original = load_image("anhchinh.png")
    anhchinh_img_original = pygame.transform.scale(anhchinh_img_original, (100, 100))
    anhchinh_img = anhchinh_img_original.copy()

    anhchinh_rect.left = 0
    anhchinh_rect.top = SCREEN_HEIGHT // 2 - anhchinh_rect.height // 2
    giado_rect.midbottom = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 20)

# ======================= VÒNG LẶP CHÍNH =======================
while running:
    screen.blit(background_img, (0, 0))

    # ======= XỬ LÝ DI CHUYỂN VÀ ẢNH RƠI =======
    if da_bat_dau and not game_over:
        # Di chuyển ảnh chính trái/phải
        anhchinh_rect.left += speed * direction
        if anhchinh_rect.right >= SCREEN_WIDTH or anhchinh_rect.left <= 0:
            direction *= -1
            anhchinh_img = pygame.transform.flip(anhchinh_img, True, False)

        # Hiển thị thời gian còn lại
        current_time = pygame.time.get_ticks()
        elapsed_time = (current_time - start_time) / 1000
        thoi_gian_con_lai = max(0, int(THOI_GIAN_CHOI - elapsed_time))
        screen.blit(font.render(f"Time: {thoi_gian_con_lai}s", True, (255, 255, 255)), (SCREEN_WIDTH - 220, 10))

        # Tốc độ rơi thay đổi theo thời gian
        if elapsed_time < 10:
            fall_interval = random.randint(1500, 3000)
        elif elapsed_time < 15:
            fall_interval = random.randint(1000, 2000)
        elif elapsed_time < 20:
            fall_interval = random.randint(700, 1500)
        else:
            fall_interval = random.randint(500, 1000)

        # Sinh ảnh rơi
        if current_time >= next_fall_time:
            img = random.choice([anh1_img, anh2_img, anh3_img])
            rect = img.get_rect(centerx=anhchinh_rect.centerx, top=anhchinh_rect.bottom)
            falling_objects.append((img, rect))
            next_fall_time = current_time + fall_interval

        # Xử lý va chạm và hiệu ứng xu
        new_falling = []
        for img, rect in falling_objects:
            rect.top += 5

            if rect.colliderect(giado_rect):
                if img == anh3_img:
                    xu_cuoc = max(0, xu_cuoc - 5)
                    lose_sound.play()
                    hieu_ung_xu.append(("-5", rect.centerx, rect.top, time.time() + 1))
                else:
                    xu_cuoc += 10
                    coin_sound.play()
                    hieu_ung_xu.append(("+10", rect.centerx, rect.top, time.time() + 1))
                continue

            if rect.top > SCREEN_HEIGHT:
                if img != anh3_img:
                    xu_cuoc -= 20
                    lose_sound.play()
                    hieu_ung_xu.append(("-20", rect.centerx, SCREEN_HEIGHT - 60, time.time() + 1))
                continue

            new_falling.append((img, rect))

        falling_objects = new_falling

        # Kiểm tra kết thúc trò chơi
        if xu_cuoc <= 0:
            thong_bao_text = "You are out of coins!"
            game_over = True
            lose_sound.play()
        elif elapsed_time >= THOI_GIAN_CHOI:
            thong_bao_text = "Time out!"
            game_over = True
            coin_sound.play()

    # ======= DI CHUYỂN GIÁ ĐỠ BẰNG PHÍM MŨI TÊN =======
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        giado_rect.left -= giado_speed
    if keys[pygame.K_RIGHT]:
        giado_rect.left += giado_speed
    giado_rect.left = max(0, min(giado_rect.left, SCREEN_WIDTH - giado_rect.width))

    # ======= VẼ HÌNH ẢNH =======
    screen.blit(anhchinh_img, anhchinh_rect.topleft)
    for obj in falling_objects:
        screen.blit(obj[0], obj[1].topleft)
    screen.blit(giado_img, giado_rect.topleft)

    # ======= VẼ HIỆU ỨNG XU =======
    for fx in hieu_ung_xu[:]:
        text, x, y, end_time = fx
        if time.time() > end_time:
            hieu_ung_xu.remove(fx)
        else:
            offset = int((end_time - time.time()) * 40)
            color = (0, 255, 0) if "+" in text else (255, 0, 0)
            screen.blit(font.render(text, True, color), (x, y - offset))

    # ======= VẼ THÔNG TIN VÀ NÚT CƯỢC =======
    screen.blit(font.render(f"Balance: {so_du_xu}", True, (255, 255, 0)), (10, 10))
    screen.blit(font.render(f"Number of coins to play: {xu_cuoc}", True, (255, 255, 255)), (10, 40))

    pygame.draw.rect(screen, (200, 0, 0), btn_cuoc_100)
    pygame.draw.rect(screen, (0, 150, 0), btn_cuoc_300)
    pygame.draw.rect(screen, (0, 0, 200), btn_cuoc_all)
    pygame.draw.rect(screen, (255, 255, 0) if chon_cuoc else (100, 100, 100), btn_play)

    screen.blit(font.render("Bet 100", True, (255, 255, 255)), (btn_cuoc_100.x + 10, btn_cuoc_100.y + 5))
    screen.blit(font.render("Bet 300", True, (255, 255, 255)), (btn_cuoc_300.x + 10, btn_cuoc_300.y + 5))
    screen.blit(font.render("Bet ALL", True, (255, 255, 255)), (btn_cuoc_all.x + 10, btn_cuoc_all.y + 5))
    screen.blit(font.render("PLAY", True, (0, 0, 0)), (btn_play.x + 25, btn_play.y + 5))

    # ======= THÔNG BÁO KẾT THÚC GAME =======
    if game_over:
        tb_surface = font.render(thong_bao_text, True, (255, 255, 255))
        tb_rect = tb_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(tb_surface, tb_rect)
        pygame.draw.rect(screen, (255, 255, 255), btn_replay)
        text_surface = font.render("NEW GAME", True, (0, 0, 0))
        text_rect = text_surface.get_rect(center=btn_replay.center)
        screen.blit(text_surface, text_rect)

    # ======= XỬ LÝ SỰ KIỆN CHUỘT =======
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            if not da_bat_dau and not game_over:
                if btn_cuoc_100.collidepoint(mx, my) and so_du_xu >= 100:
                    xu_cuoc = 100
                    chon_cuoc = True
                elif btn_cuoc_300.collidepoint(mx, my) and so_du_xu >= 300:
                    xu_cuoc = 300
                    chon_cuoc = True
                elif btn_cuoc_all.collidepoint(mx, my) and so_du_xu > 0:
                    xu_cuoc = so_du_xu
                    chon_cuoc = True

                elif btn_play.collidepoint(mx, my) and chon_cuoc:
                    if so_du_xu >= xu_cuoc:
                        so_du_xu -= xu_cuoc
                        da_bat_dau = True
                        game_over = False
                        start_time = pygame.time.get_ticks()
                        next_fall_time = start_time + random.randint(1000, 2000)

            if game_over and btn_replay.collidepoint(mx, my):
                if xu_cuoc > 0:
                    so_du_xu += xu_cuoc
                khoi_tao_luot_choi()

    # ======= CẬP NHẬT MÀN HÌNH =======
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
