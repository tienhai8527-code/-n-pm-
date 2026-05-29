import pygame
import sys
import math
import random
import os

# ── Khởi tạo ──────────────────────────────────────────────────────────────────
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 900, 600
FPS = 60

# ── Màu sắc ───────────────────────────────────────────────────────────────────
COURT_GREEN   = (100, 190, 60)
COURT_DARK    = (80,  160, 45)
COURT_BORDER  = (30,  30,  30)
LINE_WHITE    = (255, 255, 255)
NEON_CYAN     = (0,   240, 255)
NEON_PINK     = (255,  30, 120)
NEON_WHITE    = (220, 235, 255)
GLOW_CYAN     = (0,   180, 200,  60)
GLOW_PINK     = (200,  20, 100,  60)
NET_COLOR     = (255, 255, 255)
BALL_COLOR    = (255, 240, 180)
SCORE_BG      = (14,   18,  32)
GOLD          = (255, 210,  60)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("bóng bàn")

current_path = os.path.dirname(__file__)

# ── Icon ──────────────────────────────────────────────────────────────────────
try:
    icon_path = os.path.join(current_path, 'do.png.jpg')
    icon = pygame.image.load(icon_path)
    pygame.display.set_icon(icon)
except Exception as e:
    print(f"Không load được icon: {e}")

clock = pygame.time.Clock()

# ── Hằng số game ──────────────────────────────────────────────────────────────
PADDLE_W, PADDLE_H = 14, 90
BALL_R             = 10
PADDLE_SPEED       = 6
BALL_SPEED_INIT    = 5.5
MAX_SCORE          = 7
AI_SPEED           = 4.5

MARGIN_X = 30
MARGIN_Y = 70

# ── Load ảnh nền sân ──────────────────────────────────────────────────────────
def load_court_bg(filename):
    try:
        path = os.path.join(current_path, filename)
        img  = pygame.image.load(path).convert()
        img  = pygame.transform.scale(img, (WIDTH, HEIGHT))
        print(f"Load ảnh nền thành công: {filename}")
        return img
    except Exception as e:
        print(f"Không load được ảnh nền '{filename}': {e}")
        return None

# ──────────────────────────────────────────────────────────────────────────────
#  ĐỔI TÊN FILE ẢNH SÂN CỦA BẠN Ở ĐÂY
#  Đặt file ảnh cùng thư mục với g1.py
#  Ví dụ: "san.png", "san.jpg", "background.jpg" ...
# ──────────────────────────────────────────────────────────────────────────────
COURT_BG_IMAGE = load_court_bg("san.png")

# ── Load ảnh vợt ──────────────────────────────────────────────────────────────
PADDLE_IMG_W = 40
PADDLE_IMG_H = 95

try:
    raw_p1 = pygame.image.load(os.path.join(current_path, "do.png.jpg")).convert_alpha()
    paddle_img_p1 = pygame.transform.rotate(raw_p1, 90)
    paddle_img_p1 = pygame.transform.scale(paddle_img_p1, (PADDLE_IMG_W, PADDLE_IMG_H))
except Exception as e:
    print(f"Không load được ảnh P1: {e}")
    paddle_img_p1 = None

try:
    raw_p2 = pygame.image.load(os.path.join(current_path, "xanh.png.jpg")).convert_alpha()
    paddle_img_p2 = pygame.transform.rotate(raw_p2, -90)
    paddle_img_p2 = pygame.transform.flip(paddle_img_p2, True, False)
    paddle_img_p2 = pygame.transform.scale(paddle_img_p2, (PADDLE_IMG_W, PADDLE_IMG_H))
except Exception as e:
    print(f"Không load được ảnh P2: {e}")
    paddle_img_p2 = None

# ── Font ──────────────────────────────────────────────────────────────────────
try:
    font_big   = pygame.font.SysFont("consolas", 72, bold=True)
    font_med   = pygame.font.SysFont("consolas", 32, bold=True)
    font_small = pygame.font.SysFont("consolas", 20)
    font_title = pygame.font.SysFont("consolas", 48, bold=True)
except:
    font_big   = pygame.font.Font(None, 80)
    font_med   = pygame.font.Font(None, 36)
    font_small = pygame.font.Font(None, 22)
    font_title = pygame.font.Font(None, 52)

# ── Hiệu ứng âm thanh ────────────────────────────────────────────────────────
def make_beep(freq=440, ms=40, vol=0.3):
    sr  = 44100
    n   = int(sr * ms / 1000)
    buf = bytes([
        int(127 + 127 * math.sin(2 * math.pi * freq * i / sr))
        for i in range(n)
    ])
    sound = pygame.mixer.Sound(buffer=buf)
    sound.set_volume(vol)
    return sound

try:
    SFX_PADDLE = make_beep(520, 35, 0.35)
    SFX_WALL   = make_beep(300, 30, 0.25)
    SFX_SCORE  = make_beep(200, 200, 0.4)
    SFX_WIN    = make_beep(660, 400, 0.45)
except:
    SFX_PADDLE = SFX_WALL = SFX_SCORE = SFX_WIN = None

def play(sfx):
    if sfx:
        sfx.play()

# ── Vẽ nền sân ────────────────────────────────────────────────────────────────
def draw_bg(surf):
    court_rect = pygame.Rect(MARGIN_X, MARGIN_Y,
                              WIDTH  - MARGIN_X * 2,
                              HEIGHT - MARGIN_Y - MARGIN_X)
    if COURT_BG_IMAGE is not None:
        # Dùng ảnh tự chọn
        surf.blit(COURT_BG_IMAGE, (0, 0))
        # Làm tối nhẹ vùng sân để bóng/vợt dễ nhìn hơn
        overlay = pygame.Surface((court_rect.width, court_rect.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 50))
        surf.blit(overlay, (MARGIN_X, MARGIN_Y))
        pygame.draw.rect(surf, LINE_WHITE, court_rect, 3)
    else:
        # Fallback: sân cỏ mặc định nếu không có ảnh
        surf.fill(COURT_BORDER)
        pygame.draw.rect(surf, COURT_GREEN, court_rect)
        cx = WIDTH  // 2
        cy = HEIGHT // 2
        pygame.draw.rect(surf, LINE_WHITE, court_rect, 4)
        pygame.draw.rect(surf, LINE_WHITE,
                         (MARGIN_X, cy - 3, WIDTH - MARGIN_X * 2, 5))
        pygame.draw.circle(surf, LINE_WHITE, (cx, cy), 55, 3)
        pygame.draw.circle(surf, LINE_WHITE, (cx, cy), 5)

# ── Lưới giữa sân ─────────────────────────────────────────────────────────────
def draw_net(surf):
    seg_h, gap = 14, 8
    x = WIDTH // 2 - 2
    y = MARGIN_Y
    while y < HEIGHT - MARGIN_X:
        pygame.draw.rect(surf, NET_COLOR, (x, y, 4, seg_h), border_radius=2)
        y += seg_h + gap

# ── Lớp Paddle ────────────────────────────────────────────────────────────────
class Paddle:
    def __init__(self, x, y, color, glow):
        self.rect  = pygame.Rect(x, y, PADDLE_W, PADDLE_H)
        self.color = color
        self.glow  = glow
        self.score = 0

    def draw(self, surf, img=None):
        gs = pygame.Surface((PADDLE_IMG_W + 30, PADDLE_IMG_H + 30), pygame.SRCALPHA)
        pygame.draw.rect(gs, (*self.glow[:3], 80),
                         (0, 0, PADDLE_IMG_W + 30, PADDLE_IMG_H + 30), border_radius=20)
        surf.blit(gs, (self.rect.x - 15, self.rect.y - 15))

        if img is not None:
            img_rect = img.get_rect()
            img_rect.centerx = self.rect.centerx
            img_rect.centery = self.rect.centery
            surf.blit(img, img_rect)
        else:
            pygame.draw.rect(surf, self.color, self.rect, border_radius=7)
            hl = pygame.Surface((4, PADDLE_H // 2), pygame.SRCALPHA)
            hl.fill((255, 255, 255, 90))
            surf.blit(hl, (self.rect.x + 3, self.rect.y + 8))

    def move_up(self, top_limit=None):
        top = top_limit if top_limit is not None else MARGIN_Y
        self.rect.y = max(top, self.rect.y - PADDLE_SPEED)

    def move_down(self, bottom_limit=None):
        bottom = bottom_limit if bottom_limit is not None else HEIGHT - MARGIN_X - PADDLE_H
        self.rect.y = min(bottom, self.rect.y + PADDLE_SPEED)

    def move_left(self, left_limit):
        self.rect.x = max(left_limit, self.rect.x - PADDLE_SPEED)

    def move_right(self, right_limit):
        self.rect.x = min(right_limit, self.rect.x + PADDLE_SPEED)

# ── Lớp Ball ──────────────────────────────────────────────────────────────────
class Ball:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x     = WIDTH  // 2
        self.y     = HEIGHT // 2
        angle      = random.uniform(-0.6, 0.6)
        dirx       = random.choice([-1, 1])
        self.vx    = dirx * BALL_SPEED_INIT * math.cos(angle)
        self.vy    = BALL_SPEED_INIT * math.sin(angle)
        self.trail = []

    @property
    def rect(self):
        return pygame.Rect(self.x - BALL_R, self.y - BALL_R,
                           BALL_R * 2, BALL_R * 2)

    def update(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 18:
            self.trail.pop(0)
        self.x += self.vx
        self.y += self.vy

    def bounce_wall(self):
        top    = MARGIN_Y + BALL_R
        bottom = HEIGHT - MARGIN_X - BALL_R
        if self.y <= top:
            self.y  = top
            self.vy = abs(self.vy)
            play(SFX_WALL)
        if self.y >= bottom:
            self.y  = bottom
            self.vy = -abs(self.vy)
            play(SFX_WALL)

    def bounce_paddle(self, paddle):
        if self.rect.colliderect(paddle.rect):
            rel   = (self.y - paddle.rect.centery) / (PADDLE_H / 2)
            rel   = max(-0.9, min(0.9, rel))
            speed = math.hypot(self.vx, self.vy) * 1.05
            speed = min(speed, 18)
            angle = rel * 1.1
            dirx  = 1 if self.vx < 0 else -1
            self.vx = dirx * speed * math.cos(angle)
            self.vy = speed * math.sin(angle)
            if dirx == 1:
                self.x = paddle.rect.right + BALL_R + 1
            else:
                self.x = paddle.rect.left  - BALL_R - 1
            play(SFX_PADDLE)
            return True
        return False

    def draw(self, surf):
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(180 * i / max(len(self.trail), 1))
            r     = max(2, BALL_R * i // max(len(self.trail), 1))
            ts    = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(ts, (255, 220, 80, alpha), (r + 1, r + 1), r)
            surf.blit(ts, (tx - r - 1, ty - r - 1))
        gs = pygame.Surface((BALL_R * 5, BALL_R * 5), pygame.SRCALPHA)
        pygame.draw.circle(gs, (255, 230, 100, 60),
                           (BALL_R * 5 // 2, BALL_R * 5 // 2), BALL_R * 2)
        surf.blit(gs, (self.x - BALL_R * 5 // 2, self.y - BALL_R * 5 // 2))
        pygame.draw.circle(surf, BALL_COLOR, (int(self.x), int(self.y)), BALL_R)
        pygame.draw.circle(surf, (255, 255, 220),
                           (int(self.x) - 3, int(self.y) - 3), 4)

# ── Bảng điểm ────────────────────────────────────────────────────────────────
def draw_scoreboard(surf, p1, p2, t, mode):
    bar = pygame.Surface((WIDTH, 58), pygame.SRCALPHA)
    bar.fill((10, 14, 28, 220))
    surf.blit(bar, (0, 0))
    pygame.draw.line(surf, NEON_CYAN, (0, 58), (WIDTH, 58), 1)

    s1 = font_big.render(str(p1.score), True, NEON_CYAN)
    surf.blit(s1, (WIDTH // 2 - 90 - s1.get_width(), 2))

    s2 = font_big.render(str(p2.score), True, NEON_PINK)
    surf.blit(s2, (WIDTH // 2 + 90, 2))

    lbl1 = font_small.render("NGUOI CHOI 1", True, NEON_CYAN)
    lbl2 = font_small.render("MAY (AI)" if mode == "ai" else "NGUOI CHOI 2", True, NEON_PINK)
    surf.blit(lbl1, (20, 20))
    surf.blit(lbl2, (WIDTH - lbl2.get_width() - 20, 20))

    div = font_med.render(":", True, NEON_WHITE)
    surf.blit(div, (WIDTH // 2 - div.get_width() // 2, 8))

    mins     = int(t) // 60
    secs     = int(t) % 60
    time_txt = font_small.render(f"{mins:02d}:{secs:02d}", True, (180, 200, 230))
    surf.blit(time_txt, (WIDTH // 2 - time_txt.get_width() // 2, 38))

# ── Màn hình chọn chế độ ─────────────────────────────────────────────────────
def draw_menu(surf, selected):
    draw_bg(surf)
    draw_net(surf)

    overlay = pygame.Surface((600, 380), pygame.SRCALPHA)
    overlay.fill((10, 14, 28, 200))
    pygame.draw.rect(overlay, NEON_CYAN, (0, 0, 600, 380), 2, border_radius=12)
    surf.blit(overlay, (WIDTH // 2 - 300, HEIGHT // 2 - 210))

    cx = WIDTH // 2

    title = font_title.render("PING PONG", True, NEON_CYAN)
    sub   = font_med.render("TENNIS  EDITION", True, NEON_PINK)
    surf.blit(title, (cx - title.get_width() // 2, 140))
    surf.blit(sub,   (cx - sub.get_width()   // 2, 195))

    col1  = GOLD if selected == 0 else NEON_WHITE
    mode1 = font_med.render("[ 1 ]  1 Nguoi  vs  May (AI)", True, col1)
    surf.blit(mode1, (cx - mode1.get_width() // 2, 268))
    hint1 = font_small.render("W/S/A/D de di chuyen", True, (150, 180, 210))
    surf.blit(hint1, (cx - hint1.get_width() // 2, 308))

    col2  = GOLD if selected == 1 else NEON_WHITE
    mode2 = font_med.render("[ 2 ]  2 Nguoi Choi", True, col2)
    surf.blit(mode2, (cx - mode2.get_width() // 2, 348))
    hint2 = font_small.render("P1: W/S/A/D     P2: Phim mui ten (UP/DOWN/LEFT/RIGHT)", True, (150, 180, 210))
    surf.blit(hint2, (cx - hint2.get_width() // 2, 388))

    if (pygame.time.get_ticks() // 500) % 2 == 0:
        enter = font_small.render("Nhan [ 1 ] hoac [ 2 ] de bat dau", True, GOLD)
        surf.blit(enter, (cx - enter.get_width() // 2, 440))

    pygame.display.flip()

# ── Màn hình kết thúc ─────────────────────────────────────────────────────────
def draw_game_over(surf, winner, p1_score, p2_score, elapsed):
    draw_bg(surf)
    draw_net(surf)

    overlay = pygame.Surface((580, 300), pygame.SRCALPHA)
    overlay.fill((10, 14, 28, 210))
    color_border = NEON_CYAN if "1" in winner or "NGUOI" in winner else NEON_PINK
    pygame.draw.rect(overlay, color_border, (0, 0, 580, 300), 2, border_radius=12)
    surf.blit(overlay, (WIDTH // 2 - 290, HEIGHT // 2 - 165))

    win_txt  = font_title.render(f"{winner}  THANG!", True, GOLD)
    sc_txt   = font_med.render(f"{p1_score}  :  {p2_score}", True, NEON_WHITE)
    mins     = int(elapsed) // 60
    secs     = int(elapsed) % 60
    time_txt = font_small.render(f"Thoi gian: {mins:02d}:{secs:02d}", True, (180, 200, 230))
    replay   = font_med.render("[ R ]  Choi lai     [ M ]  Menu", True, GOLD)

    cx = WIDTH // 2
    surf.blit(win_txt,  (cx - win_txt.get_width()  // 2, 185))
    surf.blit(sc_txt,   (cx - sc_txt.get_width()   // 2, 265))
    surf.blit(time_txt, (cx - time_txt.get_width() // 2, 315))

    if (pygame.time.get_ticks() // 500) % 2 == 0:
        surf.blit(replay, (cx - replay.get_width() // 2, 385))

    pygame.display.flip()

# ── AI thông minh ─────────────────────────────────────────────────────────────
def predict_ball_y(ball, target_x):
    """Dự đoán tọa độ Y của bóng khi đến target_x."""
    if ball.vx == 0:
        return ball.y

    bx, by, vx, vy = ball.x, ball.y, ball.vx, ball.vy
    top    = MARGIN_Y + BALL_R
    bottom = HEIGHT - MARGIN_X - BALL_R
    steps  = 0

    while True:
        steps += 1
        if steps > 500:
            break
        if vx == 0:
            break
        t = (target_x - bx) / vx
        if t < 0:
            break

        ny = by + vy * t
        nx = bx + vx * t

        if (vx > 0 and nx >= target_x) or (vx < 0 and nx <= target_x):
            if ny < top:
                bounces = int((top - ny) / (bottom - top)) + 1
                ny = top + (top - ny) % (bottom - top) if bounces % 2 == 1 \
                     else (bottom - top) - (top - ny) % (bottom - top) + top
            elif ny > bottom:
                bounces = int((ny - bottom) / (bottom - top)) + 1
                ny = bottom - (ny - bottom) % (bottom - top) if bounces % 2 == 1 \
                     else top + (ny - bottom) % (bottom - top)
            return max(top, min(bottom, ny))

        if ny <= top:
            t_wall = (top - by) / vy if vy != 0 else 0
            bx += vx * t_wall
            by = top
            vy = abs(vy)
        elif ny >= bottom:
            t_wall = (bottom - by) / vy if vy != 0 else 0
            bx += vx * t_wall
            by = bottom
            vy = -abs(vy)
        else:
            break

    return by

_ai_state = {
    "target_y":    None,
    "react_delay": 0,
    "jitter":      0.0,
}

def ai_move(paddle, ball):
    NET_X   = WIDTH  // 2
    top_lim = MARGIN_Y
    bot_lim = HEIGHT - MARGIN_X - PADDLE_H

    if ball.vx > 0:
        if _ai_state["react_delay"] > 0:
            _ai_state["react_delay"] -= 1
        else:
            pred_y = predict_ball_y(ball, paddle.rect.x)
            _ai_state["jitter"]      = random.uniform(-15, 15)
            _ai_state["target_y"]    = pred_y + _ai_state["jitter"]
            _ai_state["react_delay"] = random.randint(2, 4)

        target_y = _ai_state["target_y"] if _ai_state["target_y"] is not None else ball.y
    else:
        target_y = HEIGHT // 2 - PADDLE_H // 2
        _ai_state["target_y"]    = None
        _ai_state["react_delay"] = random.randint(4, 8)

    center   = paddle.rect.centery
    target_c = target_y + PADDLE_H // 2
    diff_y   = target_c - center
    if abs(diff_y) > AI_SPEED:
        paddle.rect.y += int(AI_SPEED * (1 if diff_y > 0 else -1))
    elif abs(diff_y) > 1:
        paddle.rect.y += int(diff_y)
    paddle.rect.y = max(top_lim, min(bot_lim, paddle.rect.y))

    ideal_x = NET_X + 30 if ball.vx > 0 else NET_X + 8
    diff_x  = ideal_x - paddle.rect.x
    if abs(diff_x) > AI_SPEED:
        paddle.rect.x += int(AI_SPEED * (1 if diff_x > 0 else -1))
    paddle.rect.x = max(NET_X + 5,
                        min(WIDTH - MARGIN_X - PADDLE_W - 4, paddle.rect.x))

# ══════════════════════════════════════════════════════════════════════════════
#  MAIN LOOP
# ══════════════════════════════════════════════════════════════════════════════
def main():
    mid_y = HEIGHT // 2 - PADDLE_H // 2

    p1   = Paddle(MARGIN_X + 10, mid_y, NEON_CYAN, GLOW_CYAN)
    p2   = Paddle(WIDTH - MARGIN_X - PADDLE_W - 10, mid_y, NEON_PINK, GLOW_PINK)
    ball = Ball()

    P1_X_DEFAULT = MARGIN_X + 10
    P2_X_DEFAULT = WIDTH - MARGIN_X - PADDLE_W - 10

    state       = "menu"
    game_mode   = "ai"
    winner      = ""
    elapsed     = 0.0
    start_t     = 0.0
    flash_timer = 0
    selected    = 0

    def reset_game():
        p1.score = p2.score = 0
        p1.rect.y = p2.rect.y = mid_y
        p1.rect.x = P1_X_DEFAULT
        p2.rect.x = P2_X_DEFAULT
        ball.reset()

    while True:
        clock.tick(FPS)

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if ev.type == pygame.KEYDOWN:

                if state == "menu":
                    if ev.key == pygame.K_1:
                        game_mode = "ai"
                        state     = "play"
                        start_t   = pygame.time.get_ticks() / 1000
                        reset_game()
                    elif ev.key == pygame.K_2:
                        game_mode = "2p"
                        state     = "play"
                        start_t   = pygame.time.get_ticks() / 1000
                        reset_game()

                elif state == "over":
                    if ev.key == pygame.K_r:
                        state   = "play"
                        start_t = pygame.time.get_ticks() / 1000
                        reset_game()
                    elif ev.key in (pygame.K_m, pygame.K_ESCAPE):
                        state = "menu"

                elif state == "play":
                    if ev.key == pygame.K_ESCAPE:
                        state = "menu"

        if state == "menu":
            draw_menu(screen, selected)
            continue

        if state == "over":
            draw_game_over(screen, winner, p1.score, p2.score, elapsed)
            continue

        # ── Logic game ────────────────────────────────────────────────────────
        elapsed = pygame.time.get_ticks() / 1000 - start_t

        COURT_TOP    = MARGIN_Y
        COURT_BOTTOM = HEIGHT - MARGIN_X - PADDLE_H
        NET_X        = WIDTH // 2
        P1_LEFT      = MARGIN_X + 4
        P1_RIGHT     = NET_X - PADDLE_W - 5
        P2_LEFT      = NET_X + 5
        P2_RIGHT     = WIDTH - MARGIN_X - PADDLE_W - 4

        keys = pygame.key.get_pressed()

        if keys[pygame.K_w]: p1.move_up(COURT_TOP)
        if keys[pygame.K_s]: p1.move_down(COURT_BOTTOM)
        if keys[pygame.K_a]: p1.move_left(P1_LEFT)
        if keys[pygame.K_d]: p1.move_right(P1_RIGHT)

        if game_mode == "ai":
            ai_move(p2, ball)
        else:
            if keys[pygame.K_UP]:    p2.move_up(COURT_TOP)
            if keys[pygame.K_DOWN]:  p2.move_down(COURT_BOTTOM)
            if keys[pygame.K_LEFT]:  p2.move_left(P2_LEFT)
            if keys[pygame.K_RIGHT]: p2.move_right(P2_RIGHT)

        ball.update()
        ball.bounce_wall()
        ball.bounce_paddle(p1)
        ball.bounce_paddle(p2)

        if ball.x - BALL_R < MARGIN_X:
            p2.score += 1
            play(SFX_SCORE)
            ball.reset(); flash_timer = 18
        elif ball.x + BALL_R > WIDTH - MARGIN_X:
            p1.score += 1
            play(SFX_SCORE)
            ball.reset(); flash_timer = 18

        if p1.score >= MAX_SCORE:
            winner = "NGUOI CHOI 1"; state = "over"
            play(SFX_WIN)
        elif p2.score >= MAX_SCORE:
            winner = "MAY (AI)" if game_mode == "ai" else "NGUOI CHOI 2"
            state  = "over"
            play(SFX_WIN)

        # ── Vẽ ────────────────────────────────────────────────────────────────
        draw_bg(screen)

        if flash_timer > 0:
            fs    = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            alpha = int(80 * flash_timer / 18)
            fs.fill((255, 255, 180, alpha))
            screen.blit(fs, (0, 0))
            flash_timer -= 1

        draw_net(screen)
        p1.draw(screen, paddle_img_p1)
        p2.draw(screen, paddle_img_p2)
        ball.draw(screen)
        draw_scoreboard(screen, p1, p2, elapsed, game_mode)

        pygame.display.flip()


if __name__ == "__main__":
    main()