import asyncio
import pygame
import numpy as np
from calc import Flock

WIDTH = 1280
HEIGHT = 600
FPS_LIMIT = 64

BACKGROUND_COLOR = (255, 255, 255)
BOID_COLOR = (0, 0, 0)

START_BOID_COUNT = 200
MIN_BOID_COUNT = 10
MAX_BOID_COUNT = 1000
BOID_COUNT_STEP = 50

START_SPEED = 1.5
MIN_SPEED = 0.5
MAX_SPEED = 3.0
SPEED_STEP = 0.25

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (110, 110, 110)
DARK_GREY = (70, 70, 70)

BOID_SHAPE = np.array([[6.0, 0.0],
                      [-2.0, 6.0],
                      [0.0, 0.0],
                      [-2.0, -6.0]
                      ])

BOID_CARD = pygame.Rect(200, 280, 380, 220)
THREE_BODY_CARD = pygame.Rect(700, 280, 380, 220)

def boid_corners(positions, headings):
    cos_angles = np.cos(headings)[:, None]
    sin_angles = np.sin(headings)[:, None]

    shape_x = BOID_SHAPE[:, 0]
    shape_y = BOID_SHAPE[:, 1]

    rotated_x = cos_angles * shape_x - sin_angles * shape_y
    rotated_y = sin_angles * shape_x + cos_angles * shape_y

    corners = np.stack((rotated_x, rotated_y), axis=2)
    return corners + positions[:, None, :]

def draw_flock(screen, flock):
    all_corners = boid_corners(flock.positions, flock.headings)
    for corners in all_corners:
        pygame.draw.polygon(screen, BOID_COLOR, corners)

def draw_text(screen, font, text, color, center):
    image = font.render(text, True, color)
    screen.blit(image, image.get_rect(center = center))

def draw_landing(screen, fonts):
    screen.fill(BLACK)
    draw_text(screen, fonts["big"], "Chaos", WHITE, (WIDTH // 2, 150))
    mouse_position = pygame.mouse.get_pos();
    border = WHITE if BOID_CARD.collidepoint(mouse_position) else DARK_GREY
    pygame.draw.rect(screen, border, BOID_CARD, 2, border_radius=12)
    draw_text(screen, fonts["medium"], "Boids", WHITE, (BOID_CARD.centerx, BOID_CARD.centery - 20))
    draw_text(screen, fonts["small"], "Press 1 or click", GREY, (BOID_CARD.centerx, BOID_CARD.centery + 25))

    pygame.draw.rect(screen, DARK_GREY, THREE_BODY_CARD, 2, border_radius=12)
    draw_text(screen, fonts["medium"], "Three body", GREY, (THREE_BODY_CARD.centerx, THREE_BODY_CARD.centery - 20))
    draw_text(screen, fonts["small"], "Press 2 or click", GREY, (THREE_BODY_CARD.centerx, THREE_BODY_CARD.centery + 25))
    
    
async def main():
    pygame.init()

    screen = None
    for _ in range(20):
        try:
            screen = pygame.display.set_mode((WIDTH, HEIGHT))
            break
        except pygame.error:
            await asyncio.sleep(0.1)

    if screen is None:
        raise RuntimeError("Display never initialized")

    pygame.display.set_caption("Chaos")
    clock = pygame.time.Clock()

    flock = Flock(START_BOID_COUNT, WIDTH, HEIGHT)
    paused = False
    speed = START_SPEED
    fonts = {
        "big": pygame.font.Font(None, 120),
        "medium": pygame.font.Font(None, 44),
        "small": pygame.font.Font(None, 28)
    }
    landing = True
    boids = False
    three_body = False
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif landing:
                if event.type == pygame.MOUSEBUTTONDOWN and BOID_CARD.collidepoint(event.pos):
                    landing = False
                    boids = True
            elif boids:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        boids = False
                        landing = True
                    elif event.key == pygame.K_SPACE:
                        paused = not paused
                    elif event.key == pygame.K_r:
                        flock.reset()
                    elif event.key == pygame.K_UP:
                        flock.set_boid_count(min(flock.boid_count + BOID_COUNT_STEP, MAX_BOID_COUNT))
                    elif event.key == pygame.K_DOWN:
                        flock.set_boid_count(max(flock.boid_count - BOID_COUNT_STEP, MIN_BOID_COUNT))
                    elif event.key == pygame.K_RIGHT:
                        speed = min(speed + SPEED_STEP, MAX_SPEED)
                    elif event.key == pygame.K_LEFT:
                        speed = max(speed - SPEED_STEP, MIN_SPEED)
        
        if landing:
            draw_landing(screen, fonts)
        elif boids:
            if not paused:
                flock.update(speed)

            screen.fill(BACKGROUND_COLOR)
            draw_flock(screen, flock)

        pygame.display.update()
        clock.tick(FPS_LIMIT)
        await asyncio.sleep(0)

    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())