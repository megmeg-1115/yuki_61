import pygame
import sys
import math
import random

WIDTH = 420
HEIGHT = 640
FPS = 60
GAME_TIME = 20_000  # 20秒

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snow Rolling")
clock = pygame.time.Clock()
font = pygame.font.SysFont("meiryo", 22)

FLAKE_COUNT = 70


def create_flakes():
    flakes = []
    for _ in range(FLAKE_COUNT):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)
        r = random.randint(2, 4)
        speed = random.uniform(0.4, 1.1)
        flakes.append([x, y, r, speed])
    return flakes


def update_flakes(flakes):
    for f in flakes:
        f[1] += f[3]
        f[0] += math.sin(pygame.time.get_ticks() * 0.0005 + f[1] * 0.02) * 0.2
        if f[1] > HEIGHT:
            f[1] = -5
            f[0] = random.randint(0, WIDTH)


def draw_flakes(flakes):
    for f in flakes:
        pygame.draw.circle(screen, (255, 255, 255), (int(f[0]), int(f[1])), f[2])


def draw_background():
    for i in range(HEIGHT):
        t = i / HEIGHT
        r = int(232 + 16 * t)   # 明るめ
        g = int(241 + 12 * t)
        b = int(249 + 5 * t)
        pygame.draw.line(screen, (r, g, b), (0, i), (WIDTH, i))


def generate_path_nodes():
    nodes = []
    y = 2000
    while y > -4000:
        center = WIDTH // 2 + random.randint(-55, 55)
        width = random.randint(150, 220)
        height = random.randint(110, 160)
        nodes.append((center, y, width, height))
        y -= random.randint(150, 210)
    return nodes


def draw_snow_blob(node, camera_y):
    cx, cy, w, h = node
    draw_y = cy - camera_y

    rect = pygame.Rect(cx - w // 2, draw_y - h // 2, w, h)

    shadow = rect.copy()
    shadow.y += 6
    pygame.draw.ellipse(screen, (225, 234, 240), shadow)

    pygame.draw.ellipse(screen, (247, 249, 253), rect)

    for _ in range(3):
        px = rect.x + random.randint(8, rect.width - 8)
        py = rect.y + random.randint(8, rect.height - 8)
        pygame.draw.circle(screen, (255, 255, 255), (px, py), 3)


def main():
    flakes = create_flakes()
    path_nodes = generate_path_nodes()

    ball_x = WIDTH // 2
    ball_y = 1800
    ball_radius = 30

    start_time = 0
    running_game = False
    game_over = False

    while True:
        dt = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if not running_game and not game_over and event.key == pygame.K_SPACE:
                    running_game = True
                    start_time = pygame.time.get_ticks()
                if game_over and event.key == pygame.K_r:
                    return main()

        draw_background()

        if running_game and not game_over:
            now = pygame.time.get_ticks()
            elapsed = now - start_time
            remain = max(0, GAME_TIME - elapsed)
        else:
            remain = GAME_TIME if not game_over else 0

        camera_y = ball_y - HEIGHT // 2

        for node in path_nodes:
            if camera_y - 200 <= node[1] <= camera_y + HEIGHT + 200:
                draw_snow_blob(node, camera_y)

        mx, my = pygame.mouse.get_pos()
        target_x = mx
        target_y = my + camera_y

        nearest = min(path_nodes, key=lambda n: abs(n[1] - ball_y))
        node_cx, node_cy, node_w, node_h = nearest

        if running_game and not game_over:
            dx = target_x - ball_x
            dy = target_y - ball_y
            dist = math.hypot(dx, dy)
            if dist != 0:
                dx /= dist
                dy /= dist

            base_speed = 5.0
            slow_by_size = ball_radius * 0.03
            speed = max(1.5, base_speed - slow_by_size)

            ball_x += dx * speed
            ball_y += dy * speed

            lane_left = node_cx - node_w // 2 + 20
            lane_right = node_cx + node_w // 2 - 20
            if ball_x < lane_left:
                ball_x = lane_left
            if ball_x > lane_right:
                ball_x = lane_right

        if running_game and not game_over:
            if ball_radius < 170:
                ball_radius += 0.075

        draw_x = int(ball_x)
        draw_y = int(ball_y - camera_y)

        pygame.draw.circle(screen, (215, 225, 235), (draw_x + 4, draw_y + 4), int(ball_radius * 0.9))
        pygame.draw.circle(screen, (252, 253, 255), (draw_x, draw_y), int(ball_radius))
        pygame.draw.circle(screen, (210, 220, 234), (draw_x, draw_y), int(ball_radius), 2)
        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (draw_x - int(ball_radius * 0.28), draw_y - int(ball_radius * 0.28)),
            int(ball_radius * 0.3),
        )

        update_flakes(flakes)
        draw_flakes(flakes)

        pygame.draw.rect(screen, (255, 255, 255), (0, 0, WIDTH, 50))
        time_text = font.render(f"TIME: {remain // 1000:02d}.{(remain % 1000)//100}", True, (105, 120, 135))
        size_text = font.render(f"SIZE: {int(ball_radius)}", True, (105, 120, 135))
        screen.blit(time_text, (12, 10))
        screen.blit(size_text, (WIDTH - 165, 10))

        if not running_game and not game_over:
            t1 = font.render("Spaceでスタート", True, (105, 120, 135))
            screen.blit(t1, (WIDTH//2 - t1.get_width()//2, HEIGHT//2 - 20))

        if running_game and not game_over and remain <= 0:
            game_over = True

        if game_over:
            t1 = font.render("TIME UP!", True, (105, 120, 135))
            t2 = font.render("Rでリスタート", True, (105, 120, 135))
            screen.blit(t1, (WIDTH//2 - t1.get_width()//2, HEIGHT//2 - 60))
            screen.blit(t2, (WIDTH//2 - t2.get_width()//2, HEIGHT//2 - 20))

        pygame.display.flip()


if __name__ == "__main__":
    main()
