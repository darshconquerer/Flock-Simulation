import asyncio
import pygame
import numpy as np
from calc import Flock

WIDTH = 1280
HEIGHT = 600
FPS_LIMIT = 64

BACKGROUND_COLOR = (255, 255, 255)
BOID_COLOR = (0, 0, 0)

START_BOID_COUNT = 500
MIN_BOID_COUNT = 10
MAX_BOID_COUNT = 1000
BOID_COUNT_STEP = 50

START_SPEED = 1.5
MIN_SPEED = 0.5
MAX_SPEED = 3.0
SPEED_STEP = 0.25

BOID_SHAPE = np.array([[6.0, 0.0],
                      [-2.0, 6.0],
                      [0.0, 0.0],
                      [-2.0, -6.0]
                      ])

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
        raise RuntimeError("SDL2 display never initialized")

    pygame.display.set_caption("Chaos")
    clock = pygame.time.Clock()

    flock = Flock(START_BOID_COUNT, WIDTH, HEIGHT)
    paused = False
    speed = START_SPEED
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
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