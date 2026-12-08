import math
import random
import pygame

WIDTH, HEIGHT = 1100, 680
FPS = 30
CELL_X, CELL_Y = 8, 12
CHARS = ' .,:;+*o8#@'
EYES = [(0.48, .46, 1.4), (.17,.32,.55), (.76,.22,.85), (.81,.73,.75), (.17,.75,.53), (.43,.85,.39), (.88,.43,.48)]

pygame.display.init()
pygame.font.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption('OBSERVATION // ASCII anomaly')
clock = pygame.time.Clock()
font = pygame.font.SysFont('consolas', 13)
label = pygame.font.SysFont('consolas', 15)
# Cache glyphs at different brightness levels.
glyphs = {}
for ch in CHARS[1:]:
    for level in range(1, 17):
        b = int(235 * level / 16)
        glyphs[ch, level] = font.render(ch, True, (b,b,b))

rng = random.Random(42)
noise = [rng.random() for _ in range(2048)]
start = pygame.time.get_ticks() / 1000
last_motion = start
last_mouse = pygame.mouse.get_pos()
last_warning = -100
particles = []
warning_visible = False
fullscreen = False
running = True

def clamp(x, a=0, b=1):
    return max(a, min(b, x))

def eye(surface, spec, i, t, mouse, opacity=1):
    w,h = surface.get_size()
    px,py,s = spec
    scale = min(w/1100,h/680)
    cx = px*w + math.sin(t*.38+i*2)*8*scale
    cy = py*h + math.cos(t*.32+i)*5*scale
    rx,ry = 116*s*scale, 49*s*scale
    if rx < 2 or ry < 2: return
    fade = clamp((t-1.6-i*.72)/2.3)
    cycle = (t + i*1.73) % (4.8+i*.23)
    lid = 1 - .96*math.exp(-((cycle-.35)/.13)**2)
    if fade <= 0: return
    gx = clamp((mouse[0]-cx)/(max(w*.35,1)), -.37,.37)
    gy = clamp((mouse[1]-cy)/(max(h*.4,1)), -.23,.23)
    flicker = .88 + .12*math.sin(t*9+i)
    for y in range(int(cy-ry)//CELL_Y*CELL_Y,int(cy+ry)+1,CELL_Y):
        for x in range(int(cx-rx)//CELL_X*CELL_X,int(cx+rx)+1,CELL_X):
            u,v=(x-cx)/rx,(y-cy)/ry
            edge=lid*(1-u*u)-abs(v)
            if edge <= 0: continue
            n=noise[(x*17+y*31+i*73)%len(noise)]
            iris=math.hypot((u-gx)*2.25,v-gy)
            light=(.63+.29*n)*clamp(edge*5)*(.9-.3*abs(u))
            if iris<.72: light *= .40 + .18*n
            if iris<.31: light *= .12
            if math.hypot((u-gx+.13)*2.25,v-gy+.21)<.19: light=.98
            light=clamp((light+random.uniform(-.10,.10))*fade*flicker*opacity)
            if light<.065: continue
            ch=CHARS[max(1,min(len(CHARS)-1,int(light*(len(CHARS)-1)+random.random())))]
            level=max(1,min(16,int(light*16)))
            surface.blit(glyphs[ch,level],(x,y))

def face(surface, t, alpha):
    w, h = surface.get_size()
    cx, cy = w*.5, h*.49
    rx, ry = min(w*.27,h*.42), h*.40
    for y in range(int(cy-ry), int(cy+ry), CELL_Y):
        for x in range(int(cx-rx), int(cx+rx), CELL_X):
            u,v=(x-cx)/rx,(y-cy)/ry
            r=u*u+v*v
            if r>=1: continue
            n=noise[(x*17+y*31)%len(noise)]
            light=.22+.24*n+.22*math.exp(-((r-.78)/.19)**2)
            for side in (-1,1):
                socket=((u-side*.39)/.27)**2+((v+.22)/.17)**2
                light*=1-.92*math.exp(-socket*1.5)
                light+=.42*math.exp(-((u-side*.39)/.12)**2-((v+.22)/.055)**2)
            light+=.23*math.exp(-(u/.13)**2-((v-.04)/.28)**2)
            light*=1-.88*math.exp(-(u/.32)**4-((v-.43)/.095)**2)
            light*=clamp((1-r)*9)*alpha*(.85+.15*math.sin(t*7+x*.03))
            if light<.065: continue
            ch=CHARS[max(1,min(len(CHARS)-1,int(light*(len(CHARS)-1)+n)))]
            surface.blit(glyphs[ch,max(1,min(16,int(light*16)))],(x,y))

while running:
    now=pygame.time.get_ticks()/1000
    t=now-start
    for event in pygame.event.get():
        if event.type==pygame.QUIT: running=False
        elif event.type==pygame.KEYDOWN:
            if event.key==pygame.K_ESCAPE: running=False
            elif event.key==pygame.K_F11:
                fullscreen=not fullscreen
                screen=pygame.display.set_mode((0,0) if fullscreen else (WIDTH,HEIGHT),pygame.FULLSCREEN if fullscreen else pygame.RESIZABLE)
    if not running: break
    w,h=screen.get_size()
    mouse=pygame.mouse.get_pos()
    if math.hypot(mouse[0]-last_mouse[0],mouse[1]-last_mouse[1])>2:
        last_motion=now
        last_mouse=mouse
        if warning_visible:
            msg='I CAN SEE YOU'
            for i,ch in enumerate(msg):
                if ch!=' ':
                    for _ in range(5):
                        particles.append([w/2-len(msg)*4+i*8,h*.59,random.uniform(-95,95),random.uniform(-75,75),random.uniform(.3,1.1),random.choice(CHARS[1:])])
            last_warning=now
    warning_visible= t>8 and now-last_motion>8 and now-last_warning>2
    screen.fill((2,2,2))
    alpha=clamp((now-last_motion-12)/1.4)
    for i,spec in enumerate(EYES): eye(screen,spec,i,t,mouse,1-alpha)
    if alpha>0: face(screen,t,alpha)
    # Subtle noise and scanlines.
    for _ in range(100):
        x,y=random.randrange(w),random.randrange(h)
        b=random.randrange(8,28)
        screen.set_at((x,y),(b,b,b))
    for y in range(0,h,4): pygame.draw.line(screen,(0,0,0),(0,y),(w,y))
    if warning_visible:
        msg=label.render('I CAN SEE YOU',True,(175,175,175))
        screen.blit(msg,msg.get_rect(center=(w/2,h*.59)))
    dt=clock.get_time()/1000
    for p in particles[:]:
        p[0]+=p[2]*dt; p[1]+=p[3]*dt; p[4]-=dt
        if p[4]<=0: particles.remove(p); continue
        screen.blit(glyphs[p[5],max(1,min(16,int(p[4]*12)))],(int(p[0]),int(p[1])))
    if t>1:
        status=label.render(f'eyes {len(EYES):02d}   //   observation active',True,(65,65,65))
        screen.blit(status,(16,h-28))
        timer=label.render(f't {t:06.2f}s',True,(95,95,95))
        screen.blit(timer,(w-timer.get_width()-16,16))
    pygame.display.flip()
    clock.tick(FPS)
pygame.quit()

# END OF ASCII ANOMALY
