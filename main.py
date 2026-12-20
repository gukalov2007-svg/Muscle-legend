import pygame, math, random, os

# ===================== НАСТРОЙКИ =====================
STAT_MAX        = 100
REP_TIME        = 0.78
PROTEIN_COST    = 50
PROTEIN_TIME    = 15.0
PROTEIN_MULT    = 2.0
STAGE_ROUTINE   = 9.0
STAGE_COOLDOWN  = 6.0
ENERGY_DRAIN    = 4.5
ENERGY_REGEN    = 3.0
MACHINE_BONUS   = 1.25

EXERCISES = [
    {"name": "ЖИМ",      "chest": 1.00, "back": 0.10, "arms": 0.65, "legs": 0.05, "abs": 0.10, "str": 0.10},
    {"name": "ПРИСЕД",   "chest": 0.10, "back": 0.30, "arms": 0.05, "legs": 1.00, "abs": 0.35, "str": 0.12},
    {"name": "СТАНОВАЯ", "chest": 0.15, "back": 1.00, "arms": 0.35, "legs": 0.55, "abs": 0.25, "str": 0.18},
    {"name": "ТУРНИК",   "chest": 0.25, "back": 0.90, "arms": 0.70, "legs": 0.05, "abs": 0.25, "str": 0.08},
    {"name": "БРУСЬЯ",   "chest": 0.85, "back": 0.20, "arms": 0.80, "legs": 0.05, "abs": 0.15, "str": 0.09},
    {"name": "БИЦЕПС",   "chest": 0.10, "back": 0.15, "arms": 1.00, "legs": 0.05, "abs": 0.30, "str": 0.07},
]

POSES = [
    "Двойной бицепс",
    "Боковой трицепс",
    "Самая мускулистая",
    "Пресс и бедро",
    "Широчайшие",
]

TITLES = [
    (0,    "Новичок"),
    (80,   "Качок"),
    (180,  "Мистер Атлет"),
    (300,  "Мистер Вселенная"),
    (420,  "Легенда Железа"),
]
# =====================================================

pygame.init()
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
    MIXER_OK = True
except Exception as e:
    print("MIXER INIT ERROR:", e)
    MIXER_OK = False

info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
random.seed(7)

m = min(WIDTH, HEIGHT)
fs = max(17, m // 34)
font = pygame.font.SysFont(None, fs)
big_font = pygame.font.SysFont(None, int(fs * 1.32))
small_font = pygame.font.SysFont(None, max(15, int(fs * 0.82)))
title_font = pygame.font.SysFont(None, max(50, int(m // 6.2)))
subtitle_font = pygame.font.SysFont(None, max(22, int(m // 18)))
title_btn_font = pygame.font.SysFont(None, max(24, int(m // 14)))

# Цвета
WOOD     = (125, 82, 48)
WOOD_D   = (95, 60, 34)
MAT      = (60, 66, 78)
MAT_D    = (45, 50, 60)
WALL     = (52, 58, 70)
WALL_L   = (74, 82, 98)
SKIN     = (236, 192, 150)
SKIN_TAN = (212, 155, 105)
SKIN_MID = (190, 135, 95)
VEIN     = (175, 65, 50)
OUTLINE  = (55, 30, 18)
WHITE    = (255, 255, 255)
RED      = (225, 65, 65)
GREEN    = (85, 205, 110)
CYAN     = (90, 220, 255)
YELLOW   = (255, 230, 85)
GOLD     = (255, 200, 45)
GOLD_D   = (195, 130, 15)
STEEL    = (165, 170, 180)
STEEL_D  = (95, 100, 110)
RUBBER   = (38, 40, 46)
BTN      = (78, 82, 118)
BTN_ACT  = (185, 190, 245)
BTN_EX   = (90, 95, 138)
BTN_EX_A = (230, 205, 85)
BTN_POSE = (150, 85, 165)
BTN_POSEA= (235, 150, 250)

gap = max(7, m // 64)
bt = max(54, min(WIDTH // 5, HEIGHT // 8))
if 4 * bt + 5 * gap > WIDTH:
    bt = (WIDTH - 5 * gap) // 4

bottom_margin = max(gap * 2, int(HEIGHT * 0.065))
btn_font = pygame.font.SysFont(None, max(19, int(bt * 0.37)))

ex_h = max(32, int(bt * 0.40))
ex_gap = max(5, gap - 2)
ex_w = (WIDTH - 4 * ex_gap) // 3
ex_grid_h = 2 * ex_h + ex_gap

pad_h = 3 * bt + 2 * gap
pad_y = HEIGHT - pad_h - bottom_margin
ex_top_y = pad_y - ex_gap - ex_grid_h
ex_font = pygame.font.SysFont(None, max(15, int(ex_h * 0.52)))

ex_buttons = []
for i, ex in enumerate(EXERCISES):
    row = i // 3
    col = i % 3
    rx = ex_gap + col * (ex_w + ex_gap)
    ry = ex_top_y + row * (ex_h + ex_gap)
    ex_buttons.append({"rect": pygame.Rect(rx, ry, ex_w, ex_h), "idx": i, "label": ex["name"]})

play_bottom = ex_top_y - gap

buttons = [
    {"rect": pygame.Rect(gap + bt + gap, pad_y,                 bt, bt), "key": "up",    "label": "^"},
    {"rect": pygame.Rect(gap,            pad_y + bt + gap,      bt, bt), "key": "left",  "label": "<"},
    {"rect": pygame.Rect(gap + bt + gap, pad_y + 2*(bt+gap),    bt, bt), "key": "down",  "label": "v"},
    {"rect": pygame.Rect(gap + 2*(bt+gap), pad_y + bt + gap,    bt, bt), "key": "right", "label": ">"},
    {"rect": pygame.Rect(WIDTH - bt - gap, pad_y + bt + gap,    bt, bt), "key": "space", "label": "КАЧ"},
    {"rect": pygame.Rect(WIDTH - bt - gap, pad_y + 2*(bt+gap),  bt, bt), "key": "pose",  "label": "ПОЗА"},
]

WORLD_W = int(WIDTH * 1.42)
WORLD_H = int(play_bottom * 1.05)
base_size = max(15, m // 20)

stations = [
    {"x": int(WORLD_W*0.10), "y": int(WORLD_H*0.18), "w": int(WORLD_W*0.22), "h": int(WORLD_H*0.15), "ex": 0},
    {"x": int(WORLD_W*0.45), "y": int(WORLD_H*0.16), "w": int(WORLD_W*0.22), "h": int(WORLD_H*0.16), "ex": 1},
    {"x": int(WORLD_W*0.78), "y": int(WORLD_H*0.20), "w": int(WORLD_W*0.20), "h": int(WORLD_H*0.15), "ex": 2},
    {"x": int(WORLD_W*0.10), "y": int(WORLD_H*0.52), "w": int(WORLD_W*0.20), "h": int(WORLD_H*0.16), "ex": 3},
    {"x": int(WORLD_W*0.46), "y": int(WORLD_H*0.50), "w": int(WORLD_W*0.20), "h": int(WORLD_H*0.15), "ex": 4},
    {"x": int(WORLD_W*0.78), "y": int(WORLD_H*0.54), "w": int(WORLD_W*0.19), "h": int(WORLD_H*0.14), "ex": 5},
]

bar_station = {"x": int(WORLD_W*0.08), "y": int(WORLD_H*0.79),
               "w": int(WORLD_W*0.25), "h": int(WORLD_H*0.14)}
stage = {"x": int(WORLD_W*0.45), "y": int(WORLD_H*0.76),
         "w": int(WORLD_W*0.48), "h": int(WORLD_H*0.20)}

# --- Музыка (ищет snoop.mp3 рядом с game.py и в корне) ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MUSIC_NAMES = ["snoop", "music", "track", "phonk"]
MUSIC_EXTS  = [".mp3", ".ogg", ".wav"]

MUSIC_FILES = []
for folder in [
    BASE_DIR,
    "/storage/emulated/0",
    "/storage/emulated/0/Download",
    "/storage/emulated/0/Music",
]:
    for name in MUSIC_NAMES:
        for ext in MUSIC_EXTS:
            MUSIC_FILES.append(os.path.join(folder, name + ext))

music_loaded = False
music_on = True
music_vol = 0.7
growth_mult = 1.0
music_status = "не найдена"

def try_load_music():
    global music_loaded, music_status
    if not MIXER_OK:
        music_status = "mixer недоступен"
        return
    for path in MUSIC_FILES:
        if os.path.exists(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(music_vol)
                pygame.mixer.music.play(-1)
                music_loaded = True
                music_status = "OK: " + os.path.basename(path)
                print("MUSIC LOADED:", path)
                return
            except Exception as e:
                music_status = "ошибка: " + str(e)[:28]
                print("MUSIC ERROR:", path, e)
    music_status = "файл не найден"
    print("MUSIC: put snoop.mp3 near game.py")

try_load_music()

def make_initial_player():
    return {
        "x": int(WORLD_W * 0.22), "y": int(WORLD_H * 0.38),
        "chest": 5.0, "back": 5.0, "arms": 5.0, "legs": 5.0, "abs": 5.0,
        "str": 1.0, "money": 100,
        "energy": 100.0, "max_energy": 100.0,
        "protein_timer": 0.0,
        "selected_ex": 0,
        "rep_progress": 0.0,
        "bar_progress": 0.0,
        "combo": 0, "combo_timer": 0.0,
        "facing": 1,
        "speed": m / 175.0,
        "pose_id": -1,
        "pose_timer": 0.0,
        "pose_anim": 0.0,
        "stage_cooldown": 0.0,
        "stage_time": 0.0,
        "last_promo_idx": 0,
    }

player = make_initial_player()

def total_muscle():
    return player["chest"] + player["back"] + player["arms"] + player["legs"] + player["abs"]

def get_balance():
    vals = [player["chest"], player["back"], player["arms"], player["legs"], player["abs"]]
    mx = max(vals)
    if mx < 5: return 1.0
    avg = sum(vals) / len(vals)
    return max(0.35, min(1.0, avg / mx))

def get_title():
    tm = total_muscle()
    res = TITLES[0][1]
    for thr, name in TITLES:
        if tm >= thr:
            res = name
    return res

def calc_S_player():
    mass = (player["chest"] + player["back"] + player["arms"] +
            player["legs"] + player["abs"]) / (STAT_MAX * 5.0)
    return base_size * (0.85 + 0.42 * mass)

S_player = calc_S_player()

messages = []
particles = []
float_texts = []
cam_x, cam_y = 0.0, 0.0
anim_t = 0.0
flashes = []

def add_msg(t): messages.append({"text": t, "life": 2.2})
def add_float(x, y, text, color=YELLOW, size="norm"):
    float_texts.append({"x": x, "y": y, "text": text, "color": color,
                        "life": 1.15, "max": 1.15, "size": size})
def spawn_particles(x, y, col, count=8, speed=110, life=0.45, size=3.5):
    for _ in range(count):
        ang = random.uniform(0, math.tau)
        sp = random.uniform(0.3, 1.0) * speed
        particles.append({
            "x": x, "y": y,
            "vx": math.cos(ang)*sp, "vy": math.sin(ang)*sp - 35,
            "life": random.uniform(0.5, 1.0)*life, "max": life,
            "col": col, "r": random.uniform(0.6, 1.25)*size
        })

def in_rect(px, py, r):
    return r["x"] < px < r["x"]+r["w"] and r["y"] < py < r["y"]+r["h"]

def current_station():
    for st in stations:
        if in_rect(player["x"], player["y"], st):
            return st
    return None

def in_bar():
    return in_rect(player["x"], player["y"], bar_station)

def on_stage():
    return in_rect(player["x"], player["y"], stage)

def get_station_anchor(st, S):
    cx = st["x"] + st["w"]/2.0
    cy = st["y"] + st["h"]/2.0
    ex = st["ex"]
    if ex == 0:    return cx, cy + 0.08*S
    elif ex == 1:  return cx, cy - 0.18*S
    elif ex == 2:  return cx, cy - 0.42*S
    elif ex == 3:  return cx, cy - 0.08*S
    elif ex == 4:  return cx, cy - 0.12*S
    else:          return cx, cy - 0.25*S

def get_bar_anchor(S):
    return (bar_station["x"] + bar_station["w"]/2.0,
            bar_station["y"] + bar_station["h"]/2.0 + 0.12*S)

# Фон зала
bg_surf = pygame.Surface((WORLD_W, WORLD_H))
def build_background():
    bg = bg_surf
    bg.fill(WOOD)
    plank_h = max(18, WORLD_H // 26)
    for y in range(0, WORLD_H, plank_h):
        col = WOOD if (y // plank_h) % 2 == 0 else WOOD_D
        pygame.draw.rect(bg, col, (0, y, WORLD_W, plank_h))
        pygame.draw.line(bg, (75, 46, 25), (0, y), (WORLD_W, y), 2)
        off = (y // plank_h * 73) % 180
        for x in range(-off, WORLD_W, 180):
            pygame.draw.line(bg, (75, 46, 25), (x, y), (x, y+plank_h), 2)

    wall_h = int(WORLD_H * 0.10)
    pygame.draw.rect(bg, WALL, (0, 0, WORLD_W, wall_h))
    pygame.draw.rect(bg, WALL_L, (0, wall_h-10, WORLD_W, 10))
    mirror_w = int(WORLD_W * 0.20)
    for i in range(4):
        mx = int(WORLD_W * (0.04 + i * 0.25))
        mrect = pygame.Rect(mx, int(wall_h*0.18), mirror_w, int(wall_h*0.62))
        pygame.draw.rect(bg, (135, 195, 225), mrect)
        pygame.draw.rect(bg, (210, 240, 255), mrect, 3)

    for st in stations:
        pygame.draw.rect(bg, MAT, (st["x"], st["y"], st["w"], st["h"]), border_radius=8)
        pygame.draw.rect(bg, MAT_D, (st["x"], st["y"], st["w"], st["h"]), 3, border_radius=8)

    pygame.draw.rect(bg, (70, 62, 58), (bar_station["x"], bar_station["y"], bar_station["w"], bar_station["h"]), border_radius=8)
    pygame.draw.rect(bg, (190, 220, 245), (bar_station["x"], bar_station["y"], bar_station["w"], bar_station["h"]), 3, border_radius=8)
    pygame.draw.rect(bg, MAT_D, (stage["x"], stage["y"], stage["w"], stage["h"]), border_radius=12)
    pygame.draw.rect(bg, (160, 50, 60), (stage["x"], stage["y"], stage["w"], stage["h"]), 4, border_radius=12)

build_background()

def draw_station(st, active_ex, cam_x, cam_y, S):
    ax_w, ay_w = get_station_anchor(st, S)
    ax = int(ax_w - cam_x)
    ay = int(ay_w - cam_y)
    sx = int(st["x"] - cam_x)
    sy = int(st["y"] - cam_y)
    ex = st["ex"]
    hi = (ex == active_ex)

    if hi:
        pygame.draw.rect(screen, YELLOW, (sx+2, sy+2, st["w"]-4, st["h"]-4), 3, border_radius=8)

    if ex == 0:  # ЖИМ
        bw, bh = int(S*1.35), int(S*0.34)
        bench = pygame.Rect(ax - bw//2, ay - bh//2, bw, bh)
        pygame.draw.rect(screen, (130, 38, 42), bench, border_radius=6)
        pygame.draw.rect(screen, OUTLINE, bench, 2, border_radius=6)
        leg_h = int(S*0.28)
        for dx in (-bw//3, bw//3):
            pygame.draw.line(screen, STEEL_D, (ax+dx, bench.bottom), (ax+dx, bench.bottom+leg_h), max(4, int(S*0.08)))
        post_h = int(S*0.55)
        for dx in (-int(bw*0.42), int(bw*0.42)):
            pygame.draw.line(screen, STEEL, (ax+dx, ay - post_h), (ax+dx, ay + bh//2), max(5, int(S*0.09)))

    elif ex == 1:  # ПРИСЕД
        rack_w = int(S * 0.95)
        rack_top = int(ay - S*0.85)
        rack_bot = int(ay + S*1.15)
        post_w = max(5, int(S*0.10))
        pygame.draw.line(screen, STEEL, (ax-rack_w, rack_top), (ax-rack_w, rack_bot), post_w)
        pygame.draw.line(screen, STEEL, (ax+rack_w, rack_top), (ax+rack_w, rack_bot), post_w)
        pygame.draw.line(screen, STEEL, (ax-rack_w, rack_top), (ax+rack_w, rack_top), post_w)
        pygame.draw.line(screen, STEEL_D, (ax-rack_w, rack_bot), (ax+rack_w, rack_bot), post_w)

    elif ex == 2:  # СТАНОВАЯ
        pw, ph = int(S*1.5), int(S*0.36)
        plat_y = int(ay + S*0.92)
        pygame.draw.ellipse(screen, MAT_D, (ax-pw//2, plat_y-ph//2, pw, ph))
        pygame.draw.ellipse(screen, (130, 90, 50), (ax-pw//2, plat_y-ph//2, pw, ph), 2)

    elif ex == 3:  # ТУРНИК
        bar_y = int(ay - S*0.55)
        post_bot = int(ay + S*1.12)
        post_x = int(S * 1.05)
        post_w = max(5, int(S*0.10))
        pygame.draw.line(screen, STEEL, (ax-post_x, bar_y), (ax-post_x, post_bot), post_w)
        pygame.draw.line(screen, STEEL, (ax+post_x, bar_y), (ax+post_x, post_bot), post_w)
        pygame.draw.line(screen, (230, 190, 50), (ax-post_x-6, bar_y), (ax+post_x+6, bar_y), post_w)

    elif ex == 4:  # БРУСЬЯ
        bar_y = int(ay - S*0.33)
        post_bot = int(ay + S*0.75)
        bar_dx = int(S * 0.72)
        post_w = max(5, int(S*0.09))
        for side in (-1, 1):
            bx = ax + side * bar_dx
            pygame.draw.line(screen, STEEL, (bx, bar_y), (bx, post_bot), post_w)
            pygame.draw.line(screen, (230, 190, 50), (bx - int(S*0.22), bar_y), (bx + int(S*0.22), bar_y), post_w)

    else:  # БИЦЕПС
        rack_w, rack_h = int(S*0.9), int(S*0.5)
        rect = pygame.Rect(ax - rack_w//2, ay - rack_h//2, rack_w, rack_h)
        pygame.draw.rect(screen, (95, 50, 30), rect, border_radius=8)
        pygame.draw.rect(screen, OUTLINE, rect, 2, border_radius=8)
        gy = ay - rack_h//2
        pygame.draw.line(screen, STEEL, (ax - int(S*0.7), gy), (ax + int(S*0.7), gy), max(4, int(S*0.07)))
        for dx in (-int(S*0.7), int(S*0.7)):
            pygame.draw.circle(screen, RUBBER, (ax+dx, gy), max(4, int(S*0.15)))

    lbl = small_font.render(EXERCISES[ex]["name"], True, YELLOW if hi else WHITE)
    screen.blit(lbl, (sx + 6, sy + 4))

def draw_bar_station(cam_x, cam_y, S):
    sx = int(bar_station["x"] - cam_x)
    sy = int(bar_station["y"] - cam_y)
    w, h = bar_station["w"], bar_station["h"]
    hi = in_bar() or (player["bar_progress"] > 0.05)
    if hi:
        pygame.draw.rect(screen, YELLOW, (sx+2, sy+2, w-4, h-4), 3, border_radius=10)
    pygame.draw.rect(screen, (95, 125, 155), (sx+8, sy+8, w-16, h-16), border_radius=10)
    pygame.draw.rect(screen, (190, 220, 245), (sx+8, sy+8, w-16, h-16), 3, border_radius=10)
    for i in range(3):
        bx = sx + 24 + i*28
        by = sy + 26
        pygame.draw.rect(screen, WHITE, (bx, by, 16, 26), border_radius=4)
        pygame.draw.rect(screen, CYAN if i%2==0 else YELLOW, (bx+3, by+4, 10, 11))
    lbl = small_font.render(f"ПРОТЕИН ${PROTEIN_COST} (КАЧ)", True, WHITE)
    screen.blit(lbl, (sx+10, sy+6))

    if in_bar():
        tip = small_font.render("ЖМИ И ДЕРЖИ КАЧ: +Энергия и ПАМП x2", True, YELLOW)
        screen.blit(tip, tip.get_rect(center=(sx + w//2, sy - 18)))
        if player["bar_progress"] > 0:
            bw = w - 30
            bh = 10
            bx0 = sx + 15
            by0 = sy + h - 20
            pygame.draw.rect(screen, (30, 40, 50), (bx0, by0, bw, bh), border_radius=4)
            fw = int(bw * min(1.0, player["bar_progress"]))
            pygame.draw.rect(screen, CYAN, (bx0, by0, fw, bh), border_radius=4)

def draw_stage(cam_x, cam_y):
    sx = int(stage["x"] - cam_x)
    sy = int(stage["y"] - cam_y)
    w, h = stage["w"], stage["h"]
    pygame.draw.rect(screen, (85, 25, 35), (sx+6, sy+4, w-12, 14), border_radius=6)
    for lx in range(sx+40, sx+w-40, 65):
        pygame.draw.circle(screen, YELLOW, (lx, sy+12), 7)
        pygame.draw.circle(screen, WHITE, (lx, sy+12), 3)
    tx, ty = sx + w - 38, sy + h - 42
    pygame.draw.rect(screen, GOLD, (tx-8, ty+12, 16, 10))
    pygame.draw.polygon(screen, GOLD, [(tx-14, ty-12), (tx+14, ty-12), (tx+8, ty+12), (tx-8, ty+12)])
    lbl = small_font.render("СЦЕНА ПОЗИРОВАНИЯ (ЖМИ ПОЗА)", True, GOLD)
    screen.blit(lbl, (sx+12, sy+24))

def capsule(surf, col, p1, p2, rad, out_col=None, out_w=0):
    x1, y1 = int(p1[0]), int(p1[1])
    x2, y2 = int(p2[0]), int(p2[1])
    r = max(1, int(rad))
    if out_col and out_w > 0:
        ro = r + int(out_w)
        pygame.draw.line(surf, out_col, (x1, y1), (x2, y2), ro*2)
        pygame.draw.circle(surf, out_col, (x1, y1), ro)
        pygame.draw.circle(surf, out_col, (x2, y2), ro)
    pygame.draw.line(surf, col, (x1, y1), (x2, y2), r*2)
    pygame.draw.circle(surf, col, (x1, y1), r)
    pygame.draw.circle(surf, col, (x2, y2), r)

def draw_bodybuilder(cx, cy, S, anim_t,
                     chest_f, back_f, arms_f, legs_f, abs_f,
                     skin_col, outline_col,
                     walking=False, facing=1,
                     exercising=None, rep_phase=0.0, flexing=False,
                     pose_id=-1, pose_anim=0.0,
                     has_shorts=True, has_band=True):
    out_w = max(2, int(S * 0.055))
    cx, cy = int(cx), int(cy)
    mass = (chest_f + back_f + arms_f + legs_f + abs_f) / 5.0

    deadlift_bend = 0.0
    squat_drop = 0.0
    bench_mode = (exercising == 0 and flexing)
    pullup_mode = (exercising == 3 and flexing)
    dip_mode = (exercising == 4 and flexing)

    if exercising == 1 and flexing:
        squat_drop = math.sin(rep_phase * math.pi) * S * 0.28
    elif exercising == 2 and flexing:
        deadlift_bend = (1.0 - math.sin(rep_phase * math.pi)) * S * 0.16

    sh_w = S * (1.0 + 0.55 * mass)
    if not bench_mode and not pullup_mode:
        pygame.draw.ellipse(screen, (45, 30, 18),
                            (int(cx - sh_w*0.5), int(cy + S*1.04), int(sh_w), int(S*0.26)))

    stride = math.sin(anim_t * 11) * 0.12 * S if walking else 0.0
    breathe = math.sin(anim_t * 3.4 + cx*0.01) * 0.022 * S
    flex_tremor = math.sin(anim_t * 32) * 0.008 * S if (pose_id >= 0 or flexing) else 0.0

    # ===== ЛЕЖАЧИЙ ЖИМ =====
    if bench_mode:
        body_y = float(cy) - S*0.06
        hip_x = cx - S*0.52
        sh_x = cx + S*0.28

        knee = (hip_x + S*0.06, body_y + S*0.40)
        foot = (hip_x + S*0.26, cy + S*0.78)
        for side in (-1, 1):
            knee_s = (knee[0], knee[1] + side*S*0.06)
            foot_s = (foot[0], foot[1] + side*S*0.08)
            capsule(screen, skin_col, (hip_x, body_y + side*S*0.10),
                    knee_s, S*(0.08+0.11*legs_f), outline_col, out_w)
            capsule(screen, skin_col, knee_s, foot_s,
                    S*(0.07+0.09*legs_f), outline_col, out_w)
            shoe = pygame.Rect(int(foot_s[0]-S*0.08), int(foot_s[1]-S*0.05),
                               int(S*0.22), int(S*0.12))
            pygame.draw.rect(screen, (220, 60, 60), shoe, border_radius=int(S*0.05))
            pygame.draw.rect(screen, outline_col, shoe, max(1, out_w//2), border_radius=int(S*0.05))

        torso_w = S * (0.55 + 0.45 * chest_f)
        torso_h = S * (0.26 + 0.22 * chest_f)
        rect = pygame.Rect(int(hip_x), int(body_y - torso_h*0.5),
                           int(sh_x - hip_x), int(torso_h))
        pygame.draw.rect(screen, outline_col, rect.inflate(out_w*2, out_w*2),
                         border_radius=int(S*0.18))
        pygame.draw.rect(screen, skin_col, rect, border_radius=int(S*0.18))

        for dy in (-1, 1):
            pr = pygame.Rect(int(cx - S*0.08),
                             int(body_y + dy*torso_h*0.22 - S*0.08),
                             int(S*0.30), int(S*0.16))
            pygame.draw.ellipse(screen, skin_col, pr)
            pygame.draw.ellipse(screen, outline_col, pr, max(1, out_w//2))

        hx = sh_x + S*0.26
        hy = body_y - S*0.02
        hr = int(S*(0.30 + 0.03*mass))
        pygame.draw.circle(screen, skin_col, (int(hx), int(hy)), hr)
        pygame.draw.circle(screen, outline_col, (int(hx), int(hy)), hr, out_w)
        pygame.draw.circle(screen, outline_col, (int(hx+hr*0.3), int(hy-hr*0.1)), max(2, int(hr*0.12)))
        pygame.draw.circle(screen, outline_col, (int(hx-hr*0.1), int(hy-hr*0.1)), max(2, int(hr*0.12)))
        if has_band:
            brect = pygame.Rect(int(hx-hr*0.9), int(hy-hr*0.55),
                                int(hr*1.8), max(3, int(hr*0.22)))
            pygame.draw.rect(screen, RED, brect, border_radius=3)

        ph = math.sin(rep_phase * math.pi)
        hand_y = body_y - S*(0.18 + 0.42*ph)
        for side in (-1, 1):
            sh_pt = (cx + S*0.15, body_y + side*S*0.12)
            elbow = (cx + S*(0.02 - 0.10*ph), body_y + side*S*(0.36 - 0.14*ph))
            hand = (cx + S*0.15, hand_y + side*S*0.10)
            capsule(screen, skin_col, sh_pt, elbow, S*(0.07+0.08*arms_f), outline_col, out_w)
            capsule(screen, skin_col, elbow, hand, S*(0.06+0.07*arms_f), outline_col, out_w)
            bx, by = int((sh_pt[0]+elbow[0])*0.5), int((sh_pt[1]+elbow[1])*0.5)
            br = int(S*(0.08+0.09*arms_f))
            pygame.draw.circle(screen, skin_col, (bx, by), br)
            pygame.draw.circle(screen, outline_col, (bx, by), br, max(1, out_w//2))

        bar_y = int(hand_y - S*0.06)
        pygame.draw.line(screen, STEEL, (int(cx - S*0.42), bar_y),
                         (int(cx + S*0.42), bar_y), max(4, int(S*0.08)))
        for dx in (-S*0.42, S*0.42):
            pygame.draw.circle(screen, RUBBER, (int(cx+dx), bar_y), int(S*0.16))
            pygame.draw.circle(screen, STEEL_D, (int(cx+dx), bar_y), int(S*0.16), 2)
        return

    # ===== ПОДТЯГИВАНИЕ =====
    if pullup_mode:
        ph = math.sin(rep_phase * math.pi)
        bar_y = cy - S*0.55
        body_lift = -S * 0.34 * ph
        draw_cy = cy + body_lift
        hip_y = draw_cy + 0.34 * S
        foot_y = draw_cy + 1.12 * S
        hip_dx = S * (0.14 + 0.18 * legs_f)
        foot_dx = S * (0.16 + 0.22 * legs_f)
        leg_r = S * (0.08 + 0.14 * legs_f)

        for side in (-1, 1):
            hip = (cx + side * hip_dx, hip_y)
            knee = (cx + side * (hip_dx + foot_dx)*0.6,
                    (hip_y + foot_y)*0.5 + 0.18*S)
            foot = (cx + side * foot_dx*0.85, foot_y)
            capsule(screen, (55, 95, 185), hip, knee, leg_r, outline_col, out_w)
            capsule(screen, skin_col, knee, foot, leg_r*0.86, outline_col, out_w)
            shoe = pygame.Rect(int(foot[0]-S*0.09), int(foot[1]-S*0.02),
                               int(S*0.22), int(S*0.12))
            pygame.draw.rect(screen, (220, 60, 60), shoe, border_radius=int(S*0.05))

        chest_w = S * (0.26 + 0.44*chest_f + 0.14*back_f + 0.16*mass)
        waist_w = max(S*0.14, S * (0.16 + 0.20*mass - 0.05*abs_f))
        shoulder_y = draw_cy - 0.46*S
        chest_y = draw_cy - 0.20*S
        waist_y = draw_cy + 0.34*S

        torso_pts = [
            (int(cx - chest_w*0.88), int(shoulder_y + 0.05*S)),
            (int(cx - chest_w*1.00), int(chest_y)),
            (int(cx - waist_w),      int(waist_y)),
            (int(cx + waist_w),      int(waist_y)),
            (int(cx + chest_w*1.00), int(chest_y)),
            (int(cx + chest_w*0.88), int(shoulder_y + 0.05*S)),
        ]
        pygame.draw.polygon(screen, outline_col, torso_pts)
        inner_pts = [
            (int(cx - chest_w*0.84), int(shoulder_y + 0.08*S)),
            (int(cx - chest_w*0.92), int(chest_y)),
            (int(cx - waist_w*0.88), int(waist_y - 0.03*S)),
            (int(cx + waist_w*0.88), int(waist_y - 0.03*S)),
            (int(cx + chest_w*0.92), int(chest_y)),
            (int(cx + chest_w*0.84), int(shoulder_y + 0.08*S)),
        ]
        pygame.draw.polygon(screen, skin_col, inner_pts)

        if back_f > 0.15:
            lat_rx = S*(0.11 + 0.19*back_f)
            lat_ry = S*(0.13 + 0.13*back_f)
            for side in (-1, 1):
                lx = cx + side * chest_w * 0.86
                ly = chest_y + 0.08*S
                rect = pygame.Rect(int(lx-lat_rx), int(ly-lat_ry),
                                   int(lat_rx*2), int(lat_ry*2))
                pygame.draw.ellipse(screen, skin_col, rect)
                pygame.draw.ellipse(screen, outline_col, rect, max(1, out_w//2))

        shoulder_x = chest_w * 0.95 + S*(0.04 + 0.08*back_f)
        delt_r = S*(0.085 + 0.10*back_f)
        arm_r = S*(0.065 + 0.08*arms_f)
        bicep_r = S*(0.075 + 0.10*arms_f)
        hand_y_fixed = bar_y + S*0.04
        hand_x_off = S*(0.42 + 0.08*mass)

        for side in (-1, 1):
            sh = (cx + side*shoulder_x, shoulder_y)
            hand = (cx + side*hand_x_off, hand_y_fixed)
            elbow = (cx + side*S*(0.50 + 0.08*mass),
                     (shoulder_y + hand_y_fixed)*0.5 + S*0.08)
            capsule(screen, skin_col, sh, elbow, arm_r, outline_col, out_w)
            capsule(screen, skin_col, elbow, hand, arm_r*0.86, outline_col, out_w)
            bx, by = int((sh[0]+elbow[0])*0.5), int((sh[1]+elbow[1])*0.5)
            br = int(bicep_r * (1.25 if ph > 0.5 else 1.0))
            pygame.draw.circle(screen, skin_col, (bx, by), br)
            pygame.draw.circle(screen, outline_col, (bx, by), br, max(1, out_w//2))
            pygame.draw.circle(screen, skin_col, (int(sh[0]), int(sh[1])), int(delt_r))
            pygame.draw.circle(screen, outline_col, (int(sh[0]), int(sh[1])), int(delt_r), max(1, out_w//2))
            pygame.draw.circle(screen, skin_col, (int(hand[0]), int(hand[1])), int(arm_r*1.05))
            pygame.draw.circle(screen, outline_col, (int(hand[0]), int(hand[1])), int(arm_r*1.05), max(1, out_w//2))

        neck_r = S*(0.085 + 0.05*mass + 0.03*back_f)
        neck_top = shoulder_y - 0.21*S
        capsule(screen, skin_col, (cx, shoulder_y + 0.03*S), (cx, neck_top),
                neck_r, outline_col, out_w)
        head_r = S*(0.33 + 0.03*mass)
        head_y = neck_top - head_r*0.85
        hx, hy = int(cx), int(head_y)
        hr = int(head_r)
        pygame.draw.circle(screen, skin_col, (hx, hy), hr)
        pygame.draw.circle(screen, outline_col, (hx, hy), hr, out_w)
        pygame.draw.circle(screen, outline_col, (int(cx-head_r*0.3), int(head_y)), max(2, int(head_r*0.12)))
        pygame.draw.circle(screen, outline_col, (int(cx+head_r*0.3), int(head_y)), max(2, int(head_r*0.12)))
        if has_band:
            brect = pygame.Rect(int(hx-head_r), int(hy-head_r*0.5),
                                int(head_r*2), max(3, int(head_r*0.21)))
            pygame.draw.rect(screen, RED, brect, border_radius=3)
        return

    # ===== БРУСЬЯ =====
    if dip_mode:
        ph = (math.sin(rep_phase * math.pi) + 1.0) * 0.5
        bar_y = cy - S*0.33
        dip_drop = (1.0 - ph) * S * 0.24
        draw_cy = cy + dip_drop
        hip_y = draw_cy + 0.34 * S
        foot_y = draw_cy + 1.08 * S
        hip_dx = S * (0.14 + 0.18 * legs_f)
        foot_dx = S * (0.16 + 0.20 * legs_f)
        leg_r = S * (0.08 + 0.14 * legs_f)

        for side in (-1, 1):
            hip = (cx + side * hip_dx, hip_y)
            knee = (cx + side * (hip_dx + foot_dx)*0.55,
                    (hip_y + foot_y)*0.5 + 0.10*S)
            foot = (cx + side * foot_dx*0.8, foot_y)
            capsule(screen, (55, 95, 185), hip, knee, leg_r, outline_col, out_w)
            capsule(screen, skin_col, knee, foot, leg_r*0.86, outline_col, out_w)
            shoe = pygame.Rect(int(foot[0]-S*0.08), int(foot[1]-S*0.02),
                               int(S*0.20), int(S*0.11))
            pygame.draw.rect(screen, (220, 60, 60), shoe, border_radius=int(S*0.05))

        chest_w = S * (0.26 + 0.44*chest_f + 0.14*back_f + 0.16*mass)
        waist_w = max(S*0.14, S * (0.16 + 0.20*mass - 0.05*abs_f))
        shoulder_y = draw_cy - 0.46*S
        chest_y = draw_cy - 0.20*S
        waist_y = draw_cy + 0.34*S

        torso_pts = [
            (int(cx - chest_w*0.88), int(shoulder_y + 0.05*S)),
            (int(cx - chest_w*1.00), int(chest_y)),
            (int(cx - waist_w),      int(waist_y)),
            (int(cx + waist_w),      int(waist_y)),
            (int(cx + chest_w*1.00), int(chest_y)),
            (int(cx + chest_w*0.88), int(shoulder_y + 0.05*S)),
        ]
        pygame.draw.polygon(screen, outline_col, torso_pts)
        inner_pts = [
            (int(cx - chest_w*0.84), int(shoulder_y + 0.08*S)),
            (int(cx - chest_w*0.92), int(chest_y)),
            (int(cx - waist_w*0.88), int(waist_y - 0.03*S)),
            (int(cx + waist_w*0.88), int(waist_y - 0.03*S)),
            (int(cx + chest_w*0.92), int(chest_y)),
            (int(cx + chest_w*0.84), int(shoulder_y + 0.08*S)),
        ]
        pygame.draw.polygon(screen, skin_col, inner_pts)

        if chest_f > 0.08:
            pec_rx = S*(0.11 + 0.26*chest_f)
            pec_ry = S*(0.09 + 0.18*chest_f)
            for side in (-1, 1):
                px = cx + side * chest_w * 0.42
                py = draw_cy - 0.23*S
                rect = pygame.Rect(int(px-pec_rx), int(py-pec_ry),
                                   int(pec_rx*2), int(pec_ry*2))
                pygame.draw.ellipse(screen, skin_col, rect)
                pygame.draw.ellipse(screen, outline_col, rect, max(1, out_w//2))

        shoulder_x = chest_w * 0.95 + S*(0.04 + 0.08*back_f)
        delt_r = S*(0.085 + 0.10*back_f)
        arm_r = S*(0.065 + 0.08*arms_f)
        bicep_r = S*(0.075 + 0.10*arms_f)
        hand_x_off = S * 0.72

        for side in (-1, 1):
            sh = (cx + side*shoulder_x, shoulder_y)
            hand = (cx + side*hand_x_off, bar_y)
            elbow = (cx + side*S*0.66, shoulder_y + S*(0.18 + 0.08*(1-ph)))
            capsule(screen, skin_col, sh, elbow, arm_r, outline_col, out_w)
            capsule(screen, skin_col, elbow, hand, arm_r*0.86, outline_col, out_w)
            bx, by = int((sh[0]+elbow[0])*0.5), int((sh[1]+elbow[1])*0.5)
            br = int(bicep_r * 1.1)
            pygame.draw.circle(screen, skin_col, (bx, by), br)
            pygame.draw.circle(screen, outline_col, (bx, by), br, max(1, out_w//2))
            pygame.draw.circle(screen, skin_col, (int(sh[0]), int(sh[1])), int(delt_r))
            pygame.draw.circle(screen, outline_col, (int(sh[0]), int(sh[1])), int(delt_r), max(1, out_w//2))
            pygame.draw.circle(screen, skin_col, (int(hand[0]), int(hand[1])), int(arm_r*1.05))
            pygame.draw.circle(screen, outline_col, (int(hand[0]), int(hand[1])), int(arm_r*1.05), max(1, out_w//2))

        neck_r = S*(0.085 + 0.05*mass + 0.03*back_f)
        neck_top = shoulder_y - 0.21*S
        capsule(screen, skin_col, (cx, shoulder_y + 0.03*S), (cx, neck_top),
                neck_r, outline_col, out_w)
        head_r = S*(0.33 + 0.03*mass)
        head_y = neck_top - head_r*0.85
        hx, hy = int(cx), int(head_y)
        hr = int(head_r)
        pygame.draw.circle(screen, skin_col, (hx, hy), hr)
        pygame.draw.circle(screen, outline_col, (hx, hy), hr, out_w)
        pygame.draw.circle(screen, outline_col, (int(cx-head_r*0.3), int(head_y)), max(2, int(head_r*0.12)))
        pygame.draw.circle(screen, outline_col, (int(cx+head_r*0.3), int(head_y)), max(2, int(head_r*0.12)))
        if has_band:
            brect = pygame.Rect(int(hx-head_r), int(hy-head_r*0.5),
                                int(head_r*2), max(3, int(head_r*0.21)))
            pygame.draw.rect(screen, RED, brect, border_radius=3)
        return

    # ===== ОБЫЧНАЯ СТОЙКА / ПРИСЕД / СТАНОВАЯ / БИЦЕПС / ПОЗЫ =====
    draw_cy = cy + squat_drop * 0.85
    hip_y = draw_cy + 0.34 * S
    foot_y = cy + 1.12 * S

    hip_dx = S * (0.14 + 0.20 * legs_f)
    foot_dx = S * (0.18 + 0.28 * legs_f)
    leg_r = S * (0.08 + 0.15 * legs_f)

    for side, st in [(-1, stride), (1, -stride)]:
        hip = (cx + side * hip_dx, hip_y)
        if squat_drop > 0:
            knee = (cx + side * (hip_dx + foot_dx) * 0.95, hip_y + 0.16 * S)
            foot = (cx + side * foot_dx * 1.05, foot_y)
        elif pose_id == 3:
            if side == -1:
                knee = (cx + side * foot_dx * 0.7, hip_y + 0.28*S)
                foot = (cx + side * foot_dx * 1.15, foot_y - 0.12*S)
            else:
                knee = (cx + side * foot_dx * 0.55, (hip_y+foot_y)*0.5)
                foot = (cx + side * foot_dx, foot_y + st)
        else:
            knee = (cx + side * (hip_dx + foot_dx)*0.55, (hip_y+foot_y)*0.5 + 0.04*S)
            foot = (cx + side * foot_dx, foot_y + st)

        leg_col = (55, 95, 185) if has_shorts else skin_col
        capsule(screen, leg_col, hip, knee, leg_r, outline_col, out_w)
        capsule(screen, skin_col, knee, foot, leg_r*0.86, outline_col, out_w)

        if legs_f > 0.15:
            qx = (hip[0]+knee[0])*0.5 + side*leg_r*0.22
            qy = (hip[1]+knee[1])*0.5
            qr = int(leg_r*(0.65+0.35*legs_f))
            pygame.draw.circle(screen, skin_col, (int(qx), int(qy)), qr)
            pygame.draw.circle(screen, outline_col, (int(qx), int(qy)), qr, max(1, out_w//2))

        shoe = pygame.Rect(int(foot[0]-S*0.09), int(foot[1]+S*0.01),
                           int(S*0.26), int(S*0.14))
        pygame.draw.rect(screen, (225, 65, 65), shoe, border_radius=int(S*0.06))
        pygame.draw.rect(screen, outline_col, shoe, max(1, out_w//2), border_radius=int(S*0.06))

    chest_w = S * (0.26 + 0.44*chest_f + 0.14*back_f + 0.16*mass)
    waist_w = max(S*0.14, S * (0.16 + 0.20*mass - 0.05*abs_f))
    shoulder_y = draw_cy - 0.48*S + breathe + flex_tremor + deadlift_bend
    chest_y = draw_cy - 0.22*S + breathe + flex_tremor + deadlift_bend
    waist_y = draw_cy + 0.36*S

    torso_pts = [
        (int(cx - chest_w*0.88), int(shoulder_y + 0.05*S)),
        (int(cx - chest_w*1.02), int(chest_y)),
        (int(cx - waist_w),      int(waist_y)),
        (int(cx + waist_w),      int(waist_y)),
        (int(cx + chest_w*1.02), int(chest_y)),
        (int(cx + chest_w*0.88), int(shoulder_y + 0.05*S)),
    ]
    pygame.draw.polygon(screen, outline_col, torso_pts)
    inner_pts = [
        (int(cx - chest_w*0.84), int(shoulder_y + 0.08*S)),
        (int(cx - chest_w*0.94), int(chest_y)),
        (int(cx - waist_w*0.88), int(waist_y - 0.03*S)),
        (int(cx + waist_w*0.88), int(waist_y - 0.03*S)),
        (int(cx + chest_w*0.94), int(chest_y)),
        (int(cx + chest_w*0.84), int(shoulder_y + 0.08*S)),
    ]
    pygame.draw.polygon(screen, skin_col, inner_pts)

    trap_r = S*(0.07 + 0.09*back_f)
    for side in (-1, 1):
        tx = cx + side * chest_w * 0.45
        ty = shoulder_y + 0.05*S
        pygame.draw.circle(screen, skin_col, (int(tx), int(ty)), int(trap_r))
        pygame.draw.circle(screen, outline_col, (int(tx), int(ty)), int(trap_r), max(1, out_w//2))

    if back_f > 0.18:
        lat_rx = S*(0.11 + 0.19*back_f)
        lat_ry = S*(0.13 + 0.13*back_f)
        for side in (-1, 1):
            lx = cx + side * chest_w * 0.86
            ly = chest_y + 0.08*S
            rect = pygame.Rect(int(lx-lat_rx), int(ly-lat_ry),
                               int(lat_rx*2), int(lat_ry*2))
            pygame.draw.ellipse(screen, skin_col, rect)
            pygame.draw.ellipse(screen, outline_col, rect, max(1, out_w//2))

    if chest_f > 0.08:
        pec_rx = S*(0.11 + 0.27*chest_f)
        pec_ry = S*(0.09 + 0.19*chest_f)
        for side in (-1, 1):
            px = cx + side * chest_w * 0.42
            py = draw_cy - 0.24*S + breathe + flex_tremor + deadlift_bend
            rect = pygame.Rect(int(px-pec_rx), int(py-pec_ry),
                               int(pec_rx*2), int(pec_ry*2))
            pygame.draw.ellipse(screen, skin_col, rect)
            pygame.draw.ellipse(screen, outline_col, rect, max(1, out_w//2))
            pygame.draw.arc(screen, VEIN, rect, math.pi*1.15, math.pi*1.85, max(2, int(S*0.04)))

    if abs_f > 0.15:
        abs_top = draw_cy - 0.02*S + breathe + deadlift_bend
        abs_bot = draw_cy + 0.30*S
        rows = 3
        row_h = (abs_bot - abs_top)/rows
        ab_w = waist_w * (0.68 + 0.12*abs_f)
        ab_h = row_h * 0.78
        for r_i in range(rows):
            for side in (-1, 1):
                ax = cx + side*ab_w*0.48 - ab_w*0.41
                ay = abs_top + r_i*row_h + (row_h-ab_h)*0.5
                rect = pygame.Rect(int(ax), int(ay), int(ab_w*0.82), int(ab_h))
                pygame.draw.rect(screen, skin_col, rect, border_radius=int(S*0.04))
                pygame.draw.rect(screen, SKIN_MID, rect, max(1, out_w//2), border_radius=int(S*0.04))
        pygame.draw.line(screen, SKIN_MID, (int(cx), int(abs_top)), (int(cx), int(abs_bot)), max(2, int(S*0.035)))

    shoulder_x = chest_w * 0.96 + S*(0.04 + 0.08*back_f + 0.06*mass)
    delt_r = S*(0.085 + 0.10*back_f + 0.06*mass)
    arm_r = S*(0.065 + 0.085*arms_f + 0.03*mass)
    bicep_r = S*(0.075 + 0.105*arms_f + 0.03*chest_f)
    sl = (cx - shoulder_x, shoulder_y)
    sr = (cx + shoulder_x, shoulder_y)

    arm_poses = []
    for side in (-1, 1):
        sh = sl if side < 0 else sr

        if pose_id >= 0:
            pulse = 1.0 + 0.16 * math.sin(anim_t * 12)
            if pose_id == 0:
                elbow = (cx + side*(shoulder_x + S*(0.28 + 0.30*mass)), shoulder_y - S*0.02)
                hand = (cx + side*(shoulder_x + S*(0.08 + 0.20*mass)), shoulder_y - S*(0.60 + 0.28*mass))
                bic_r = bicep_r * pulse * 1.42
                bic_pos = ((sh[0]+elbow[0])*0.5, (sh[1]+elbow[1])*0.5 - S*0.12)
            elif pose_id == 1:
                if side == -1:
                    elbow = (sh[0] - S*0.34, shoulder_y + S*0.12)
                    hand = (sh[0] - S*0.20, shoulder_y - S*0.30)
                    bic_pos = (elbow[0]-S*0.06, elbow[1]-S*0.04)
                else:
                    elbow = (sh[0] + S*0.10, shoulder_y + S*0.32)
                    hand = (sh[0] + S*0.28, shoulder_y + S*0.58)
                    bic_pos = ((sh[0]+elbow[0])*0.5, (sh[1]+elbow[1])*0.5)
                bic_r = bicep_r * 1.25
            elif pose_id == 2:
                elbow = (cx + side*(shoulder_x*0.65), shoulder_y + S*0.18)
                hand = (cx + side*S*0.14, shoulder_y + S*0.02)
                bic_pos = ((sh[0]+elbow[0])*0.5, (sh[1]+elbow[1])*0.5 - S*0.06)
                bic_r = bicep_r * pulse * 1.35
            elif pose_id == 3:
                elbow = (sh[0] + side*S*(0.35 + 0.25*mass), shoulder_y - S*0.28)
                hand = (cx + side*S*0.16, shoulder_y - S*0.50)
                bic_pos = ((sh[0]+elbow[0])*0.5, (sh[1]+elbow[1])*0.5)
                bic_r = bicep_r * 1.2
            else:
                elbow = (sh[0] + side*S*(0.42 + 0.26*mass), shoulder_y + S*0.18)
                hand = (sh[0] + side*S*(0.68 + 0.25*mass), shoulder_y - S*0.08)
                bic_pos = ((sh[0]+elbow[0])*0.5, (sh[1]+elbow[1])*0.5 - S*0.06)
                bic_r = bicep_r * pulse * 1.25
        elif exercising == 1 and flexing:
            elbow = (sh[0] + side*S*0.20, shoulder_y + S*0.16)
            hand = (sh[0] + side*S*0.14, shoulder_y - S*0.22)
            bic_pos = ((sh[0]+elbow[0])*0.5, (sh[1]+elbow[1])*0.5)
            bic_r = bicep_r * 1.15
        elif exercising == 2 and flexing:
            ph = math.sin(rep_phase * math.pi)
            elbow = (sh[0] + side*S*0.16, shoulder_y + S*(0.52 - 0.24*ph))
            hand = (sh[0] + side*S*0.14, shoulder_y + S*(0.94 - 0.58*ph))
            bic_pos = ((sh[0]+elbow[0])*0.5, (sh[1]+elbow[1])*0.5)
            bic_r = bicep_r * 1.15
        elif exercising == 5 and flexing:
            ph = (math.sin(rep_phase * math.pi) + 1)*0.5
            elbow = (sh[0] + side*S*0.18, shoulder_y + S*0.38)
            hand = (sh[0] + side*S*0.24, shoulder_y + S*(0.68 - 0.52*ph))
            bic_pos = ((sh[0]+elbow[0])*0.5, (sh[1]+elbow[1])*0.5 - S*0.08)
            bic_r = bicep_r * (1.0 + 0.35*ph)
        elif flexing:
            pulse = 1.0 + 0.16*math.sin(anim_t*13)
            elbow = (cx + side*(shoulder_x + S*(0.28+0.30*mass)), shoulder_y - S*0.02)
            hand = (cx + side*(shoulder_x + S*(0.08+0.22*mass)), shoulder_y - S*(0.62+0.26*mass))
            bic_pos = ((sh[0]+elbow[0])*0.5, (sh[1]+elbow[1])*0.5 - S*0.10)
            bic_r = bicep_r * pulse * 1.35
        else:
            sw = math.sin(anim_t*10)*0.09*S if walking else 0
            dir_sw = sw if side < 0 else -sw
            elbow = (sh[0] + side*S*(0.24+0.28*mass+0.10*back_f),
                     shoulder_y + S*(0.24+0.10*mass) + dir_sw*0.4)
            hand = (sh[0] + side*S*(0.38+0.40*mass+0.10*back_f),
                    shoulder_y + S*(0.54+0.18*mass) + dir_sw)
            bic_pos = ((sh[0]+elbow[0])*0.5 + side*S*0.04,
                       (sh[1]+elbow[1])*0.5 - S*0.04)
            bic_r = bicep_r

        arm_poses.append((side, sh, elbow, hand, bic_pos, bic_r))

    for side, sh, elbow, hand, bic_pos, bic_r in arm_poses:
        capsule(screen, skin_col, sh, elbow, arm_r, outline_col, out_w)
        bx, by = int(bic_pos[0]), int(bic_pos[1])
        br = max(2, int(bic_r))
        pygame.draw.circle(screen, skin_col, (bx, by), br)
        pygame.draw.circle(screen, outline_col, (bx, by), br, max(1, out_w//2))
        if arms_f > 0.3:
            pygame.draw.arc(screen, VEIN, (bx-br*0.7, by-br*0.7, br*1.4, br*1.4),
                            0.3, 2.2, max(2, int(S*0.038)))
        capsule(screen, skin_col, elbow, hand, arm_r*0.86, outline_col, out_w)
        fx, fy = int(hand[0]), int(hand[1])
        fist_r = int(arm_r*1.06)
        pygame.draw.circle(screen, skin_col, (fx, fy), fist_r)
        pygame.draw.circle(screen, outline_col, (fx, fy), fist_r, max(1, out_w//2))
        sx, sy = int(sh[0]), int(sh[1])
        dr = int(delt_r)
        pygame.draw.circle(screen, skin_col, (sx, sy), dr)
        pygame.draw.circle(screen, outline_col, (sx, sy), dr, max(1, out_w//2))

    if exercising == 1 and flexing:
        bar_y = int(shoulder_y - S*0.22)
        x1, x2 = int(cx - shoulder_x - S*0.35), int(cx + shoulder_x + S*0.35)
        bw = max(4, int(S*0.08))
        pygame.draw.line(screen, STEEL, (x1, bar_y), (x2, bar_y), bw)
        for dx in (x1, x2):
            pygame.draw.circle(screen, RUBBER, (dx, bar_y), int(S*0.17))
            pygame.draw.circle(screen, STEEL_D, (dx, bar_y), int(S*0.17), 2)
    elif exercising == 2 and flexing:
        ph = math.sin(rep_phase * math.pi)
        bar_y = int(shoulder_y + S*(0.94 - 0.58*ph))
        x1, x2 = int(cx - S*0.48), int(cx + S*0.48)
        bw = max(4, int(S*0.08))
        pygame.draw.line(screen, STEEL, (x1, bar_y), (x2, bar_y), bw)
        for dx in (x1, x2):
            pygame.draw.circle(screen, RUBBER, (dx, bar_y), int(S*0.16))
            pygame.draw.circle(screen, STEEL_D, (dx, bar_y), int(S*0.16), 2)
    elif exercising == 5 and flexing:
        ph = (math.sin(rep_phase * math.pi) + 1)*0.5
        bar_y = int(shoulder_y + S*(0.68 - 0.52*ph))
        x1, x2 = int(cx - S*0.34), int(cx + S*0.34)
        bw = max(3, int(S*0.07))
        pygame.draw.line(screen, STEEL, (x1, bar_y), (x2, bar_y), bw)
        for dx in (x1, x2):
            pygame.draw.circle(screen, RUBBER, (dx, bar_y), int(S*0.13))

    neck_r = S*(0.085 + 0.06*mass + 0.03*back_f)
    neck_top = shoulder_y - 0.21*S
    capsule(screen, skin_col, (cx, shoulder_y + 0.03*S), (cx, neck_top),
            neck_r, outline_col, out_w)

    head_r = S*(0.33 + 0.04*mass)
    head_y = neck_top - head_r*0.85
    hx, hy = int(cx), int(head_y)
    hr = int(head_r)
    pygame.draw.circle(screen, skin_col, (hx, hy), hr)
    pygame.draw.circle(screen, outline_col, (hx, hy), hr, out_w)
    pygame.draw.arc(screen, (45, 30, 20), (hx-hr, hy-hr, hr*2, hr*2),
                    0.3, math.pi-0.3, max(4, int(hr*0.26)))

    if has_band:
        band_h = max(3, int(head_r*0.21))
        band_w = int(head_r*2.02)
        brect = pygame.Rect(hx - band_w//2, hy - int(head_r*0.50), band_w, band_h)
        pygame.draw.rect(screen, RED, brect, border_radius=3)
        pygame.draw.rect(screen, outline_col, brect, 1, border_radius=3)

    eye_dx = head_r*0.31
    eye_y = head_y - head_r*0.02
    eye_r = max(2, int(head_r*0.12))
    pygame.draw.circle(screen, outline_col, (int(cx-eye_dx), int(eye_y)), eye_r)
    pygame.draw.circle(screen, outline_col, (int(cx+eye_dx), int(eye_y)), eye_r)
    bw = max(2, int(head_r*0.11))
    pygame.draw.line(screen, outline_col,
                     (int(cx-eye_dx-eye_r), int(eye_y-eye_r*2.0)),
                     (int(cx-eye_dx+eye_r), int(eye_y-eye_r*1.3)), bw)
    pygame.draw.line(screen, outline_col,
                     (int(cx+eye_dx+eye_r), int(eye_y-eye_r*2.0)),
                     (int(cx+eye_dx-eye_r), int(eye_y-eye_r*1.3)), bw)
    mouth_y = int(head_y + head_r*0.36)
    if pose_id >= 0 or flexing:
        mrect = pygame.Rect(int(cx-head_r*0.28), int(mouth_y-head_r*0.08),
                            int(head_r*0.56), int(head_r*0.18))
        pygame.draw.rect(screen, WHITE, mrect, border_radius=3)
        pygame.draw.rect(screen, outline_col, mrect, 1, border_radius=3)
    else:
        pygame.draw.line(screen, outline_col,
                         (int(cx-head_r*0.26), mouth_y),
                         (int(cx+head_r*0.26), mouth_y), max(2, int(head_r*0.11)))

pressed = {b["key"]: False for b in buttons}
prev_ex_tap = False
prev_pose_tap = False

# Состояние игры и меню
game_state = "title"  # "title" | "playing"
menu_open = False
menu_from = "game"
input_lock = 0.0

menu_btn_rect = pygame.Rect(WIDTH - 115, 8, 107, max(36, int(fs * 1.5)))

def build_title_buttons():
    bw_t = int(WIDTH * 0.74)
    bh_t = max(62, min(int(HEIGHT * 0.078), 115))
    x_t = (WIDTH - bw_t) // 2
    gap_t = max(16, int(HEIGHT * 0.018))
    total_h = 3 * bh_t + 2 * gap_t
    start_y = int(HEIGHT * 0.60)
    if start_y + total_h > HEIGHT - int(HEIGHT * 0.04):
        start_y = HEIGHT - int(HEIGHT * 0.04) - total_h
    keys = ["start", "settings", "exit"]
    labels = ["СТАРТ", "НАСТРОЙКИ", "ВЫХОД"]
    res = []
    for i in range(3):
        res.append({
            "rect": pygame.Rect(x_t, start_y + i * (bh_t + gap_t), bw_t, bh_t),
            "key": keys[i],
            "label": labels[i]
        })
    return res

title_buttons = build_title_buttons()

def build_menu_buttons():
    bw_m = int(WIDTH * 0.74)
    bh_m = max(44, int(HEIGHT * 0.065))
    x_m = (WIDTH - bw_m) // 2
    start_y = int(HEIGHT * 0.24)
    step = bh_m + max(10, int(HEIGHT * 0.015))
    close_label = "НАЗАД" if menu_from == "title" else "ПРОДОЛЖИТЬ ИГРУ"
    labels = [
        f"МУЗЫКА: {'ВКЛ' if music_on else 'ВЫКЛ'}",
        f"ГРОМКОСТЬ: {int(music_vol*100)}%  (ЛЕВО - / ПРАВО +)",
        f"РОСТ: x{growth_mult:.1f}",
        "СБРОС ПРОГРЕССА",
        close_label,
    ]
    keys = ["music", "vol_toggle", "growth", "reset", "close"]
    res = []
    for i, (lbl, key) in enumerate(zip(labels, keys)):
        res.append({"rect": pygame.Rect(x_m, start_y + i*step, bw_m, bh_m),
                    "label": lbl, "key": key})
    return res

menu_buttons = build_menu_buttons()
prev_menu_tap = False

def update_buttons():
    for k in pressed: pressed[k] = False
    tapped_ex = None
    tapped_pose = False
    if pygame.mouse.get_pressed()[0]:
        pos = pygame.mouse.get_pos()
        for b in buttons:
            if b["rect"].collidepoint(pos):
                pressed[b["key"]] = True
        for eb in ex_buttons:
            if eb["rect"].collidepoint(pos):
                tapped_ex = eb["idx"]
        if pressed["pose"]:
            tapped_pose = True
    return tapped_ex, tapped_pose

def start_stage_routine():
    if player["stage_cooldown"] > 0:
        add_msg(f"Отдохни перед выходом ({player['stage_cooldown']:.0f}с)")
        return
    player["stage_time"] = STAGE_ROUTINE
    player["stage_cooldown"] = STAGE_ROUTINE + STAGE_COOLDOWN
    player["pose_id"] = 0
    add_msg("ВЫСТУПЛЕНИЕ НАЧАЛОСЬ!")

def finish_stage_routine():
    tm = total_muscle()
    bal = get_balance()
    energy_factor = 0.7 + 0.3 * (player["energy"] / player["max_energy"])
    score = int((tm * 0.55 + player["str"] * 8.0) * bal * energy_factor)
    prize = max(40, score * 2)
    player["money"] += prize
    player["energy"] = max(20, player["energy"] - 15)
    add_msg(f"ОЦЕНКА: {score} | +${prize}")
    add_float(player["x"], player["y"] - S_player*1.8, f"+${prize}", GOLD, "big")
    spawn_particles(player["x"], player["y"] - S_player*0.5, GOLD, count=24, speed=200, life=0.8, size=5)
    for _ in range(6):
        flashes.append({"x": player["x"] + random.uniform(-90, 90),
                        "y": player["y"] - random.uniform(30, 100),
                        "life": 0.25})
    player["pose_id"] = -1

# ===================== ЭКРАН ЗАГРУЗКИ / ТИТУЛЬНЫЙ ЭКРАН =====================
title_particles = []
def update_title_particles(dt):
    if len(title_particles) < 45 and random.random() < 0.4:
        title_particles.append({
            "x": random.uniform(0, WIDTH),
            "y": HEIGHT + random.uniform(0, 40),
            "vx": random.uniform(-18, 18),
            "vy": random.uniform(-75, -30),
            "r": random.uniform(2.0, 5.0),
            "life": random.uniform(2.5, 5.0),
            "max": 5.0,
            "col": random.choice([GOLD, YELLOW, (255, 140, 60), CYAN])
        })
    for p in title_particles[:]:
        p["life"] -= dt
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        if p["life"] <= 0 or p["y"] < -20:
            title_particles.remove(p)

def draw_styled_text(text, x, y, fnt, fill_col, outline_col, outline_w=4, shadow_offset=5):
    # Тень
    sh = fnt.render(text, True, (10, 10, 15))
    screen.blit(sh, sh.get_rect(center=(int(x + shadow_offset), int(y + shadow_offset))))
    # Контур
    for ox, oy in [(-outline_w,0),(outline_w,0),(0,-outline_w),(0,outline_w),
                   (-outline_w,-outline_w),(outline_w,-outline_w),
                   (-outline_w,outline_w),(outline_w,outline_w)]:
        ot = fnt.render(text, True, outline_col)
        screen.blit(ot, ot.get_rect(center=(int(x + ox), int(y + oy))))
    # Основной текст
    main_t = fnt.render(text, True, fill_col)
    screen.blit(main_t, main_t.get_rect(center=(int(x), int(y))))

def draw_title_button(btn, hover=False):
    r = btn["rect"]
    k = btn["key"]
    if k == "start":
        top_c, main_c, bot_c, sh_c = (255, 235, 110), (235, 175, 35), (175, 115, 10), (95, 60, 5)
        txt_c = (35, 20, 10)
    elif k == "settings":
        top_c, main_c, bot_c, sh_c = (120, 195, 255), (65, 130, 200), (35, 80, 140), (20, 45, 80)
        txt_c = WHITE
    else:
        top_c, main_c, bot_c, sh_c = (255, 125, 130), (195, 55, 65), (125, 25, 35), (70, 12, 18)
        txt_c = WHITE

    # Тень
    sh_rect = r.move(0, 6)
    pygame.draw.rect(screen, sh_c, sh_rect, border_radius=18)
    # Основное тело
    pygame.draw.rect(screen, main_c, r, border_radius=18)
    # Верхняя подсветка
    hl_rect = pygame.Rect(r.x + 6, r.y + 4, r.w - 12, max(8, r.h // 3))
    pygame.draw.rect(screen, top_c, hl_rect, border_radius=12)
    # Нижняя тень-кант
    pygame.draw.rect(screen, bot_c, r, 4, border_radius=18)
    # Внешняя рамка
    pygame.draw.rect(screen, OUTLINE, r, 3, border_radius=18)

    # Иконка слева + текст
    icon_x = r.x + int(r.h * 0.48)
    icon_y = r.centery
    icon_s = int(r.h * 0.24)
    if k == "start":
        tri = [(icon_x - icon_s, icon_y - icon_s), (icon_x - icon_s, icon_y + icon_s),
               (icon_x + icon_s, icon_y)]
        pygame.draw.polygon(screen, txt_c, tri)
    elif k == "settings":
        pygame.draw.circle(screen, txt_c, (icon_x, icon_y), icon_s, 4)
        pygame.draw.circle(screen, txt_c, (icon_x, icon_y), max(3, icon_s // 3), 3)
    else:
        pygame.draw.line(screen, txt_c, (icon_x - icon_s, icon_y - icon_s),
                         (icon_x + icon_s, icon_y + icon_s), 5)
        pygame.draw.line(screen, txt_c, (icon_x + icon_s, icon_y - icon_s),
                         (icon_x - icon_s, icon_y + icon_s), 5)

    # Текст по центру
    surf = title_btn_font.render(btn["label"], True, txt_c)
    surf_rect = surf.get_rect(center=(r.centerx + int(r.h * 0.16), r.centery))
    if k != "start":
        # Лёгкая тень текста
        sh_t = title_btn_font.render(btn["label"], True, sh_c)
        screen.blit(sh_t, sh_t.get_rect(center=(surf_rect.centerx + 2, surf_rect.centery + 3)))
    screen.blit(surf, surf_rect)

def draw_title_screen():
    # Градиентный фон
    top_col = (12, 16, 28)
    bot_col = (38, 18, 22)
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        r_c = int(top_col[0] + (bot_col[0] - top_col[0]) * t)
        g_c = int(top_col[1] + (bot_col[1] - top_col[1]) * t)
        b_c = int(top_col[2] + (bot_col[2] - top_col[2]) * t)
        pygame.draw.line(screen, (r_c, g_c, b_c), (0, y), (WIDTH, y))

    cx = WIDTH // 2
    hero_y = int(HEIGHT * 0.40)

    # Вращающиеся/пульсирующие лучи за героем
    rays_s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    ray_count = 14
    ray_cx, ray_cy = cx, hero_y - int(HEIGHT * 0.02)
    pulse = 0.55 + 0.45 * math.sin(anim_t * 2.2)
    for i in range(ray_count):
        ang1 = anim_t * 0.15 + i * (math.tau / ray_count)
        ang2 = ang1 + (math.tau / ray_count) * 0.42
        R = int(max(WIDTH, HEIGHT) * 0.55)
        p1 = (int(ray_cx), int(ray_cy))
        p2 = (int(ray_cx + math.cos(ang1) * R), int(ray_cy + math.sin(ang1) * R))
        p3 = (int(ray_cx + math.cos(ang2) * R), int(ray_cy + math.sin(ang2) * R))
        alpha = int((16 + 18 * pulse) * (0.7 + 0.3 * math.sin(i + anim_t * 2)))
        col = (255, 200, 70, max(5, alpha))
        pygame.draw.polygon(rays_s, col, [p1, p2, p3])
    screen.blit(rays_s, (0, 0))

    # Прожекторы сверху
    for lx, col_spot in [(int(WIDTH*0.18), (255, 220, 120, 26)),
                         (int(WIDTH*0.82), (120, 220, 255, 26))]:
        spot_s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shift = int(math.sin(anim_t * 1.3 + lx) * WIDTH * 0.08)
        pygame.draw.polygon(spot_s, col_spot, [
            (lx, 0),
            (lx - int(WIDTH*0.22) + shift, hero_y + int(HEIGHT*0.18)),
            (lx + int(WIDTH*0.22) + shift, hero_y + int(HEIGHT*0.18))
        ])
        screen.blit(spot_s, (0, 0))

    # Золотое свечение за героем
    S_hero = int(m * 0.145)
    glow_r = int(S_hero * 2.1)
    glow_s = pygame.Surface((glow_r*2, glow_r*2), pygame.SRCALPHA)
    for mult, alpha in [(1.0, 18), (0.72, 28), (0.45, 45)]:
        rr = int(glow_r * mult)
        pygame.draw.circle(glow_s, (255, 195, 60, alpha),
                           (glow_r, glow_r), rr)
    screen.blit(glow_s, (int(cx - glow_r), int(hero_y - S_hero*0.6 - glow_r)))

    # Подиум под героем
    pod_w = int(S_hero * 3.2)
    pod_h = int(S_hero * 0.62)
    pod_y = int(hero_y + S_hero * 1.12)
    pygame.draw.ellipse(screen, (30, 20, 15), (cx - pod_w//2, pod_y - pod_h//2, pod_w, pod_h))
    pygame.draw.ellipse(screen, (150, 110, 35), (cx - pod_w//2, pod_y - pod_h//2, pod_w, pod_h), 4)
    pygame.draw.ellipse(screen, (230, 185, 60), (cx - pod_w//3, pod_y - pod_h//3, pod_w*2//3, pod_h*2//3), 3)

    # Гигантский качок в анимированных позах
    pose_cycle = [0, 2, 4, 1, 3]
    hero_pose = pose_cycle[int(anim_t / 2.1) % len(pose_cycle)]
    draw_bodybuilder(
        cx, hero_y, S_hero, anim_t,
        1.0, 1.0, 1.0, 1.0, 1.0,
        SKIN_TAN, OUTLINE,
        walking=False, facing=1,
        exercising=None, rep_phase=0.0,
        flexing=True, pose_id=hero_pose,
        has_shorts=True, has_band=True
    )

    # Частицы
    for p in title_particles:
        ratio = max(0.0, p["life"] / p["max"])
        pr = max(1, int(p["r"] * ratio))
        col = p["col"]
        pygame.draw.circle(screen, col, (int(p["x"]), int(p["y"])), pr)

    # Заголовок
    float_y = math.sin(anim_t * 2.0) * 6
    title_y = int(HEIGHT * 0.12) + float_y
    title_txt = "MUSCLE LEGEND"
    draw_styled_text(title_txt, cx, title_y, title_font, GOLD, (25, 12, 5), outline_w=5, shadow_offset=6)

    sub_y = int(title_y + title_font.get_height() * 0.68)
    sub_txt = "СИМУЛЯТОР КАЧАЛКИ"
    draw_styled_text(sub_txt, cx, sub_y, subtitle_font, (245, 235, 215), (20, 15, 15), outline_w=3, shadow_offset=3)

    # Подпись позы героя
    pose_lbl = f"ПОЗА: {POSES[hero_pose]}"
    pl_s = small_font.render(pose_lbl, True, (255, 225, 130))
    screen.blit(pl_s, pl_s.get_rect(center=(cx, int(pod_y + pod_h * 0.75))))

    # Кнопки меню
    for tb in title_buttons:
        draw_title_button(tb)

    # Нижняя строка с версией / подсказкой
    hint = small_font.render("Termux / Pydroid 3 Edition  |  Music in /storage/emulated/0/", True, (160, 175, 190))
    screen.blit(hint, hint.get_rect(center=(cx, HEIGHT - max(14, int(HEIGHT * 0.025)))))

def draw_menu():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((10, 10, 15, 210))
    screen.blit(overlay, (0, 0))

    title_s = big_font.render("НАСТРОЙКИ", True, YELLOW)
    screen.blit(title_s, title_s.get_rect(center=(WIDTH//2, int(HEIGHT*0.13))))

    st_s = small_font.render("Музыка: " + music_status, True, CYAN if music_loaded else (255, 160, 120))
    screen.blit(st_s, st_s.get_rect(center=(WIDTH//2, int(HEIGHT*0.18))))

    for mb in menu_buttons:
        k = mb["key"]
        col = (100, 105, 155)
        if k == "close":
            col = (85, 150, 95)
        elif k == "reset":
            col = (160, 70, 70)
        elif k == "vol_toggle":
            col = (75, 120, 165)
        pygame.draw.rect(screen, col, mb["rect"], border_radius=12)
        pygame.draw.rect(screen, WHITE, mb["rect"], 2, border_radius=12)
        txt = font.render(mb["label"], True, WHITE)
        screen.blit(txt, txt.get_rect(center=mb["rect"].center))

    hint = small_font.render("Положи snoop.mp3 в /storage/emulated/0/ (рядом с game.py)", True, (200, 220, 230))
    screen.blit(hint, hint.get_rect(center=(WIDTH//2, int(HEIGHT*0.90))))

def handle_menu_click():
    global music_on, music_vol, growth_mult, menu_open, player
    pos = pygame.mouse.get_pos()
    for mb in menu_buttons:
        if mb["rect"].collidepoint(pos):
            k = mb["key"]
            if k == "music":
                music_on = not music_on
                if MIXER_OK and music_loaded:
                    if music_on:
                        pygame.mixer.music.unpause()
                        if not pygame.mixer.music.get_busy():
                            pygame.mixer.music.play(-1)
                    else:
                        pygame.mixer.music.pause()
            elif k == "vol_toggle":
                if pos[0] < WIDTH // 2:
                    music_vol = max(0.0, round(music_vol - 0.1, 1))
                else:
                    music_vol = min(1.0, round(music_vol + 0.1, 1))
                if MIXER_OK and music_loaded:
                    pygame.mixer.music.set_volume(music_vol)
            elif k == "growth":
                if growth_mult < 1.4:
                    growth_mult = 1.5
                elif growth_mult < 1.9:
                    growth_mult = 2.0
                else:
                    growth_mult = 1.0
            elif k == "reset":
                player = make_initial_player()
                add_msg("Прогресс сброшен!")
                menu_open = False
            elif k == "close":
                menu_open = False
            return True
    return False

def handle_title_click(pos):
    global game_state, menu_open, menu_from, menu_buttons, input_lock
    global prev_ex_tap, prev_pose_tap, running
    for tb in title_buttons:
        if tb["rect"].collidepoint(pos):
            if tb["key"] == "start":
                game_state = "playing"
                input_lock = 0.35
                prev_ex_tap = True
                prev_pose_tap = True
            elif tb["key"] == "settings":
                menu_from = "title"
                menu_buttons = build_menu_buttons()
                menu_open = True
            elif tb["key"] == "exit":
                running = False
            return True
    return False

def draw():
    global cam_x, cam_y
    target_cx = player["x"] - WIDTH/2
    target_cy = player["y"] - play_bottom/2
    target_cx = max(0, min(WORLD_W - WIDTH, target_cx))
    target_cy = max(0, min(WORLD_H - play_bottom, target_cy))
    cam_x += (target_cx - cam_x) * 0.12
    cam_y += (target_cy - cam_y) * 0.12

    bx = int(-cam_x)
    by = int(-cam_y)
    screen.fill((30, 32, 38))
    screen.blit(bg_surf, (bx, by))

    cur_st = current_station()
    active_ex = cur_st["ex"] if cur_st else player["selected_ex"]
    for st in stations:
        draw_station(st, active_ex, cam_x, cam_y, S_player)
    draw_bar_station(cam_x, cam_y, S_player)
    draw_stage(cam_x, cam_y)

    if player["stage_time"] > 0:
        for lx in (stage["x"]+40, stage["x"]+stage["w"]//2, stage["x"]+stage["w"]-40):
            sx_ = int(lx - cam_x)
            sy_ = int(stage["y"] - cam_y + 14)
            px_ = int(player["x"] - cam_x)
            py_ = int(player["y"] - cam_y + 40)
            poly = [(sx_, sy_), (px_ - 40, py_), (px_ + 40, py_)]
            light_s = pygame.Surface((WIDTH, play_bottom), pygame.SRCALPHA)
            pygame.draw.polygon(light_s, (255, 250, 190, 35), poly)
            screen.blit(light_s, (0, 0))

    for p in particles:
        ratio = max(0.0, p["life"]/p["max"])
        pr = max(1, int(p["r"]*ratio))
        pygame.draw.circle(screen, p["col"],
                           (int(p["x"]-cam_x), int(p["y"]-cam_y)), pr)

    for fl in flashes[:]:
        fx, fy = int(fl["x"]-cam_x), int(fl["y"]-cam_y)
        pygame.draw.circle(screen, WHITE, (fx, fy), 14)
        pygame.draw.circle(screen, YELLOW, (fx, fy), 6)

    walking = (pressed["up"] or pressed["down"] or pressed["left"] or pressed["right"])
    locked_to_station = (cur_st is not None and pressed["space"] and player["stage_time"] <= 0)
    locked_to_bar = (in_bar() and pressed["space"] and player["stage_time"] <= 0)
    flexing = (locked_to_station or locked_to_bar or player["pose_id"] >= 0)

    chest_f = min(1.0, player["chest"] / STAT_MAX)
    back_f  = min(1.0, player["back"] / STAT_MAX)
    arms_f  = min(1.0, player["arms"] / STAT_MAX)
    legs_f  = min(1.0, player["legs"] / STAT_MAX)
    abs_f   = min(1.0, player["abs"] / STAT_MAX)

    skin_col = SKIN
    if player["stage_time"] > 0 or player["pose_id"] >= 0:
        skin_col = SKIN_TAN
    if player["protein_timer"] > 0:
        skin_col = (250, 210, 145)

    if player["protein_timer"] > 0:
        aura_r = int(S_player * (1.6 + 0.12*math.sin(anim_t*8)))
        aura_s = pygame.Surface((aura_r*2, aura_r*2), pygame.SRCALPHA)
        pygame.draw.circle(aura_s, (255, 220, 90, 45), (aura_r, aura_r), aura_r)
        screen.blit(aura_s, (int(player["x"]-cam_x - aura_r),
                             int(player["y"]-cam_y - S_player*0.4 - aura_r)))

    ex_for_draw = player["selected_ex"] if (cur_st is not None and player["stage_time"] <= 0) else None
    flex_for_draw = True if player["pose_id"] >= 0 else flexing

    draw_bodybuilder(
        int(player["x"] - cam_x), int(player["y"] - cam_y), S_player, anim_t,
        chest_f, back_f, arms_f, legs_f, abs_f,
        skin_col, OUTLINE,
        walking=walking and not locked_to_station and not locked_to_bar,
        facing=player["facing"],
        exercising=ex_for_draw, rep_phase=player["rep_progress"],
        flexing=flex_for_draw,
        pose_id=player["pose_id"], pose_anim=player["pose_anim"],
        has_shorts=True, has_band=(total_muscle() >= 30)
    )

    if (player["pose_id"] >= 0 or player["stage_time"] > 0) and random.random() < 0.35:
        px = player["x"] - cam_x + random.uniform(-S_player*1.1, S_player*1.1)
        py = player["y"] - cam_y + random.uniform(-S_player*1.2, S_player*0.4)
        particles.append({
            "x": px + cam_x, "y": py + cam_y,
            "vx": random.uniform(-15, 15), "vy": random.uniform(-45, -15),
            "life": 0.45, "max": 0.45, "col": GOLD, "r": random.uniform(2, 4)
        })

    for ft in float_texts:
        ratio = max(0.0, ft["life"]/ft["max"])
        fnt = big_font if ft["size"] == "big" else small_font
        surf = fnt.render(ft["text"], True, ft["color"])
        surf.set_alpha(int(255 * ratio))
        screen.blit(surf, surf.get_rect(center=(int(ft["x"]-cam_x),
                                                int(ft["y"]-cam_y - (1-ratio)*32))))

    # HUD
    hud_bg = pygame.Surface((WIDTH, int(fs*4.6)), pygame.SRCALPHA)
    hud_bg.fill((15, 20, 18, 175))
    screen.blit(hud_bg, (0, 0))

    tm = total_muscle()
    title = get_title()
    y_h = 5
    screen.blit(font.render(f"Масса: {tm:.0f}   Сила: {player['str']:.1f}   ${player['money']}   [{title}]", True, WHITE), (8, y_h))
    y_h += fs + 1

    bars = [
        ("ГР", player["chest"], (235, 140, 90)),
        ("СП", player["back"],  (115, 190, 245)),
        ("РУ", player["arms"],  (240, 190, 100)),
        ("НО", player["legs"],  (130, 220, 130)),
        ("ПР", player["abs"],   (220, 140, 220)),
    ]
    bw_max = (WIDTH - 36) // 5
    bh0 = max(12, int(fs*0.68))
    for i, (lbl, val, col) in enumerate(bars):
        bx0 = 8 + i * (bw_max + 4)
        pygame.draw.rect(screen, (45, 45, 55), (bx0, y_h, bw_max, bh0), border_radius=4)
        fw = int(bw_max * min(1.0, val/STAT_MAX))
        if fw > 0:
            pygame.draw.rect(screen, col, (bx0, y_h, fw, bh0), border_radius=4)
        pygame.draw.rect(screen, WHITE, (bx0, y_h, bw_max, bh0), 1, border_radius=4)
        txt = small_font.render(f"{lbl} {val:.0f}", True, WHITE)
        screen.blit(txt, (bx0+3, y_h-1))
    y_h += bh0 + 3

    en_w = int(WIDTH * 0.42)
    en_h = max(9, int(fs*0.52))
    pygame.draw.rect(screen, (40, 50, 40), (8, y_h, en_w, en_h), border_radius=4)
    ef = int(en_w * max(0, player["energy"]) / player["max_energy"])
    pygame.draw.rect(screen, (80, 220, 120) if player["energy"] > 25 else (230, 90, 70), (8, y_h, ef, en_h), border_radius=4)
    pygame.draw.rect(screen, WHITE, (8, y_h, en_w, en_h), 1, border_radius=4)
    screen.blit(small_font.render(f"Энергия {int(player['energy'])}%", True, WHITE), (12+en_w, y_h-2))

    info_txt = f"Упр: {EXERCISES[player['selected_ex']]['name']}"
    if locked_to_station:
        info_txt += "  (в тренажёре)"
    if locked_to_bar:
        info_txt += "  (пьёт протеин)"
    if player["combo"] >= 2:
        info_txt += f"  КОМБО x{player['combo']}"
    if player["protein_timer"] > 0:
        info_txt += f"  ПАМП x{PROTEIN_MULT:.0f} ({player['protein_timer']:.0f}с)"
    if player["stage_time"] > 0:
        info_txt += f"  ВЫСТУПЛЕНИЕ ({player['stage_time']:.1f}с)"
    screen.blit(small_font.render(info_txt, True, YELLOW if (player["combo"]>=2 or player["protein_timer"]>0 or player["stage_time"]>0) else (220,225,220)), (8, y_h))

    if player["pose_id"] >= 0:
        ptxt = big_font.render(f"ПОЗА: {POSES[player['pose_id']]}", True, GOLD)
        screen.blit(ptxt, ptxt.get_rect(center=(WIDTH//2, int(fs*5.2))))

    msg_y = int(fs*6.3)
    for msg in messages:
        surf = font.render(msg["text"], True, (255, 255, 140))
        screen.blit(surf, surf.get_rect(center=(WIDTH//2, msg_y)))
        msg_y += fs + 6

    pygame.draw.rect(screen, (50, 60, 80), menu_btn_rect, border_radius=8)
    pygame.draw.rect(screen, WHITE, menu_btn_rect, 2, border_radius=8)
    mtxt = small_font.render("НАСТР.", True, WHITE)
    screen.blit(mtxt, mtxt.get_rect(center=menu_btn_rect.center))

    for b in buttons:
        col = BTN_ACT if pressed[b["key"]] else (BTN_POSE if b["key"]=="pose" else BTN)
        if b["key"] == "pose" and pressed[b["key"]]:
            col = BTN_POSEA
        pygame.draw.rect(screen, col, b["rect"], border_radius=12)
        pygame.draw.rect(screen, WHITE, b["rect"], 3, border_radius=12)
        txt = btn_font.render(b["label"], True, WHITE)
        screen.blit(txt, txt.get_rect(center=b["rect"].center))

    for eb in ex_buttons:
        sel = (eb["idx"] == player["selected_ex"])
        col = BTN_EX_A if sel else BTN_EX
        pygame.draw.rect(screen, col, eb["rect"], border_radius=8)
        pygame.draw.rect(screen, WHITE, eb["rect"], 2, border_radius=8)
        txt = ex_font.render(eb["label"], True, (25, 25, 25) if sel else WHITE)
        screen.blit(txt, txt.get_rect(center=eb["rect"].center))

running = True
while running:
    dt = clock.tick(60) / 1000.0
    anim_t += dt
    S_player = calc_S_player()

    if game_state == "title":
        update_title_particles(dt)

    if input_lock > 0:
        input_lock = max(0.0, input_lock - dt)

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if menu_open:
                handle_menu_click()
            elif game_state == "title":
                handle_title_click(e.pos)
            else:
                if menu_btn_rect.collidepoint(e.pos):
                    menu_from = "game"
                    menu_buttons = build_menu_buttons()
                    menu_open = True

    if game_state == "title":
        if menu_open:
            draw_title_screen()
            draw_menu()
        else:
            draw_title_screen()
        pygame.display.flip()
        continue

    # === РЕЖИМ ИГРЫ ===
    if not menu_open and input_lock <= 0:
        if player["protein_timer"] > 0:
            player["protein_timer"] = max(0.0, player["protein_timer"] - dt)
        if player["combo_timer"] > 0:
            player["combo_timer"] -= dt
            if player["combo_timer"] <= 0:
                player["combo"] = 0
        if player["stage_cooldown"] > 0:
            player["stage_cooldown"] = max(0.0, player["stage_cooldown"] - dt)
        if player["pose_timer"] > 0:
            player["pose_timer"] -= dt
            if player["pose_timer"] <= 0:
                player["pose_id"] = -1

        if player["stage_time"] > 0:
            player["stage_time"] -= dt
            phase = int((STAGE_ROUTINE - player["stage_time"]) / 1.8)
            player["pose_id"] = phase % len(POSES)
            if player["stage_time"] <= 0:
                finish_stage_routine()

        tapped_ex, tapped_pose = update_buttons()

        if tapped_ex is not None and not prev_ex_tap:
            player["selected_ex"] = tapped_ex
            player["rep_progress"] = 0.0
        prev_ex_tap = (tapped_ex is not None)

        if tapped_pose and not prev_pose_tap and player["stage_time"] <= 0:
            if on_stage():
                start_stage_routine()
            else:
                player["pose_id"] = (player["pose_id"] + 1) % len(POSES)
                player["pose_timer"] = 3.2
                add_msg(f"Поза: {POSES[player['pose_id']]}")
                spawn_particles(player["x"], player["y"] - S_player*0.5, GOLD, count=8, speed=90, size=3)
        prev_pose_tap = tapped_pose

        cur_st = current_station()
        locked_to_station = (cur_st is not None and pressed["space"] and player["stage_time"] <= 0)
        locked_to_bar = (in_bar() and pressed["space"] and player["stage_time"] <= 0)

        if cur_st is not None:
            player["selected_ex"] = cur_st["ex"]

        if locked_to_station:
            ax_w, ay_w = get_station_anchor(cur_st, S_player)
            player["x"] += (ax_w - player["x"]) * 0.35
            player["y"] += (ay_w - player["y"]) * 0.35
            if player["pose_id"] >= 0:
                player["pose_id"] = -1
        elif locked_to_bar:
            bx_w, by_w = get_bar_anchor(S_player)
            player["x"] += (bx_w - player["x"]) * 0.25
            player["y"] += (by_w - player["y"]) * 0.25
            if player["pose_id"] >= 0:
                player["pose_id"] = -1
        elif player["stage_time"] <= 0:
            moved = False
            if pressed["up"]:    player["y"] -= player["speed"]; moved = True
            if pressed["down"]:  player["y"] += player["speed"]; moved = True
            if pressed["left"]:  player["x"] -= player["speed"]; player["facing"] = -1; moved = True
            if pressed["right"]: player["x"] += player["speed"]; player["facing"] = 1; moved = True
            if moved and player["pose_id"] >= 0:
                player["pose_id"] = -1
                player["pose_timer"] = 0

        pad_w = S_player * 0.9
        player["x"] = max(pad_w, min(WORLD_W - pad_w, player["x"]))
        player["y"] = max(int(WORLD_H*0.12) + pad_w, min(WORLD_H - pad_w, player["y"]))

        if cur_st is not None and pressed["space"] and player["stage_time"] <= 0:
            if player["energy"] > 2:
                mult = PROTEIN_MULT if player["protein_timer"] > 0 else 1.0
                player["rep_progress"] += dt * mult * MACHINE_BONUS * growth_mult / REP_TIME
                player["energy"] = max(0.0, player["energy"] - ENERGY_DRAIN*dt)
                if player["rep_progress"] >= 1.0:
                    player["rep_progress"] -= 1.0
                    player["combo"] += 1
                    player["combo_timer"] = 2.4
                    combo_mult = 1.0 + min(0.6, player["combo"]*0.05)

                    ex = EXERCISES[cur_st["ex"]]
                    rate = mult * MACHINE_BONUS * combo_mult * growth_mult * 0.85

                    player["chest"] = min(STAT_MAX, player["chest"] + ex["chest"]*rate)
                    player["back"]  = min(STAT_MAX, player["back"]  + ex["back"]*rate)
                    player["arms"]  = min(STAT_MAX, player["arms"]  + ex["arms"]*rate)
                    player["legs"]  = min(STAT_MAX, player["legs"]  + ex["legs"]*rate)
                    player["abs"]   = min(STAT_MAX, player["abs"]   + ex["abs"]*rate)
                    player["str"]   = min(50.0, player["str"] + ex["str"]*rate)

                    spawn_particles(player["x"], player["y"] - S_player*0.4, CYAN,
                                    count=5, speed=85, life=0.38, size=3)
                    add_float(player["x"], player["y"] - S_player*1.45,
                              f"+{ex['str']*rate:.1f} S", CYAN)

                    tm_now = total_muscle()
                    new_idx = 0
                    for idx_t, (thr, _) in enumerate(TITLES):
                        if tm_now >= thr: new_idx = idx_t
                    if new_idx > player["last_promo_idx"] and player["last_promo_idx"] >= 0:
                        add_msg(f"НОВЫЙ ТИТУЛ: {TITLES[new_idx][1]}!")
                        spawn_particles(player["x"], player["y"]-S_player*0.5, GOLD, count=20, speed=180, size=5)
                    player["last_promo_idx"] = new_idx
            else:
                if random.random() < 0.05:
                    add_msg("Нет энергии! Выпей протеин в баре")
        else:
            player["rep_progress"] *= 0.82

        if in_bar() and pressed["space"] and player["stage_time"] <= 0:
            if player["money"] >= PROTEIN_COST:
                player["bar_progress"] += dt / 0.45
                if player["bar_progress"] >= 1.0:
                    player["bar_progress"] = 0.0
                    player["money"] -= PROTEIN_COST
                    player["energy"] = player["max_energy"]
                    player["protein_timer"] = PROTEIN_TIME
                    add_msg(f"Протеин выпит! -${PROTEIN_COST}, Энергия 100%, ПАМП x2!")
                    add_float(player["x"], player["y"] - S_player*1.5, "ПАМП x2!", CYAN, "big")
                    spawn_particles(player["x"], player["y"], CYAN, count=16, speed=140, size=4)
            else:
                if player["bar_progress"] == 0.0:
                    add_msg(f"Нужно ${PROTEIN_COST}! Заработай на сцене (ПОЗА)")
                player["bar_progress"] = 0.0
        else:
            player["bar_progress"] = 0.0

        if not (pressed["space"] and (cur_st is not None or in_bar())):
            if player["stage_time"] <= 0:
                player["energy"] = min(player["max_energy"],
                                       player["energy"] + ENERGY_REGEN*dt)

        for p in particles[:]:
            p["life"] -= dt
            p["x"] += p["vx"]*dt
            p["y"] += p["vy"]*dt
            p["vy"] += 220*dt
            if p["life"] <= 0:
                particles.remove(p)

        for fl in flashes[:]:
            fl["life"] -= dt
            if fl["life"] <= 0:
                flashes.remove(fl)

        for ft in float_texts[:]:
            ft["life"] -= dt
            if ft["life"] <= 0:
                float_texts.remove(ft)

        for msg in messages[:]:
            msg["life"] -= dt
            if msg["life"] <= 0:
                messages.remove(msg)

    draw()
    if menu_open:
        draw_menu()
    pygame.display.flip()

pygame.quit()