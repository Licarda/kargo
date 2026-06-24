import pygame
import random
import math
import os
import pickle

pygame.init()

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Kargo Şehri - Manhattan Edition")

clock = pygame.time.Clock()
FPS = 60
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 20)
big_font = pygame.font.Font(None, 48)
tiny_font = pygame.font.Font(None, 16)

# ─── RENKLER ────────────────────────────────────────────────────────────────
WHITE      = (255, 255, 255)
BLACK      = (0,   0,   0)
RED        = (200, 50,  50)
DARK_RED   = (139, 0,   0)
LIGHT_GREEN= (144, 238, 144)
YELLOW     = (255, 255, 0)
GOLD       = (255, 215, 0)
ORANGE     = (255, 165, 0)
BROWN      = (139, 69,  19)
GRAY       = (128, 128, 128)
DARK_GRAY  = (64,  64,  64)
ZONE_GREEN = (0,   255, 0)
GREEN_MONEY= (0,   200, 0)
DARK_GREEN_MONEY=(0,150, 0)
SKIN       = (255, 200, 150)
SKIN_SHADOW= (220, 170, 120)
JEANS      = (50,  50,  150)
DARK_BLUE  = (0,   0,   139)
HAIR       = (50,  30,  20)
TREE_GREEN = (34,  139, 34)
SHOE       = (60,  60,  60)
BELT       = (40,  40,  40)
SHIRT      = (50,  150, 255)
VEST       = (255, 100, 0)
SHADOW     = (30,  30,  30)
DASHBOARD_BG    = (15,  15,  20)
DASHBOARD_BORDER= (50,  200, 255)
SAND       = (244, 164, 96)
DELIVERY_ZONE_GREEN = (0, 200, 0)
ROAD_ASPHALT= (35, 35,  38)
ROAD_LANE  = (55,  55,  58)
SIDEWALK   = (190, 185, 175)
CROSSWALK  = (220, 220, 200)
FACTORY_ROOF= (175,175, 185)
BUILDING_SHADOW=(10,10,10)

ROOF_COLORS = [
    (200, 70,  70),  (180, 90,  60),  (140, 140, 150),
    (220, 120, 60),  (120, 120, 160), (160, 120, 80),
    (200, 100, 100), (170, 170, 120), (220, 200, 170),
    (150, 150, 170), (180, 60,  100), (100, 180, 100),
    (80,  160, 200), (200, 180, 80),  (160, 80,  160),
    (60,  140, 120), (220, 140, 100), (100, 100, 200),
]

SPECIAL_COLORS = {
    "market":    (255, 220, 80),
    "okul":      (220, 180, 255),
    "kafe":      (220, 170, 120),
    "kutuphane": (170, 120, 70),
    "bank":      (120, 220, 255),
    "itfaiye":   (255, 70,  70),
    "karakol":   (70,  70,  220),
    "hastane":   (255, 255, 255),
    "otel":      (255, 200, 100),
    "muzeum":    (180, 160, 120),
    "park_binasi":(80, 180, 80),
    "spor":      (255, 100, 50),
}

CAR_COLORS = [
    (210, 210, 215), (230, 230, 230), (180, 180, 185),
    (55,  55,  65),  (215, 45,  45),  (45,  115, 215),
    (45,  215, 45),  (215, 215, 45),  (215, 145, 45),
    (175, 45,  175), (45,  175, 215), (215, 175, 45),
    (115, 115, 215), (215, 115, 115), (115, 215, 115),
    (255, 120, 0),   (0,   180, 160), (160, 0,   80),
]

TRUCK_COLORS = [
    (75,  75,  85),  (95,  95,  105), (55,  55,  65),
    (115, 75,  55),  (135, 135, 145), (85,  85,  95),
    (145, 95,  75),  (105, 105, 115), (65,  65,  75),
    (120, 60,  40),  (80,  100, 80),  (100, 80,  60),
]

WORLD_WIDTH  = 4000
WORLD_HEIGHT = 4000

# ─── GÖREV TİPLERİ ──────────────────────────────────────────────────────────
MISSION_TYPES = {
    "normal": {
        "label": "NORMAL",
        "color": (100, 200, 100),
        "reward": 100,
        "time_limit": None,
        "icon": "📦",
        "desc": "Standart kargo",
    },
    "acil": {
        "label": "ACİL",
        "color": (255, 80, 80),
        "reward": 300,
        "time_limit": 60,
        "icon": "🚨",
        "desc": "60 saniyede teslim!",
    },
    "agir_yuk": {
        "label": "AĞIR YÜK",
        "color": (180, 120, 60),
        "reward": 150,
        "time_limit": None,
        "icon": "⚠️",
        "desc": "Sadece Tır alabilir",
    },
    "vip": {
        "label": "VIP",
        "color": (255, 215, 0),
        "reward": 500,
        "time_limit": 90,
        "icon": "⭐",
        "desc": "90 sn, büyük ödül!",
    },
}

# ─── KAYIT SİSTEMİ ────────────────────────────────────────────────────────────
SAVE_FILE = "savegame.dat"

def save_game(player, garage, money, total_deliveries, failed_missions, 
              current_mission, mission_timer, target_info):
    """Oyun durumunu kaydeder"""
    save_data = {
        "player_x": player.x,
        "player_y": player.y,
        "vehicle_level": player.vehicle_level,
        "has_package": player.has_package,
        "direction": player.direction,
        "money": money,
        "total_deliveries": total_deliveries,
        "failed_missions": failed_missions,
        "current_mission": current_mission,
        "mission_timer": mission_timer,
        "target_info": target_info,
        "garage_packages": [(p["x"], p["y"], p["mission"]) for p in garage.packages],
        "timestamp": pygame.time.get_ticks()
    }
    
    try:
        with open(SAVE_FILE, "wb") as f:
            pickle.dump(save_data, f)
        return True, "Oyun kaydedildi!"
    except Exception as e:
        return False, f"Kayıt hatası: {e}"

def load_game():
    """Oyun durumunu yükler"""
    if not os.path.exists(SAVE_FILE):
        return None, "Kayıt dosyası bulunamadı!"
    
    try:
        with open(SAVE_FILE, "rb") as f:
            save_data = pickle.load(f)
        return save_data, "Oyun yüklendi!"
    except Exception as e:
        return None, f"Yükleme hatası: {e}"

def delete_save():
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)
        return True
    return False

# ─── KAMERA ─────────────────────────────────────────────────────────────────
class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0

    def update(self, tx, ty):
        self.x = tx - SCREEN_WIDTH  // 2
        self.y = ty - SCREEN_HEIGHT // 2
        self.x = max(0, min(WORLD_WIDTH  - SCREEN_WIDTH,  self.x))
        self.y = max(0, min(WORLD_HEIGHT - SCREEN_HEIGHT, self.y))

    def apply(self, x, y):
        return x - self.x, y - self.y

    def in_view(self, x, y, w=0, h=0, margin=250):
        sx, sy = self.apply(x, y)
        return not (sx > SCREEN_WIDTH + margin or sx + w < -margin or
                    sy > SCREEN_HEIGHT + margin or sy + h < -margin)

# ─── YARDIMCI FONKSİYONLAR ──────────────────────────────────────────────────
def draw_roof_detail(surface, camera, bx, by, bw, bh, roof_color):
    x, y = camera.apply(bx, by)
    pygame.draw.rect(surface, BUILDING_SHADOW,
                     pygame.Rect(int(x+6), int(y+6), int(bw), int(bh)))
    pygame.draw.rect(surface, roof_color,
                     pygame.Rect(int(x), int(y), int(bw), int(bh)))
    dark = tuple(max(0, c - 30) for c in roof_color)
    for ti in range(0, bw, 10):
        for tj in range(0, bh, 10):
            if (ti // 10 + tj // 10) % 2 == 0:
                tx, ty2 = camera.apply(bx + ti, by + tj)
                pygame.draw.rect(surface, dark,
                                 pygame.Rect(int(tx), int(ty2), 8, 8))
    border = tuple(max(0, c - 55) for c in roof_color)
    pygame.draw.rect(surface, border,
                     pygame.Rect(int(x), int(y), int(bw), int(bh)), 2)

def _draw_roof_item(surface, x, y, item_type):
    if item_type == "anten":
        pygame.draw.line(surface, (160,160,160), (x, y-12), (x, y+4), 2)
        pygame.draw.line(surface, (160,160,160), (x-5, y-8), (x+5, y-8), 2)
        pygame.draw.circle(surface, (255,50,50), (x, y-12), 2)
    elif item_type == "klima":
        pygame.draw.rect(surface, (200,200,200), pygame.Rect(x-6,y-5,12,10))
        pygame.draw.rect(surface, (120,120,120), pygame.Rect(x-6,y-5,12,10), 1)
        pygame.draw.line(surface, (150,150,150), (x-4,y), (x+4,y), 1)
    elif item_type == "panel":
        pygame.draw.rect(surface, (50,90,200), pygame.Rect(x-8,y-5,16,10))
        pygame.draw.line(surface, (100,160,255), (x-6,y), (x+6,y), 1)
        pygame.draw.line(surface, (100,160,255), (x,y-3), (x,y+3), 1)
    elif item_type == "tank":
        pygame.draw.circle(surface, (160,160,160), (x,y), 6)
        pygame.draw.circle(surface, (120,120,120), (x,y), 6, 1)
        pygame.draw.line(surface, (140,140,140), (x,y-6),(x,y-10),2)
    else:
        pygame.draw.rect(surface, (140,90,40), pygame.Rect(x-4,y-10,8,10))
        pygame.draw.rect(surface, (180,120,60), pygame.Rect(x-5,y-11,10,3))

# ─── BİNA ───────────────────────────────────────────────────────────────────
class Building:
    def __init__(self, x, y, w, h, b_type="normal"):
        self.x, self.y, self.width, self.height = x, y, w, h
        self.rect = pygame.Rect(int(x), int(y), int(w), int(h))
        self.b_type = b_type
        self.has_package = False
        self.is_target   = False
        self.mission_type = "normal"

        self.delivery_x = x
        self.delivery_y = y + h + 4
        self.delivery_w = w
        self.delivery_h = 18

        self.roof_color = SPECIAL_COLORS.get(b_type, random.choice(ROOF_COLORS))
        self.border_color = tuple(max(0, c - 55) for c in self.roof_color)

        self.roof_details = []
        for _ in range(random.randint(2, 6)):
            dx = random.randint(6, max(7, w - 6))
            dy = random.randint(6, max(7, h - 6))
            self.roof_details.append((dx, dy, random.choice(["anten","klima","panel","baca","tank"])))

        self.windows = []
        cols = max(1, w // 14)
        rows = max(1, h // 14)
        for ci in range(cols):
            for ri in range(rows):
                wx = 6 + ci * (w - 8) // max(1, cols)
                wy = 6 + ri * (h - 8) // max(1, rows)
                self.windows.append((wx, wy))

    def get_delivery_rect(self):
        return pygame.Rect(int(self.delivery_x), int(self.delivery_y),
                           int(self.delivery_w),  int(self.delivery_h))

    def set_as_target(self, v, mission_type="normal"):
        self.is_target    = v
        self.mission_type = mission_type

    def draw(self, surface, camera):
        if not camera.in_view(self.x, self.y, self.width, self.height):
            return

        if self.is_target:
            mc = MISSION_TYPES[self.mission_type]["color"]
            dx, dy = camera.apply(self.delivery_x, self.delivery_y)
            dr = pygame.Rect(int(dx), int(dy), int(self.delivery_w), int(self.delivery_h))
            pygame.draw.rect(surface, mc, dr)
            pygame.draw.rect(surface, WHITE, dr, 2)
            lbl = tiny_font.render("TESLIMAT", True, WHITE)
            surface.blit(lbl, lbl.get_rect(center=dr.center))

        draw_roof_detail(surface, camera, self.x, self.y, self.width, self.height, self.roof_color)
        x, y = camera.apply(self.x, self.y)

        for wx, wy in self.windows:
            wpx, wpy = camera.apply(self.x + wx, self.y + wy)
            lit = random.random() < 0.5
            wc  = (220, 230, 180) if lit else (80, 100, 130)
            pygame.draw.rect(surface, wc, pygame.Rect(int(wpx), int(wpy), 5, 5))

        for dx, dy, dt in self.roof_details:
            dpx, dpy = camera.apply(self.x + dx, self.y + dy)
            _draw_roof_item(surface, int(dpx), int(dpy), dt)

        label = self.b_type.upper()
        if self.b_type in SPECIAL_COLORS:
            lbl = tiny_font.render(label, True, WHITE)
            lr  = lbl.get_rect(center=(int(x + self.width//2), int(y + 10)))
            pygame.draw.rect(surface, (0,0,0,180), lr.inflate(6,3))
            surface.blit(lbl, lr)
        elif self.b_type == "apartman":
            lbl = tiny_font.render("🏢", True, WHITE)
            surface.blit(lbl, (int(x + self.width//2 - 8), int(y + 6)))
        elif self.b_type == "villa":
            lbl = tiny_font.render("🏠", True, WHITE)
            surface.blit(lbl, (int(x + self.width//2 - 8), int(y + 6)))
        elif self.b_type == "ofis":
            lbl = tiny_font.render("🏢", True, WHITE)
            surface.blit(lbl, (int(x + self.width//2 - 8), int(y + 6)))
        elif self.b_type == "depo":
            lbl = tiny_font.render("📦", True, WHITE)
            surface.blit(lbl, (int(x + self.width//2 - 8), int(y + 6)))

        if self.is_target:
            ix, iy = camera.apply(self.x + self.width//2, self.y + self.height//2)
            mc  = MISSION_TYPES[self.mission_type]["color"]
            ico = small_font.render(MISSION_TYPES[self.mission_type]["icon"], True, mc)
            surface.blit(ico, ico.get_rect(center=(int(ix), int(iy) - 20)))

# ─── FABRİKA ────────────────────────────────────────────────────────────────
class Factory:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.width, self.height = x, y, w, h
        self.rect = pygame.Rect(int(x), int(y), int(w), int(h))
        self.has_package = False
        self.is_target   = False
        self.mission_type = "normal"
        self.factory_number = random.randint(100, 999)

        self.delivery_x = x
        self.delivery_y = y + h + 4
        self.delivery_w = w
        self.delivery_h = 18

        self.chimneys = []
        for _ in range(random.randint(2,4)):
            cx = random.randint(15, max(16, w-15))
            cy = random.randint(10, max(11, h-20))
            self.chimneys.append((cx, cy, random.randint(8, 14)))

        self.roof_windows = []
        for _ in range(random.randint(3,6)):
            self.roof_windows.append((random.randint(8, max(9,w-8)),
                                       random.randint(8, max(9,h-8))))

    def get_delivery_rect(self):
        return pygame.Rect(int(self.delivery_x), int(self.delivery_y),
                           int(self.delivery_w),  int(self.delivery_h))

    def set_as_target(self, v, mission_type="normal"):
        self.is_target    = v
        self.mission_type = mission_type

    def draw(self, surface, camera):
        if not camera.in_view(self.x, self.y, self.width, self.height):
            return

        if self.is_target:
            mc = MISSION_TYPES[self.mission_type]["color"]
            dx, dy = camera.apply(self.delivery_x, self.delivery_y)
            dr = pygame.Rect(int(dx), int(dy), int(self.delivery_w), int(self.delivery_h))
            pygame.draw.rect(surface, mc, dr)
            pygame.draw.rect(surface, WHITE, dr, 2)
            lbl = tiny_font.render("TESLIMAT", True, WHITE)
            surface.blit(lbl, lbl.get_rect(center=dr.center))

        x, y = camera.apply(self.x, self.y)
        pygame.draw.rect(surface, (20,20,20),
                         pygame.Rect(int(x+6),int(y+6),int(self.width),int(self.height)))
        pygame.draw.rect(surface, FACTORY_ROOF,
                         pygame.Rect(int(x),int(y),int(self.width),int(self.height)))
        
        for i in range(0, self.width, 22):
            lx,_ = camera.apply(self.x+i, self.y)
            pygame.draw.line(surface,(160,160,170),(int(lx),int(y)),(int(lx),int(y+self.height)),1)
        for j in range(0, self.height, 22):
            _,ly = camera.apply(self.x, self.y+j)
            pygame.draw.line(surface,(160,160,170),(int(x),int(ly)),(int(x+self.width),int(ly)),1)
            
        nt = tiny_font.render(f"🏭 FABRİKA #{self.factory_number}", True,(200,200,200))
        nr = nt.get_rect(center=(int(x+self.width//2),int(y+11)))
        pygame.draw.rect(surface,(40,40,50),nr.inflate(8,3))
        surface.blit(nt, nr)
        
        for wx,wy in self.roof_windows:
            wpx,wpy = camera.apply(self.x+wx, self.y+wy)
            pygame.draw.rect(surface,(200,220,240),pygame.Rect(int(wpx-4),int(wpy-4),8,8))
            pygame.draw.rect(surface,(150,180,200),pygame.Rect(int(wpx-4),int(wpy-4),8,8),1)
            
        for cx,cy,ch in self.chimneys:
            cpx,cpy = camera.apply(self.x+cx, self.y+cy)
            pygame.draw.rect(surface,(25,25,25),pygame.Rect(int(cpx-4),int(cpy-ch-4),10,ch+4))
            pygame.draw.rect(surface,(150,150,160),pygame.Rect(int(cpx-3),int(cpy-ch),6,ch))
            pygame.draw.rect(surface,(180,180,190),pygame.Rect(int(cpx-5),int(cpy-ch-2),10,4))
            for d in range(3):
                pygame.draw.circle(surface,(200,200,200),
                                   (int(cpx+random.randint(-6,6)),int(cpy-ch-5-d*8)),
                                   random.randint(3,7))
        pygame.draw.rect(surface,(90,90,100),
                         pygame.Rect(int(x),int(y),int(self.width),int(self.height)),2)

        if self.is_target:
            ix,iy = camera.apply(self.x+self.width//2, self.y+self.height//2)
            mc   = MISSION_TYPES[self.mission_type]["color"]
            ico  = small_font.render(MISSION_TYPES[self.mission_type]["icon"], True, mc)
            surface.blit(ico, ico.get_rect(center=(int(ix),int(iy)-20)))

# ─── YOL ────────────────────────────────────────────────────────────────────
class Road:
    def __init__(self, x, y, w, h, is_horizontal=True, is_avenue=False):
        self.rect = pygame.Rect(int(x), int(y), int(w), int(h))
        self.is_horizontal = is_horizontal
        self.is_avenue = is_avenue

    def draw(self, surface, camera):
        if not camera.in_view(self.rect.x, self.rect.y, self.rect.width, self.rect.height):
            return
        x, y = camera.apply(self.rect.x, self.rect.y)
        W, H = self.rect.width, self.rect.height

        pygame.draw.rect(surface, ROAD_ASPHALT, pygame.Rect(int(x),int(y),int(W),int(H)))

        sw = 6 if self.is_avenue else 4
        sw_color = SIDEWALK
        if self.is_horizontal:
            pygame.draw.rect(surface, sw_color, pygame.Rect(int(x),int(y),int(W),sw))
            pygame.draw.rect(surface, sw_color, pygame.Rect(int(x),int(y+H-sw),int(W),sw))
        else:
            pygame.draw.rect(surface, sw_color, pygame.Rect(int(x),int(y),sw,int(H)))
            pygame.draw.rect(surface, sw_color, pygame.Rect(int(x+W-sw),int(y),sw,int(H)))

        if self.is_horizontal:
            mid_y = int(y + H//2)
            pygame.draw.line(surface, YELLOW, (int(x),mid_y),(int(x+W),mid_y),2)
            for lx in range(self.rect.x+40, self.rect.x+W-40, 70):
                lsx,_ = camera.apply(lx, 0)
                pygame.draw.rect(surface, (200,200,180), pygame.Rect(int(lsx),mid_y-1,35,2))
        else:
            mid_x = int(x + W//2)
            pygame.draw.line(surface, YELLOW, (mid_x,int(y)),(mid_x,int(y+H)),2)
            for ly in range(self.rect.y+40, self.rect.y+H-40, 70):
                _,lsy = camera.apply(0, ly)
                pygame.draw.rect(surface, (200,200,180), pygame.Rect(mid_x-1,int(lsy),2,35))

        if self.is_avenue:
            cw_color = CROSSWALK
            if self.is_horizontal:
                for cx in range(self.rect.x+60, self.rect.x+W-60, 200):
                    csx,_ = camera.apply(cx, 0)
                    for si in range(0,H-sw*2,6):
                        if si%12==0:
                            pygame.draw.rect(surface,cw_color,
                                             pygame.Rect(int(csx),int(y+sw+si),18,5))
            else:
                for cy in range(self.rect.y+60, self.rect.y+H-60, 200):
                    _,csy = camera.apply(0, cy)
                    for si in range(0,W-sw*2,6):
                        if si%12==0:
                            pygame.draw.rect(surface,cw_color,
                                             pygame.Rect(int(x+sw+si),int(csy),5,18))

# ─── PARK ───────────────────────────────────────────────────────────────────
class Park:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.width, self.height = x, y, w, h
        self.rect = pygame.Rect(int(x),int(y),int(w),int(h))
        shades = [(34,139,34),(40,160,40),(30,140,30),(50,180,50),(45,170,45)]
        self.bg_color = random.choice(shades)
        self.trees   = [(x+random.randint(12,max(13,w-12)),
                          y+random.randint(12,max(13,h-12)),
                          random.randint(12,22)) for _ in range(random.randint(5,14))]
        self.benches = [(x+random.randint(18,max(19,w-18)),
                          y+random.randint(18,max(19,h-18))) for _ in range(random.randint(1,4))]
        self.flowers = [(x+random.randint(8,max(9,w-8)),
                          y+random.randint(8,max(9,h-8)),
                          random.choice([(255,0,0),(255,20,147),(255,215,0),(255,165,0)]))
                         for _ in range(random.randint(5,12))]

    def draw(self, surface, camera):
        if not camera.in_view(self.x, self.y, self.width, self.height):
            return
        x, y = camera.apply(self.x, self.y)
        pygame.draw.rect(surface, self.bg_color,
                         pygame.Rect(int(x),int(y),int(self.width),int(self.height)))
        pygame.draw.line(surface, SAND,
                         (int(x+self.width//2),int(y)),
                         (int(x+self.width//2),int(y+self.height)),2)
        pygame.draw.line(surface, SAND,
                         (int(x),int(y+self.height//2)),
                         (int(x+self.width),int(y+self.height//2)),2)
        for fx,fy,fc in self.flowers:
            fpx,fpy = camera.apply(fx,fy)
            pygame.draw.circle(surface,fc,(int(fpx),int(fpy)),4)
            pygame.draw.circle(surface,(0,100,0),(int(fpx),int(fpy+4)),2)
        for tx,ty,ts in self.trees:
            tpx,tpy = camera.apply(tx,ty)
            pygame.draw.ellipse(surface,(15,35,15),(int(tpx-ts//2+3),int(tpy-ts//4+3),ts,ts//2))
            pygame.draw.rect(surface,(80,40,20),pygame.Rect(int(tpx-2),int(tpy-ts//4),4,ts//3))
            pygame.draw.circle(surface,TREE_GREEN,(int(tpx),int(tpy)),ts//2)
            pygame.draw.circle(surface,(0,80,0),(int(tpx),int(tpy)),ts//2,1)
        for bx,by in self.benches:
            bpx,bpy = camera.apply(bx,by)
            pygame.draw.rect(surface,BROWN,pygame.Rect(int(bpx-12),int(bpy-2),24,4))
            pygame.draw.rect(surface,(100,60,30),pygame.Rect(int(bpx-10),int(bpy-10),20,8))
        pygame.draw.rect(surface,(0,80,0),
                         pygame.Rect(int(x),int(y),int(self.width),int(self.height)),2)

# ─── AĞAÇ ───────────────────────────────────────────────────────────────────
class Tree:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.size = random.randint(14, 24)

    def draw(self, surface, camera):
        x, y = camera.apply(self.x, self.y)
        if not camera.in_view(self.x-self.size, self.y-self.size, self.size*2, self.size*2):
            return
        pygame.draw.ellipse(surface,(15,35,15),(int(x-self.size//2+3),int(y-self.size//4+3),self.size,self.size//2))
        pygame.draw.rect(surface,(80,40,20),pygame.Rect(int(x-2),int(y-self.size//4),4,self.size//3))
        pygame.draw.circle(surface,TREE_GREEN,(int(x),int(y)),self.size//2)
        pygame.draw.circle(surface,(0,80,0),(int(x),int(y)),self.size//2,1)

# ─── GARAJ ──────────────────────────────────────────────────────────────────
class Garage:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.width  = 200
        self.height = 140
        self.rect   = pygame.Rect(int(x), int(y), int(self.width), int(self.height))
        self.packages    = []
        self.max_packages = 10
        self.spawn_timer  = 0
        self.mission_pool = []
        self._refill_mission_pool()
        self.safety_zone = pygame.Rect(int(x-30), int(y-30), 
                                       int(self.width+60), int(self.height+60))

    def _refill_mission_pool(self):
        self.mission_pool = (["normal"]*5 + ["acil"]*3 +
                              ["agir_yuk"]*3 + ["vip"]*2)
        random.shuffle(self.mission_pool)

    def get_mission_type(self):
        if not self.mission_pool:
            self._refill_mission_pool()
        return self.mission_pool.pop()

    def update(self):
        self.spawn_timer += 1
        if self.spawn_timer > 22 and len(self.packages) < self.max_packages:
            mx = random.randint(25, self.width-25)
            my = random.randint(30, self.height-30)
            mt = self.get_mission_type()
            self.packages.append({"x": self.x+mx, "y": self.y+my, "mission": mt})
            self.spawn_timer = 0

    def collect_package(self, player_rect, vehicle_level):
        for i, p in enumerate(self.packages):
            pr = pygame.Rect(int(p["x"]-8),int(p["y"]-8),16,16)
            if player_rect.colliderect(pr):
                mt = p["mission"]
                if mt == "agir_yuk" and vehicle_level < 3:
                    return None, "Ağır yük için Tır gerekli!"
                del self.packages[i]
                return mt, None
        return None, "Paket yok!"

    def is_in_safety_zone(self, x, y):
        return self.safety_zone.collidepoint(x, y)

    def draw(self, surface, camera):
        if not camera.in_view(self.x, self.y, self.width, self.height):
            return
        x, y = camera.apply(self.x, self.y)
        
        pygame.draw.rect(surface, (255, 255, 0, 30), 
                        pygame.Rect(int(x-30), int(y-30), 
                                   int(self.width+60), int(self.height+60)), 2)
        
        pygame.draw.rect(surface,(25,25,25),pygame.Rect(int(x+5),int(y+5),int(self.width),int(self.height)))
        pygame.draw.rect(surface,(145,145,145),pygame.Rect(int(x),int(y),int(self.width),int(self.height)))
        pygame.draw.rect(surface,BLACK,pygame.Rect(int(x),int(y),int(self.width),int(self.height)),3)
        for i in range(0,self.width,22):
            for j in range(0,self.height,22):
                if (i+j)%2==0:
                    px,py=camera.apply(self.x+i,self.y+j)
                    pygame.draw.rect(surface,(162,162,162),pygame.Rect(int(px),int(py),11,11))
        dw=55; dx2=x+self.width//2-dw//2; dy2=y+self.height-32
        pygame.draw.rect(surface,(95,95,95),pygame.Rect(int(dx2),int(dy2),dw,32))
        pygame.draw.rect(surface,BLACK,pygame.Rect(int(dx2),int(dy2),dw,32),2)
        for i in range(3):
            lx=dx2+dw*(i+1)//4
            pygame.draw.line(surface,BLACK,(int(lx),int(dy2)),(int(lx),int(dy2+32)),1)
        title=big_font.render("KARGO GARAJI",True,DARK_RED)
        tr=title.get_rect(center=(int(x+self.width//2),int(y+22)))
        pygame.draw.rect(surface,WHITE,tr.inflate(16,6))
        pygame.draw.rect(surface,DARK_RED,tr.inflate(16,6),2)
        surface.blit(title,tr)
        for p in self.packages:
            px2,py2=camera.apply(p["x"],p["y"])
            mc=MISSION_TYPES[p["mission"]]["color"]
            pygame.draw.rect(surface,BROWN,pygame.Rect(int(px2-8),int(py2-6),16,12))
            pygame.draw.rect(surface,mc,pygame.Rect(int(px2-8),int(py2-6),16,12),2)

# ─── TRAFİK ARAÇLARI ──────────────────────────────────────────────────────
class TrafficCar:
    def __init__(self, x, y, direction, road_rect, lane_offset=0, is_horizontal=True):
        self.x, self.y   = x, y
        self.direction    = direction
        self.road_rect    = road_rect
        self.lane_offset  = lane_offset
        self.is_horizontal= is_horizontal
        self.is_npc       = True
        self.alive        = True
        self.turn_counter = 0
        self.collision_cooldown = 0

        if random.random() < 0.30:
            self.vtype = "truck"
            self.color = random.choice(TRUCK_COLORS)
            self.cargo_color = random.choice([(180,120,60),(140,140,150),(100,160,100)])
            self.size  = (50, 26)
            self.speed = random.uniform(1.5, 3.5)
            self.fine = 30  # Ceza miktarı
        else:
            self.vtype = "car"
            self.color = random.choice(CAR_COLORS)
            self.cargo_color = None
            base_w = random.choice([30, 34, 36])
            self.size  = (base_w, random.choice([17,19,20]))
            self.speed = random.uniform(2.0, 5.0)
            self.fine = 15  # Ceza miktarı

    def update(self, garage, player_rect=None):
        if self.collision_cooldown > 0:
            self.collision_cooldown -= 1

        if garage.is_in_safety_zone(self.x, self.y):
            if self.direction == "right":
                self.direction = "left"
            elif self.direction == "left":
                self.direction = "right"
            elif self.direction == "up":
                self.direction = "down"
            elif self.direction == "down":
                self.direction = "up"
            if self.is_horizontal:
                self.x += -10 if self.direction == "left" else 10
            else:
                self.y += -10 if self.direction == "up" else 10
            self.turn_counter += 1
            if self.turn_counter > 10:
                self.alive = False
            return None, 0

        # Oyuncu ile çarpışma kontrolü
        if player_rect and self.collision_cooldown == 0:
            car_rect = self.get_rect()
            if car_rect.colliderect(player_rect):
                self.collision_cooldown = 30
                if self.is_horizontal:
                    player_rect.x -= 30 if self.direction == "right" else -30
                else:
                    player_rect.y -= 30 if self.direction == "down" else -30
                return "car_collision", self.fine

        if self.is_horizontal:
            ty = self.road_rect.y + self.road_rect.height//2 + self.lane_offset
            if abs(self.y - ty) > 1:
                self.y += 0.6 if self.y < ty else -0.6
        else:
            tx = self.road_rect.x + self.road_rect.width//2 + self.lane_offset
            if abs(self.x - tx) > 1:
                self.x += 0.6 if self.x < tx else -0.6

        if   self.direction == "right": self.x += self.speed
        elif self.direction == "left":  self.x -= self.speed
        elif self.direction == "down":  self.y += self.speed
        elif self.direction == "up":    self.y -= self.speed

        if not self.road_rect.collidepoint(self.x, self.y):
            self.alive = False
            
        if self.turn_counter > 10:
            self.alive = False
            
        return None, 0

    def draw(self, surface, camera):
        x, y = camera.apply(self.x, self.y)
        w, h = self.size
        if x > SCREEN_WIDTH+60 or x < -60 or y > SCREEN_HEIGHT+60 or y < -60:
            return

        going_right = self.direction in ("right","down")

        if self.is_horizontal:
            pygame.draw.ellipse(surface,(20,20,20),(int(x-w//2+5),int(y-h//2+5),w,h))
            if self.vtype == "truck":
                pygame.draw.rect(surface,self.color,
                                 pygame.Rect(int(x-w//2),int(y-h//2),int(w*0.65),h))
                cab_x = int(x+w*0.15) if going_right else int(x-w//2)
                pygame.draw.rect(surface,(100,105,115),
                                 pygame.Rect(cab_x,int(y-h//2),int(w*0.35),h))
                cam_x = cab_x+2
                pygame.draw.rect(surface,(180,210,240),
                                 pygame.Rect(cam_x,int(y-h//2+3),int(w*0.30),h-6))
                for i in range(1,4):
                    lx=int(x-w//2 + i*(w*0.60/4))
                    pygame.draw.line(surface,(70,70,80),(lx,int(y-h//2+2)),(lx,int(y+h//2-2)),1)
                fx=int(x+w//2-3) if going_right else int(x-w//2+3)
                pygame.draw.circle(surface,(255,255,180),(fx,int(y-h//4)),3)
                pygame.draw.circle(surface,(255,255,180),(fx,int(y+h//4)),3)
            else:
                pygame.draw.rect(surface,self.color,
                                 pygame.Rect(int(x-w//2),int(y-h//2),w,h))
                pygame.draw.rect(surface,DARK_GRAY,
                                 pygame.Rect(int(x-w//2),int(y-h//2),w,h),1)
                cx2=int(x+w//4) if going_right else int(x-w//4-8)
                pygame.draw.rect(surface,(180,210,240),
                                 pygame.Rect(cx2,int(y-h//2+3),9,h-6))
                rx=int(x-w//4-6) if going_right else int(x+w//4)
                pygame.draw.rect(surface,(160,190,220),
                                 pygame.Rect(rx,int(y-h//2+3),6,h-6))
                pygame.draw.line(surface,DARK_GRAY,(int(x),int(y-h//2+2)),(int(x),int(y+h//2-2)),1)
                fx=int(x+w//2-3) if going_right else int(x-w//2+3)
                pygame.draw.circle(surface,(255,255,180),(fx,int(y-h//4)),3)
                pygame.draw.circle(surface,(255,255,180),(fx,int(y+h//4)),3)
        else:
            going_down = self.direction == "down"
            pygame.draw.ellipse(surface,(20,20,20),(int(x-h//2+5),int(y-w//2+5),h,w))
            if self.vtype == "truck":
                pygame.draw.rect(surface,self.color,
                                 pygame.Rect(int(x-h//2),int(y-w//2),h,int(w*0.65)))
                cab_y=int(y+w*0.15) if going_down else int(y-w//2)
                pygame.draw.rect(surface,(100,105,115),
                                 pygame.Rect(int(x-h//2),cab_y,h,int(w*0.35)))
                pygame.draw.rect(surface,(180,210,240),
                                 pygame.Rect(int(x-h//2+3),cab_y+2,h-6,int(w*0.30)))
                for i in range(1,4):
                    ly2=int(y-w//2+i*(w*0.60/4))
                    pygame.draw.line(surface,(70,70,80),(int(x-h//2+2),ly2),(int(x+h//2-2),ly2),1)
                fy=int(y+w//2-3) if going_down else int(y-w//2+3)
                pygame.draw.circle(surface,(255,255,180),(int(x-h//4),fy),3)
                pygame.draw.circle(surface,(255,255,180),(int(x+h//4),fy),3)
            else:
                pygame.draw.rect(surface,self.color,
                                 pygame.Rect(int(x-h//2),int(y-w//2),h,w))
                pygame.draw.rect(surface,DARK_GRAY,
                                 pygame.Rect(int(x-h//2),int(y-w//2),h,w),1)
                cy2=int(y+w//4) if going_down else int(y-w//4-8)
                pygame.draw.rect(surface,(180,210,240),
                                 pygame.Rect(int(x-h//2+3),cy2,h-6,9))
                ry=int(y-w//4-6) if going_down else int(y+w//4)
                pygame.draw.rect(surface,(160,190,220),
                                 pygame.Rect(int(x-h//2+3),ry,h-6,6))
                pygame.draw.line(surface,DARK_GRAY,(int(x-h//2+2),int(y)),(int(x+h//2-2),int(y)),1)
                fy=int(y+w//2-3) if going_down else int(y-w//2+3)
                pygame.draw.circle(surface,(255,255,180),(int(x-h//4),fy),3)
                pygame.draw.circle(surface,(255,255,180),(int(x+h//4),fy),3)

    def get_rect(self):
        w,h = self.size
        return pygame.Rect(int(self.x-w//2),int(self.y-h//2),w,h)

# ─── KARAKTER ──────────────────────────────────────────────────────────────
class Character:
    def __init__(self, x, y):
        self.x, self.y    = x, y
        self.walking       = False
        self.walk_cycle    = 0
        self.has_package   = False
        self.vehicle_level = 0
        self.vehicle_names = ["Yaya","Motor","Minivan","Tır"]
        self.direction     = "down"
        self.is_npc        = False
        self.current_speed = 0.0
        self._prev_x       = x
        self._prev_y       = y
        self.angle = 0
        self.target_angle = 0

    def update(self):
        dx = self.x - self._prev_x
        dy = self.y - self._prev_y
        self.current_speed = math.hypot(dx, dy)
        self._prev_x, self._prev_y = self.x, self.y
        
        if self.current_speed > 0.5:
            self.target_angle = math.degrees(math.atan2(dy, dx))
        
        angle_diff = self.target_angle - self.angle
        angle_diff = (angle_diff + 180) % 360 - 180
        self.angle += angle_diff * 0.12
        
        if self.walking:
            self.walk_cycle = (self.walk_cycle + 0.15) % 4

    def get_speed(self):
        return [2.5, 3.5, 4.8, 6.0][self.vehicle_level]

    def draw(self, surface, camera, use_screen_coords=False):
        x, y = (self.x, self.y) if use_screen_coords else camera.apply(self.x, self.y)
        if x > SCREEN_WIDTH+100 or x < -100 or y > SCREEN_HEIGHT+100 or y < -100:
            return

        if self.vehicle_level > 0:
            vl = self.vehicle_level
            if vl == 1:
                self._draw_motorcycle(surface, x, y)
            elif vl == 2:
                self._draw_minivan(surface, x, y)
            else:
                self._draw_big_truck(surface, x, y)
            return

        # YAYA
        scale = 0.7
        wo = int(math.sin(self.walk_cycle * math.pi) * 3 * scale) if self.walking else 0
        
        pygame.draw.ellipse(surface, SHADOW, 
                           (int(x-8*scale), int(y+10*scale), 
                            int(16*scale), int(6*scale)))
        
        leg_w = int(4*scale)
        leg_h = int(10*scale)
        pygame.draw.rect(surface, JEANS, 
                        pygame.Rect(int(x-4*scale+wo*0.7), int(y+3*scale), leg_w, leg_h))
        pygame.draw.rect(surface, JEANS, 
                        pygame.Rect(int(x-wo*0.7), int(y+3*scale), leg_w, leg_h))
        
        shoe_w = int(5*scale)
        shoe_h = int(3*scale)
        pygame.draw.rect(surface, SHOE, 
                        pygame.Rect(int(x-5*scale+wo*0.8), int(y+11*scale), shoe_w, shoe_h))
        pygame.draw.rect(surface, SHOE, 
                        pygame.Rect(int(x-wo*0.8), int(y+11*scale), shoe_w, shoe_h))
        
        body_r = int(7*scale)
        pygame.draw.circle(surface, SHIRT, (int(x), int(y-1*scale)), body_r)
        pygame.draw.rect(surface, BELT, 
                        pygame.Rect(int(x-7*scale), int(y+3*scale), int(14*scale), int(2*scale)))
        
        arm_w = int(3*scale)
        ao = int(wo*0.5)
        pygame.draw.line(surface, SKIN, 
                        (int(x-7*scale), int(y-1*scale)),
                        (int(x-10*scale+ao), int(y+3*scale+ao)), int(arm_w))
        pygame.draw.line(surface, SKIN, 
                        (int(x+7*scale), int(y-1*scale)),
                        (int(x+10*scale-ao), int(y+3*scale-ao)), int(arm_w))
        
        head_r = int(5*scale)
        pygame.draw.circle(surface, SKIN, (int(x), int(y-8*scale)), head_r)
        pygame.draw.ellipse(surface, HAIR, 
                           (int(x-5*scale), int(y-12*scale), int(10*scale), int(5*scale)))
        
        eye_pos = {
            "up": [(int(x-2*scale), int(y-10*scale)), (int(x+2*scale), int(y-10*scale))],
            "down": [(int(x-2*scale), int(y-7*scale)), (int(x+2*scale), int(y-7*scale))],
            "left": [(int(x-4*scale), int(y-8*scale)), (int(x-1*scale), int(y-8*scale))],
            "right": [(int(x+1*scale), int(y-8*scale)), (int(x+4*scale), int(y-8*scale))]
        }
        for ex, ey in eye_pos.get(self.direction, eye_pos["down"]):
            pygame.draw.circle(surface, WHITE, (ex, ey), int(2*scale))
            pygame.draw.circle(surface, BLACK, (ex, ey), int(1.5*scale))
        
        if self.has_package:
            pygame.draw.circle(surface, VEST, (int(x), int(y-1*scale)), 
                              int(8*scale), int(2*scale))
            pygame.draw.rect(surface, BROWN, 
                            pygame.Rect(int(x-5*scale), int(y-13*scale), 
                                       int(10*scale), int(8*scale)))
            pygame.draw.rect(surface, BLACK, 
                            pygame.Rect(int(x-5*scale), int(y-13*scale), 
                                       int(10*scale), int(8*scale)), 1)

    def _draw_motorcycle(self, surface, x, y):
        ix, iy = int(x), int(y)
        angle_rad = math.radians(self.angle)
        
        body_surf = pygame.Surface((36, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(body_surf, (20,20,20), (0,0,36,16))
        pygame.draw.rect(body_surf, ORANGE, (2,3,28,10))
        pygame.draw.rect(body_surf, (200,80,0), (2,3,28,10), 1)
        pygame.draw.ellipse(body_surf, (40,40,40), (0,4,10,8))
        pygame.draw.ellipse(body_surf, (40,40,40), (26,4,10,8))
        pygame.draw.ellipse(body_surf, (80,80,80), (1,5,8,6))
        pygame.draw.ellipse(body_surf, (80,80,80), (27,5,8,6))
        pygame.draw.ellipse(body_surf, SKIN, (10,0,10,10))
        pygame.draw.ellipse(body_surf, (30,30,30), (9,-2,12,7))
        
        rotated = pygame.transform.rotate(body_surf, -self.angle)
        rect = rotated.get_rect(center=(ix, iy))
        surface.blit(rotated, rect)
        
        far_x = int(ix + 14 * math.cos(angle_rad))
        far_y = int(iy - 14 * math.sin(angle_rad))
        pygame.draw.circle(surface, (255,255,180), (far_x, far_y), 3)

    def _draw_minivan(self, surface, x, y):
        ix, iy = int(x), int(y)
        angle_rad = math.radians(self.angle)
        
        body_surf = pygame.Surface((44, 24), pygame.SRCALPHA)
        pygame.draw.ellipse(body_surf, (20,20,20), (0,0,44,24))
        pygame.draw.rect(body_surf, DARK_BLUE, (2,3,40,18))
        pygame.draw.rect(body_surf, (0,0,100), (2,3,40,18), 1)
        pygame.draw.rect(body_surf, (150,200,240), (26,5,14,14))
        pygame.draw.rect(body_surf, (150,200,240), (8,5,6,6))
        pygame.draw.rect(body_surf, (150,200,240), (8,12,6,6))
        pygame.draw.rect(body_surf, (0,0,80), (2,5,6,14))
        for tx, ty in [(0,6),(0,14),(36,6),(36,14)]:
            pygame.draw.ellipse(body_surf, (30,30,30), (tx, ty, 8, 8))
            pygame.draw.ellipse(body_surf, (70,70,70), (tx+1, ty+1, 6, 6))
        
        rotated = pygame.transform.rotate(body_surf, -self.angle)
        rect = rotated.get_rect(center=(ix, iy))
        surface.blit(rotated, rect)
        
        far_x = int(ix + 18 * math.cos(angle_rad))
        far_y = int(iy - 18 * math.sin(angle_rad))
        pygame.draw.circle(surface, (255,255,180), (far_x, far_y), 3)
        pygame.draw.circle(surface, (255,255,180), 
                          (int(far_x - 5 * math.sin(angle_rad)),
                           int(far_y - 5 * math.cos(angle_rad))), 3)

    def _draw_big_truck(self, surface, x, y):
        ix, iy = int(x), int(y)
        angle_rad = math.radians(self.angle)
        
        body_surf = pygame.Surface((60, 30), pygame.SRCALPHA)
        pygame.draw.ellipse(body_surf, (15,15,15), (0,0,60,30))
        pygame.draw.rect(body_surf, (80,80,90), (2,2,38,26))
        for i in range(1,5):
            lx = 2 + i*8
            pygame.draw.line(body_surf, (60,60,70), (lx,2), (lx,28), 1)
        pygame.draw.rect(body_surf, (100,105,120), (40,2,18,26))
        pygame.draw.rect(body_surf, (90,95,110), (40,2,18,26), 1)
        pygame.draw.rect(body_surf, (170,210,240), (43,5,12,20))
        pygame.draw.line(body_surf, (130,170,200), (49,5), (49,25), 1)
        for tx, ty in [(2,6),(2,16),(12,6),(12,16),(40,6),(40,16)]:
            pygame.draw.ellipse(body_surf, (25,25,25), (tx, ty, 10, 10))
            pygame.draw.ellipse(body_surf, (65,65,65), (tx+1, ty+1, 8, 8))
        
        rotated = pygame.transform.rotate(body_surf, -self.angle)
        rect = rotated.get_rect(center=(ix, iy))
        surface.blit(rotated, rect)
        
        for offset in [-6, 6]:
            far_x = int(ix + 24 * math.cos(angle_rad) + offset * math.sin(angle_rad))
            far_y = int(iy - 24 * math.sin(angle_rad) + offset * math.cos(angle_rad))
            pygame.draw.circle(surface, (255,255,180), (far_x, far_y), 4)

    def get_rect(self):
        if self.vehicle_level == 0:
            return pygame.Rect(int(self.x-8), int(self.y-10), 16, 20)
        sizes = [(18, 10), (22, 14), (30, 18)]
        sw, sh = sizes[self.vehicle_level-1]
        return pygame.Rect(int(self.x-sw//2), int(self.y-sh//2), sw, sh)

# ─── HARİTA ──────────────────────────────────────────────────────────────────
def create_city():
    roads, buildings, trees, parks, factories = [], [], [], [], []

    AVENUE_SPACING = 320
    STREET_SPACING = 160
    AVENUE_W       = 90
    STREET_W       = 55

    h_avenues = list(range(100, WORLD_HEIGHT, AVENUE_SPACING))
    for ay in h_avenues:
        roads.append(Road(0, ay-AVENUE_W//2, WORLD_WIDTH, AVENUE_W, True, is_avenue=True))

    v_avenues = list(range(100, WORLD_WIDTH, AVENUE_SPACING))
    for ax in v_avenues:
        roads.append(Road(ax-AVENUE_W//2, 0, AVENUE_W, WORLD_HEIGHT, False, is_avenue=True))

    for i in range(len(h_avenues)-1):
        y1, y2 = h_avenues[i], h_avenues[i+1]
        for sy in range(y1+STREET_SPACING, y2, STREET_SPACING):
            roads.append(Road(0, sy-STREET_W//2, WORLD_WIDTH, STREET_W, True, is_avenue=False))

    for i in range(len(v_avenues)-1):
        x1, x2 = v_avenues[i], v_avenues[i+1]
        for sx in range(x1+STREET_SPACING, x2, STREET_SPACING):
            roads.append(Road(sx-STREET_W//2, 0, STREET_W, WORLD_HEIGHT, False, is_avenue=False))

    garage_x = WORLD_WIDTH - 350
    garage_y = 150
    garage = Garage(garage_x, garage_y)
    garage_zone = pygame.Rect(garage.x-50, garage.y-50, garage.width+100, garage.height+100)

    factory_zone = pygame.Rect(100, WORLD_HEIGHT-700, 700, 600)

    road_rects = [r.rect for r in roads]

    def overlaps_road(rect):
        return any(rect.colliderect(rr) for rr in road_rects)

    normal_types   = ["normal","apartman","villa","ofis","depo"]
    special_types  = ["market","okul","kafe","kutuphane","bank","itfaiye",
                      "karakol","hastane","otel","muzeum","park_binasi","spor"]

    def try_place_building(bx, by, bw, bh, b_type, extra_zones=[]):
        if bw <= 0 or bh <= 0:
            return False
        r = pygame.Rect(bx-3, by-3, bw+6, bh+6)
        if r.colliderect(garage_zone): return False
        if overlaps_road(r): return False
        for ez in extra_zones:
            if r.colliderect(ez): return False
        if any(r.colliderect(b.rect) for b in buildings): return False
        if any(r.colliderect(p.rect) for p in parks):     return False
        if any(r.colliderect(f.rect) for f in factories): return False
        buildings.append(Building(bx, by, bw, bh, b_type))
        return True

    def try_place_factory(fx, fy, fw, fh):
        if fw <= 0 or fh <= 0: return False
        r = pygame.Rect(fx-3, fy-3, fw+6, fh+6)
        if r.colliderect(garage_zone): return False
        if overlaps_road(r): return False
        if any(r.colliderect(b.rect) for b in buildings): return False
        if any(r.colliderect(p.rect) for p in parks):     return False
        if any(r.colliderect(f.rect) for f in factories): return False
        factories.append(Factory(fx, fy, fw, fh))
        return True

    all_ys = sorted(set(
        [r.rect.y + r.rect.height for r in roads if r.is_horizontal] +
        [r.rect.y               for r in roads if r.is_horizontal]
    ))
    all_xs = sorted(set(
        [r.rect.x + r.rect.width for r in roads if not r.is_horizontal] +
        [r.rect.x                for r in roads if not r.is_horizontal]
    ))

    for xi in range(len(all_xs)-1):
        for yi in range(len(all_ys)-1):
            blk_x  = all_xs[xi]
            blk_y  = all_ys[yi]
            blk_w  = all_xs[xi+1] - blk_x
            blk_h  = all_ys[yi+1] - blk_y
            margin = 8

            if blk_w < 40 or blk_h < 40:
                continue

            cx = blk_x + blk_w//2
            cy = blk_y + blk_h//2

            if garage_zone.collidepoint(cx, cy):
                continue

            in_factory = factory_zone.collidepoint(cx, cy)

            if in_factory:
                fw = min(random.randint(120, 250), blk_w - margin*2)
                fh = min(random.randint(100, 200), blk_h - margin*2)
                if fw > 0 and fh > 0:
                    fx = blk_x + margin + random.randint(0, max(0, blk_w-margin*2-fw))
                    fy = blk_y + margin + random.randint(0, max(0, blk_h-margin*2-fh))
                    try_place_factory(fx, fy, fw, fh)
                continue

            if random.random() < 0.15:
                pw = min(random.randint(80, 200), blk_w - margin*2)
                ph = min(random.randint(70, 180), blk_h - margin*2)
                if pw > 40 and ph > 40:
                    px = blk_x + margin + random.randint(0, max(0, blk_w-margin*2-pw))
                    py = blk_y + margin + random.randint(0, max(0, blk_h-margin*2-ph))
                    pr = pygame.Rect(px-3,py-3,pw+6,ph+6)
                    if (not pr.colliderect(garage_zone) and
                        not overlaps_road(pr) and
                        not any(pr.colliderect(b.rect) for b in buildings) and
                        not any(pr.colliderect(f.rect) for f in factories)):
                        parks.append(Park(px,py,pw,ph))
                continue

            placed = 0
            max_buildings = random.randint(2, 6)
            attempts = 0
            while placed < max_buildings and attempts < 40:
                attempts += 1
                bw = min(random.randint(35, 80), blk_w - margin*2)
                bh = min(random.randint(35, 80), blk_h - margin*2)
                if bw < 25 or bh < 25:
                    continue
                bx = blk_x + margin + random.randint(0, max(0, blk_w-margin*2-bw))
                by = blk_y + margin + random.randint(0, max(0, blk_h-margin*2-bh))
                if random.random() < 0.25:
                    bt = random.choice(special_types)
                else:
                    bt = random.choice(normal_types)
                if try_place_building(bx, by, bw, bh, bt):
                    placed += 1

    for _ in range(120):
        for _ in range(15):
            tx = random.randint(20, WORLD_WIDTH-20)
            ty = random.randint(20, WORLD_HEIGHT-20)
            tr2 = pygame.Rect(tx-10,ty-10,20,20)
            if (not tr2.colliderect(garage_zone) and
                not overlaps_road(tr2) and
                not any(tr2.colliderect(b.rect) for b in buildings) and
                not any(tr2.colliderect(f.rect) for f in factories)):
                trees.append(Tree(tx,ty))
                break

    return roads, buildings, trees, parks, factories, garage

# ─── TRAFİK SPAWN ────────────────────────────────────────────────────────────
def spawn_traffic(roads, garage):
    cars = []
    for road in roads:
        count = random.randint(6,14) if road.is_avenue else random.randint(2,6)
        for _ in range(count):
            if road.is_horizontal:
                lo  = random.choice([-14, 14])
                x2  = road.rect.x + random.randint(20, road.rect.width-20)
                dr  = random.choice(["right","left"])
                y2  = road.rect.y + road.rect.height//2 + lo
            else:
                lo  = random.choice([-14, 14])
                x2  = road.rect.x + road.rect.width//2 + lo
                y2  = road.rect.y + random.randint(20, road.rect.height-20)
                dr  = random.choice(["up","down"])
            car = TrafficCar(x2, y2, dr, road.rect, lo, road.is_horizontal)
            if not garage.is_in_safety_zone(car.x, car.y):
                cars.append(car)
    return cars

# ─── HIZ GÖSTERGESİ ───────────────────────────────────────────────────────
def draw_speedometer(surface, current_speed, max_speed, vehicle_level):
    if vehicle_level == 0:
        return
    cx, cy = SCREEN_WIDTH - 95, SCREEN_HEIGHT - 95
    r = 70
    pygame.draw.circle(surface, DASHBOARD_BG, (cx,cy), r)
    pygame.draw.circle(surface, DASHBOARD_BORDER, (cx,cy), r, 2)
    pygame.draw.arc(surface, DARK_GRAY,
                    pygame.Rect(cx-r+8,cy-r+8,2*(r-8),2*(r-8)),
                    math.radians(210), math.radians(330+1), 5)
    ratio     = min(1.0, current_speed / max(0.1, max_speed))
    arc_range = math.radians(120)
    arc_end   = math.radians(210) + arc_range * ratio
    arc_color = (int(50+200*ratio), int(200-150*ratio), 50)
    if ratio > 0.01:
        pygame.draw.arc(surface, arc_color,
                        pygame.Rect(cx-r+8,cy-r+8,2*(r-8),2*(r-8)),
                        math.radians(210), arc_end, 5)
    needle_angle = math.radians(210) + arc_range * ratio
    nx = cx + int((r-14) * math.cos(needle_angle))
    ny = cy - int((r-14) * math.sin(needle_angle))
    pygame.draw.line(surface, WHITE, (cx,cy), (nx,ny), 2)
    pygame.draw.circle(surface, WHITE, (cx,cy), 5)
    spd_val = int(current_speed * 15)
    spd_txt = font.render(str(spd_val), True, WHITE)
    surface.blit(spd_txt, spd_txt.get_rect(center=(cx, cy+20)))
    kmh_txt = tiny_font.render("km/h", True, GRAY)
    surface.blit(kmh_txt, kmh_txt.get_rect(center=(cx, cy+35)))
    vn_txt = tiny_font.render(["","MOTOR","MİNİVAN","TIR"][vehicle_level], True, GOLD)
    surface.blit(vn_txt, vn_txt.get_rect(center=(cx, cy+48)))

# ─── GPS ─────────────────────────────────────────────────────────────────────
def draw_gps(surface, px, py, tx, ty):
    if tx is None: return
    dx, dy = tx-px, ty-py
    dist   = math.hypot(dx, dy)
    bg = pygame.Rect(SCREEN_WIDTH//2-130, 5, 260, 48)
    pygame.draw.rect(surface, (0,0,0), bg)
    pygame.draw.rect(surface, DASHBOARD_BORDER, bg, 2)
    surface.blit(font.render(f"📦  {int(dist//10)} m", True, WHITE),
                 (SCREEN_WIDTH//2-60, 9))
    if dist > 20:
        d = "→ DOĞU" if abs(dx)>abs(dy) and dx>0 else \
            "← BATI" if abs(dx)>abs(dy) else \
            "↓ GÜNEY" if dy>0 else "↑ KUZEY"
        surface.blit(small_font.render(d, True, (200,200,100)),
                     (SCREEN_WIDTH//2-30, 33))
    else:
        surface.blit(small_font.render("HEDEFE YAKIN!", True, ZONE_GREEN),
                     (SCREEN_WIDTH//2-55, 33))

# ─── GÖREV PANELİ ────────────────────────────────────────────────────────────
def draw_mission_panel(surface, mission_type, time_left=None):
    if not mission_type:
        return
    m   = MISSION_TYPES[mission_type]
    mc  = m["color"]
    px, py, pw, ph = 10, SCREEN_HEIGHT-120, 230, 110
    pygame.draw.rect(surface, (10,10,15), pygame.Rect(px,py,pw,ph))
    pygame.draw.rect(surface, mc,         pygame.Rect(px,py,pw,ph), 2)
    surface.blit(small_font.render(f"{m['icon']} {m['label']}", True, mc),
                 (px+10, py+10))
    surface.blit(small_font.render(f"Ödül: ${m['reward']}", True, GOLD),
                 (px+10, py+32))
    surface.blit(tiny_font.render(m['desc'], True, (180,180,180)),
                 (px+10, py+52))
    if time_left is not None:
        tc = RED if time_left < 15 else (YELLOW if time_left < 30 else WHITE)
        surface.blit(font.render(f"⏱ {int(time_left)}s", True, tc),
                     (px+10, py+70))

# ─── ESC MENÜSÜ ──────────────────────────────────────────────────────────────
def show_esc_menu(surface):
    menu_active = True
    choice = None
    
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((0, 0, 0))
    
    while menu_active:
        surface.blit(overlay, (0, 0))
        
        menu_width = 400
        menu_height = 250
        menu_x = (SCREEN_WIDTH - menu_width) // 2
        menu_y = (SCREEN_HEIGHT - menu_height) // 2
        
        pygame.draw.rect(surface, (30, 30, 50), pygame.Rect(menu_x, menu_y, menu_width, menu_height))
        pygame.draw.rect(surface, GOLD, pygame.Rect(menu_x, menu_y, menu_width, menu_height), 3)
        
        title = big_font.render("MENÜ", True, GOLD)
        surface.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, menu_y + 40)))
        
        options = [
            ("1", "Oyunu Kaydet", GREEN_MONEY),
            ("2", "Ana Menüye Dön", YELLOW),
            ("3", "Oyunu Kaydet ve Çık", ORANGE),
            ("ESC", "Devam Et", WHITE)
        ]
        
        y_pos = menu_y + 90
        for key, text, color in options:
            opt_text = font.render(f"{key}: {text}", True, color)
            rect = opt_text.get_rect(center=(SCREEN_WIDTH//2, y_pos))
            surface.blit(opt_text, rect)
            y_pos += 40
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                choice = "quit"
                menu_active = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    choice = "save"
                    menu_active = False
                elif event.key == pygame.K_2:
                    choice = "menu"
                    menu_active = False
                elif event.key == pygame.K_3:
                    choice = "save_quit"
                    menu_active = False
                elif event.key == pygame.K_ESCAPE:
                    choice = "continue"
                    menu_active = False
    
    return choice

# ─── ANA MENÜ ──────────────────────────────────────────────────────────────
def show_main_menu():
    menu_active = True
    choice = None
    
    while menu_active:
        screen.fill((20, 20, 35))
        
        title = big_font.render("KARGO ŞEHİR - ANA MENÜ", True, GOLD)
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, 100)))
        
        subtitle = small_font.render("Manhattan Edition", True, WHITE)
        screen.blit(subtitle, subtitle.get_rect(center=(SCREEN_WIDTH//2, 150)))
        
        has_save = os.path.exists(SAVE_FILE)
        
        options = []
        if has_save:
            options.append(("1", "Oyunu Yükle", ZONE_GREEN))
        options.append(("2", "Yeni Oyun Başlat", GOLD))
        if has_save:
            options.append(("3", "Kaydı Sil", RED))
        options.append(("ESC", "Çıkış", RED))
        
        y_pos = 280
        for key, text, color in options:
            opt_text = font.render(f"{key}: {text}", True, color)
            rect = opt_text.get_rect(center=(SCREEN_WIDTH//2, y_pos))
            screen.blit(opt_text, rect)
            y_pos += 50
        
        if has_save:
            try:
                with open(SAVE_FILE, "rb") as f:
                    save_data = pickle.load(f)
                info_text = small_font.render(
                    f"Son kayıt: {save_data.get('total_deliveries', 0)} teslimat, "
                    f"${save_data.get('money', 0)} para", True, (180, 180, 180)
                )
                screen.blit(info_text, info_text.get_rect(center=(SCREEN_WIDTH//2, y_pos + 40)))
            except:
                pass
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                choice = "quit"
                menu_active = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1 and has_save:
                    choice = "load"
                    menu_active = False
                elif event.key == pygame.K_2:
                    choice = "new"
                    menu_active = False
                elif event.key == pygame.K_3 and has_save:
                    choice = "delete"
                    menu_active = False
                elif event.key == pygame.K_ESCAPE:
                    choice = "quit"
                    menu_active = False
    
    return choice

# ════════════════════════════════════════════════════════════════════════════
#  ANA OYUN
# ════════════════════════════════════════════════════════════════════════════

menu_choice = show_main_menu()

if menu_choice == "quit":
    pygame.quit()
    exit()

roads, buildings, trees, parks, factories, garage = create_city()
player = Character(garage.x + garage.width//2, garage.y + garage.height + 30)
camera = Camera()
traffic = spawn_traffic(roads, garage)
spawn_tmr = 0

money = 100
message = "Garaja git! (WASD ile hareket et)"
msg_timer = 220
in_garage = False
target_obj = None
current_mission = None
mission_timer = None
total_deliveries = 0
failed_missions = 0

if menu_choice == "load":
    save_data, load_msg = load_game()
    if save_data:
        player.x = save_data["player_x"]
        player.y = save_data["player_y"]
        player.vehicle_level = save_data["vehicle_level"]
        player.has_package = save_data["has_package"]
        player.direction = save_data["direction"]
        money = save_data["money"]
        total_deliveries = save_data["total_deliveries"]
        failed_missions = save_data["failed_missions"]
        current_mission = save_data["current_mission"]
        mission_timer = save_data["mission_timer"]
        
        garage.packages = []
        for px, py, mt in save_data["garage_packages"]:
            garage.packages.append({"x": px, "y": py, "mission": mt})
        
        if save_data["target_info"]:
            tx, ty, tw, th, mt = save_data["target_info"]
            for b in buildings + factories:
                if (abs(b.x - tx) < 5 and abs(b.y - ty) < 5 and
                    abs(b.width - tw) < 5 and abs(b.height - th) < 5):
                    b.set_as_target(True, mt)
                    target_obj = b
                    break
        
        message = f"Oyun yüklendi! ${money} para"
        msg_timer = 120
    else:
        message = load_msg
        msg_timer = 120
        menu_choice = "new"

if menu_choice == "delete":
    delete_save()
    message = "Kayıt silindi!"
    msg_timer = 120

move_up = move_down = move_left = move_right = False

def clear_targets():
    for b in buildings:  b.set_as_target(False)
    for f in factories:  f.set_as_target(False)

def set_new_target(mission_type):
    global target_obj
    clear_targets()
    if mission_type == "agir_yuk":
        candidates = factories
    else:
        candidates = buildings + factories
    if not candidates:
        return False
    tgt = random.choice(candidates)
    tgt.set_as_target(True, mission_type)
    target_obj = tgt
    return True

running = True
dt_clock = pygame.time.Clock()

while running:
    dt = dt_clock.tick(FPS) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                esc_choice = show_esc_menu(screen)
                
                if esc_choice == "save":
                    target_info = None
                    if target_obj:
                        target_info = (target_obj.x, target_obj.y, 
                                     target_obj.width, target_obj.height,
                                     target_obj.mission_type)
                    
                    save_success, save_msg = save_game(
                        player, garage, money, total_deliveries, failed_missions,
                        current_mission, mission_timer, target_info
                    )
                    
                    if save_success:
                        message = "✅ Oyun kaydedildi!"
                    else:
                        message = f"❌ {save_msg}"
                    msg_timer = 120
                    
                elif esc_choice == "menu":
                    target_info = None
                    if target_obj:
                        target_info = (target_obj.x, target_obj.y, 
                                     target_obj.width, target_obj.height,
                                     target_obj.mission_type)
                    
                    save_game(
                        player, garage, money, total_deliveries, failed_missions,
                        current_mission, mission_timer, target_info
                    )
                    running = False
                    
                elif esc_choice == "save_quit":
                    target_info = None
                    if target_obj:
                        target_info = (target_obj.x, target_obj.y, 
                                     target_obj.width, target_obj.height,
                                     target_obj.mission_type)
                    
                    save_success, save_msg = save_game(
                        player, garage, money, total_deliveries, failed_missions,
                        current_mission, mission_timer, target_info
                    )
                    
                    if save_success:
                        print("Oyun kaydedildi!")
                    running = False
                    
                elif esc_choice == "continue":
                    pass
                    
                elif esc_choice == "quit":
                    running = False
            
            elif event.key in (pygame.K_UP, pygame.K_w):
                move_up   = True; player.direction = "up"
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                move_down = True; player.direction = "down"
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                move_left = True; player.direction = "left"
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                move_right= True; player.direction = "right"

            elif event.key == pygame.K_e:
                if in_garage:
                    if not player.has_package:
                        mt, err = garage.collect_package(player.get_rect(),
                                                          player.vehicle_level)
                        if mt:
                            player.has_package = True
                            current_mission    = mt
                            tl = MISSION_TYPES[mt]["time_limit"]
                            mission_timer = float(tl) if tl else None
                            if set_new_target(mt):
                                reward = MISSION_TYPES[mt]["reward"]
                                message = (f"{MISSION_TYPES[mt]['icon']} "
                                           f"{MISSION_TYPES[mt]['label']} görevi! "
                                           f"${reward} ödül")
                                msg_timer = 200
                            else:
                                message="Hedef yok!"; msg_timer=80
                        else:
                            message = err or "Paket yok!"; msg_timer=80
                    else:
                        message="Zaten paketin var!"; msg_timer=80
                else:
                    if player.has_package and target_obj:
                        if target_obj.get_delivery_rect().colliderect(player.get_rect()):
                            reward = MISSION_TYPES[current_mission]["reward"]
                            money += reward
                            total_deliveries += 1
                            player.has_package = False
                            target_obj.has_package = True
                            target_obj.set_as_target(False)
                            target_obj      = None
                            message = (f"{MISSION_TYPES[current_mission]['icon']} "
                                       f"Teslim edildi! +${reward}")
                            msg_timer = 120
                            current_mission = None
                            mission_timer   = None
                        else:
                            message = "Yeşil bölgeye git!"; msg_timer=70
                    elif not player.has_package:
                        message = "Önce paket al!"; msg_timer=70

            elif event.key in (pygame.K_1,pygame.K_2,pygame.K_3) and in_garage:
                costs = [150,300,500]
                lvl   = event.key - pygame.K_1 + 1
                if player.vehicle_level >= lvl:
                    message="Zaten bu seviyedesin!"; msg_timer=70
                elif money >= costs[lvl-1]:
                    money -= costs[lvl-1]
                    player.vehicle_level = lvl
                    names=["Motor","Minivan","Tır"]
                    message=f"{names[lvl-1]} alındı!"; msg_timer=100
                else:
                    message="Yeterli paran yok!"; msg_timer=70

        elif event.type == pygame.KEYUP:
            if event.key in (pygame.K_UP,   pygame.K_w): move_up   = False
            if event.key in (pygame.K_DOWN,  pygame.K_s): move_down = False
            if event.key in (pygame.K_LEFT,  pygame.K_a): move_left = False
            if event.key in (pygame.K_RIGHT, pygame.K_d): move_right= False

    if mission_timer is not None and player.has_package:
        mission_timer -= dt
        if mission_timer <= 0:
            player.has_package = False
            failed_missions   += 1
            money = max(0, money - 50)
            clear_targets()
            target_obj      = None
            current_mission = None
            mission_timer   = None
            message = "⏱ Süre doldu! -$50"; msg_timer=180

    # Hareket
    player.walking = False
    speed = player.get_speed()
    
    if move_up or move_down or move_left or move_right:
        player.walking = True
        
    nx, ny = player.x, player.y
    if move_left:  nx -= speed
    if move_right: nx += speed
    if move_up:    ny -= speed
    if move_down:  ny += speed

    obstacles = buildings + factories
    tr = pygame.Rect(int(nx-8), int(player.y-8), 16, 16)
    if not any(tr.colliderect(o.rect) for o in obstacles):
        player.x = nx
    tr = pygame.Rect(int(player.x-8), int(ny-8), 16, 16)
    if not any(tr.colliderect(o.rect) for o in obstacles):
        player.y = ny

    player.x = max(20, min(WORLD_WIDTH-20,  player.x))
    player.y = max(20, min(WORLD_HEIGHT-20, player.y))
    player.update()
    camera.update(player.x, player.y)

    in_garage = player.get_rect().colliderect(garage.rect)
    garage.update()

    # Trafik araçlarını güncelle ve çarpışma kontrolü
    player_rect = player.get_rect()
    for car in traffic[:]:
        result, fine = car.update(garage, player_rect)
        if result == "car_collision":
            # Sadece paket taşırken para cezası kes
            if player.has_package:
                money = max(0, money - fine)
                message = f"💥 Çarpışma! -${fine} ceza"
                msg_timer = 60
            else:
                message = f"💥 Çarpışma! (Paket yok, ceza yok)"
                msg_timer = 40
        if not car.alive:
            traffic.remove(car)

    spawn_tmr += 1
    if spawn_tmr > 28 and len(traffic) < 150:
        road = random.choice(roads)
        if road.is_horizontal:
            lo = random.choice([-14,14])
            x2 = road.rect.x+random.randint(20,road.rect.width-20)
            dr = random.choice(["right","left"])
            y2 = road.rect.y+road.rect.height//2+lo
        else:
            lo = random.choice([-14,14])
            x2 = road.rect.x+road.rect.width//2+lo
            y2 = road.rect.y+random.randint(20,road.rect.height-20)
            dr = random.choice(["up","down"])
        car = TrafficCar(x2, y2, dr, road.rect, lo, road.is_horizontal)
        if not garage.is_in_safety_zone(car.x, car.y):
            traffic.append(car)
        spawn_tmr = 0

    if msg_timer > 0:
        msg_timer -= 1
        if msg_timer == 0:
            message = ""

    # ── ÇİZİM ────────────────────────────────────────────────────────────
    if in_garage:
        screen.fill((95,95,105))
        for i in range(0,SCREEN_WIDTH,48):
            pygame.draw.line(screen,(75,75,85),(i,0),(i,SCREEN_HEIGHT),1)
        for j in range(0,SCREEN_HEIGHT,48):
            pygame.draw.line(screen,(75,75,85),(0,j),(SCREEN_WIDTH,j),1)
        pygame.draw.rect(screen,(55,55,65),pygame.Rect(0,0,45,SCREEN_HEIGHT))
        pygame.draw.rect(screen,(55,55,65),pygame.Rect(SCREEN_WIDTH-45,0,45,SCREEN_HEIGHT))
        pygame.draw.rect(screen,(55,55,65),pygame.Rect(0,0,SCREEN_WIDTH,45))
        pygame.draw.rect(screen,(55,55,65),pygame.Rect(0,SCREEN_HEIGHT-45,SCREEN_WIDTH,45))
        for i in range(0,SCREEN_WIDTH,75):
            pygame.draw.circle(screen,(255,255,190),(i+20,22),8)
            pygame.draw.circle(screen,(255,255,100),(i+20,22),4)
        for p in garage.packages:
            rx = SCREEN_WIDTH//2 - garage.width//2 + (p["x"]-garage.x)
            ry = SCREEN_HEIGHT//2 - garage.height//2 + (p["y"]-garage.y)
            mc = MISSION_TYPES[p["mission"]]["color"]
            ico= MISSION_TYPES[p["mission"]]["icon"]
            pygame.draw.rect(screen,BROWN,pygame.Rect(int(rx-9),int(ry-7),18,14))
            pygame.draw.rect(screen,mc,   pygame.Rect(int(rx-9),int(ry-7),18,14),2)
            it = tiny_font.render(ico, True, WHITE)
            screen.blit(it,(int(rx-6),int(ry-6)))
        psx = SCREEN_WIDTH//2 - garage.width//2 + (player.x - garage.x)
        psy = SCREEN_HEIGHT//2 - garage.height//2 + (player.y - garage.y)
        ox, oy = player.x, player.y
        player.x, player.y = psx, psy
        player.draw(screen, Camera(), use_screen_coords=True)
        player.x, player.y = ox, oy
        menu = pygame.Rect(SCREEN_WIDTH-230,12,215,195)
        pygame.draw.rect(screen,(12,12,18),menu)
        pygame.draw.rect(screen,GOLD,menu,2)
        screen.blit(small_font.render("── KARGO GARAJİ ──",True,GOLD),(SCREEN_WIDTH-218,22))
        items=[("[1] Motor  $150","Motor"),("[2] Minivan $300","Minivan"),("[3] Tır    $500","Tır")]
        ky=42
        for txt,_ in items:
            screen.blit(small_font.render(txt,True,WHITE),(SCREEN_WIDTH-218,ky)); ky+=24
        screen.blit(small_font.render("[E] Kargo Al",True,ZONE_GREEN),(SCREEN_WIDTH-218,ky)); ky+=28
        screen.blit(small_font.render(f"Araç: {player.vehicle_names[player.vehicle_level]}",True,GRAY),(SCREEN_WIDTH-218,ky)); ky+=22
        for mt_key, mt_val in MISSION_TYPES.items():
            screen.blit(tiny_font.render(f"{mt_val['icon']} {mt_val['label']}: ${mt_val['reward']}",
                                          True, mt_val["color"]), (SCREEN_WIDTH-218, ky))
            ky += 16
        
        esc_info = tiny_font.render("ESC: Menü", True, (150, 150, 150))
        screen.blit(esc_info, (SCREEN_WIDTH-218, ky+10))
    else:
        screen.fill(LIGHT_GREEN)
        for road in roads:
            if road.is_horizontal: road.draw(screen, camera)
        for road in roads:
            if not road.is_horizontal: road.draw(screen, camera)
        for park in parks:
            park.draw(screen, camera)
        for tree in trees:
            tree.draw(screen, camera)
        garage.draw(screen, camera)
        for b in buildings:
            b.draw(screen, camera)
        for f in factories:
            f.draw(screen, camera)
        for car in traffic:
            if car.is_horizontal: car.draw(screen, camera)
        for car in traffic:
            if not car.is_horizontal: car.draw(screen, camera)
        player.draw(screen, camera)

    if player.has_package and target_obj:
        dr = target_obj.get_delivery_rect()
        draw_gps(screen, player.x, player.y,
                 dr.x + dr.width//2, dr.y + dr.height//2)

    draw_speedometer(screen, player.current_speed, player.get_speed(),
                     player.vehicle_level)

    if player.has_package and current_mission:
        draw_mission_panel(screen, current_mission, mission_timer)

    if not in_garage:
        money_bg = pygame.Rect(10,10,220,68)
        pygame.draw.rect(screen,(10,15,10),money_bg)
        pygame.draw.rect(screen,DARK_GREEN_MONEY,money_bg,2)
        screen.blit(font.render(f"$ {money}",True,GREEN_MONEY),(20,14))
        screen.blit(small_font.render(f"Araç: {player.vehicle_names[player.vehicle_level]}",True,GRAY),(20,42))
        screen.blit(tiny_font.render(f"Teslimat: {total_deliveries}  |  Hata: {failed_missions}",True,(160,160,160)),(20,60))

    if message:
        ms = small_font.render(message, True, BLACK)
        mr = ms.get_rect(center=(SCREEN_WIDTH//2, 28))
        pygame.draw.rect(screen, WHITE, mr.inflate(22,8))
        pygame.draw.rect(screen, BLACK, mr.inflate(22,8), 1)
        screen.blit(ms, mr)

    if not in_garage:
        esc_info = tiny_font.render("ESC: Menü", True, (100, 100, 100))
        screen.blit(esc_info, (SCREEN_WIDTH - 150, SCREEN_HEIGHT - 20))
    
    ctrl = small_font.render("WASD: Hareket  |  E: Paket Al/Teslim  |  1-3: Araç (Garajda)",
                              True, DARK_GRAY)
    cb   = pygame.Rect(SCREEN_WIDTH//2 - ctrl.get_width()//2 - 10,
                       SCREEN_HEIGHT-24, ctrl.get_width()+20, 22)
    pygame.draw.rect(screen, WHITE, cb)
    screen.blit(ctrl,(SCREEN_WIDTH//2 - ctrl.get_width()//2, SCREEN_HEIGHT-23))

    pygame.display.flip()

pygame.quit()