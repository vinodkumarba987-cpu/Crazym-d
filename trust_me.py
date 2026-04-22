import pygame, sys, random, time, json, os, math

# ---------- INIT ----------
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("IMPOSSIBLE PROTOCOL")

font = pygame.font.SysFont("consolas", 22)
big_font = pygame.font.SysFont("consolas", 48)
clock = pygame.time.Clock()

# ---------- DATA ----------
SAVE_FILE = "leaderboard.json"

def load_scores():
    if not os.path.exists(SAVE_FILE):
        return []
    with open(SAVE_FILE, "r") as f:
        return json.load(f)

def save_score(score):
    scores = load_scores()
    scores.append(score)
    scores = sorted(scores)[:5]
    with open(SAVE_FILE, "w") as f:
        json.dump(scores, f)

# ---------- SOUND ----------
def beep(freq=440, duration=120):
    sample_rate = 44100
    n = int(sample_rate * duration / 1000)
    buf = []
    for x in range(n):
        val = int(32767 * math.sin(2 * math.pi * freq * x / sample_rate))
        buf.append(val)
    snd = pygame.sndarray.make_sound(pygame.array.array('h', buf))
    snd.play()

# ---------- PARTICLES ----------
particles = []

def spawn_particles(x, y):
    for _ in range(10):
        particles.append([x, y, random.uniform(-2,2), random.uniform(-2,2), random.randint(2,5)])

def update_particles():
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 0.2
        pygame.draw.circle(screen, (0,255,200), (int(p[0]), int(p[1])), int(p[4]))
        if p[4] <= 0:
            particles.remove(p)

# ---------- EFFECTS ----------
shake = 0
def apply_shake():
    global shake
    if shake > 0:
        shake -= 1
        return random.randint(-5,5), random.randint(-5,5)
    return 0,0

def glitch_effect():
    if random.randint(0,100) > 96:
        for _ in range(15):
            pygame.draw.rect(screen,
                (random.randint(0,255),0,0),
                (random.randint(0,WIDTH),random.randint(0,HEIGHT),5,5))

def glow_rect(rect, color):
    for i in range(4):
        pygame.draw.rect(screen, color, rect.inflate(i*4,i*4), 1)

# ---------- PLAYER ----------
player = pygame.Rect(100,100,40,40)
goal = pygame.Rect(750,550,50,50)

# ---------- GAME STATE ----------
level = 1
fails = 0
move_history = []
rage_clicks = 0
last_click = 0
wait_start = None

# ---------- MAIN LOOP ----------
running = True
while running:
    screen.fill((10,10,15))
    keys = pygame.key.get_pressed()

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False

        if e.type == pygame.MOUSEBUTTONDOWN:
            now = time.time()
            if now - last_click < 0.2:
                rage_clicks += 1
            last_click = now

    move_history.append(1 if keys[pygame.K_RIGHT] else 0)

    # ---------- LEVEL LOGIC ----------
    if level == 1:
        text = "LEVEL 1: TRUST →"
        if keys[pygame.K_RIGHT]:
            player.x += 5

    elif level == 2:
        text = "LEVEL 2: DON'T TRUST →"
        if keys[pygame.K_RIGHT]:
            player.x -= 5

    elif level == 3:
        text = "LEVEL 3: AI WATCHING"
        if len(move_history) > 20 and sum(move_history[-20:]) > 15:
            if player.x > WIDTH//2:
                fails += 1
                player.x, player.y = 100,100
        if keys[pygame.K_RIGHT]: player.x += 5
        if keys[pygame.K_LEFT]: player.x -= 5

    elif level == 4:
        text = "LEVEL 4: RAGE DETECTED"
        if rage_clicks > 5:
            screen.fill((0,0,0))
            screen.blit(big_font.render("CALM DOWN!",True,(255,0,0)),(250,300))
            pygame.display.update()
            pygame.time.delay(1500)
            rage_clicks = 0
        if keys[pygame.K_UP]:
            player.y -= 5

    elif level == 5:
        text = "LEVEL 5: FAKE CRASH"
        pygame.display.update()
        pygame.time.delay(800)
        screen.fill((0,0,0))
        screen.blit(big_font.render("SYSTEM ERROR",True,(255,0,0)),(250,300))
        pygame.display.update()
        pygame.time.delay(1000)
        level += 1

    elif level == 6:
        text = "FINAL: DO NOTHING..."
        if not any(keys):
            if wait_start is None:
                wait_start = time.time()
            elif time.time() - wait_start > 5:
                level += 1
        else:
            wait_start = None

    elif level == 7:
        save_score(fails)
        scores = load_scores()

        screen.fill((0,0,0))
        screen.blit(big_font.render("YOU BROKE REALITY",True,(0,255,0)),(200,200))
        screen.blit(font.render(f"Fails: {fails}",True,(255,255,255)),(350,260))

        for i,s in enumerate(scores):
            screen.blit(font.render(f"{i+1}. {s} fails",True,(0,255,200)),(350,300+i*30))

        pygame.display.update()
        pygame.time.delay(5000)
        pygame.quit()
        sys.exit()

    # ---------- COLLISION ----------
    if player.colliderect(goal):
        level += 1
        fails += 1
        spawn_particles(player.x, player.y)
        beep(600)
        player.x, player.y = 100,100

    # ---------- LIMITS ----------
    player.x = max(0,min(WIDTH-40,player.x))
    player.y = max(0,min(HEIGHT-40,player.y))

    # ---------- DRAW ----------
    offset = apply_shake()
    glow_rect(player.move(offset), (0,255,150))
    glow_rect(goal.move(offset), (255,50,50))

    pygame.draw.rect(screen,(0,255,150),player.move(offset))
    pygame.draw.rect(screen,(255,50,50),goal.move(offset))

    update_particles()
    glitch_effect()

    screen.blit(font.render(text,True,(255,255,255)),(20,20))
    screen.blit(font.render(f"Level: {level}",True,(200,200,200)),(20,600))
    screen.blit(font.render(f"Fails: {fails}",True,(200,200,200)),(150,600))

    pygame.display.update()
    clock.tick(60)

pygame.quit()