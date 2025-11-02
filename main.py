import pygame
import random
import sys

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RoboMaze: Escape the Labyrinth!")
clock = pygame.time.Clock()

def generate_maze(width, height):
    maze = [[1 for _ in range(width)] for _ in range(height)]
    def carve(x, y):
        maze[y][x] = 0
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(directions)
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and maze[ny][nx] == 1:
                maze[y + dy//2][x + dx//2] = 0
                carve(nx, ny)
    carve(1, 1)
    maze[1][1] = 0
    maze[height-2][width-2] = 0
    return maze

from heapq import heappop, heappush

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def a_star(maze, start, goal):
    open_set = []
    heappush(open_set, (0 + heuristic(start, goal), 0, start))
    came_from = {}
    g_score = {start: 0}
    while open_set:
        _, cost, current = heappop(open_set)
        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            return path[::-1]
        for dx, dy in [(0,1),(1,0),(0,-1),(-1,0)]:
            neighbor = (current[0] + dx, current[1] + dy)
            if 0 <= neighbor[0] < len(maze[0]) and 0 <= neighbor[1] < len(maze) and maze[neighbor[1]][neighbor[0]] == 0:
                new_cost = cost + 1
                if neighbor not in g_score or new_cost < g_score[neighbor]:
                    g_score[neighbor] = new_cost
                    priority = new_cost + heuristic(neighbor, goal)
                    heappush(open_set, (priority, new_cost, neighbor))
                    came_from[neighbor] = current
    return None


# Initialize
CELL_SIZE = 30
maze = generate_maze(20, 15)
start = (1, 1)
goal = (18, 13)
robot_pos = [start[0], start[1]]
ai_path = None
ai_index = 0
ai_enabled = False

# Main loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                ai_enabled = not ai_enabled
                if ai_enabled:
                    ai_path = a_star(maze, tuple(robot_pos), goal)
                    ai_index = 0
            if event.key == pygame.K_r:
                maze = generate_maze(20, 15)
                robot_pos = [1, 1]
                ai_enabled = False

    # Player movement
    if not ai_enabled:
        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_LEFT]: dx = -1
        if keys[pygame.K_RIGHT]: dx = 1
        if keys[pygame.K_UP]: dy = -1
        if keys[pygame.K_DOWN]: dy = 1
        new_x = robot_pos[0] + dx
        new_y = robot_pos[1] + dy
        if 0 <= new_x < len(maze[0]) and 0 <= new_y < len(maze) and maze[new_y][new_x] == 0:
            robot_pos = [new_x, new_y]

    # AI movement
    elif ai_path and ai_index < len(ai_path):
        target = ai_path[ai_index]
        if robot_pos == [target[0], target[1]]:
            ai_index += 1
        else:
            # Move one step toward target
            if robot_pos[0] < target[0]: robot_pos[0] += 1
            elif robot_pos[0] > target[0]: robot_pos[0] -= 1
            elif robot_pos[1] < target[1]: robot_pos[1] += 1
            elif robot_pos[1] > target[1]: robot_pos[1] -= 1

    # Win condition
    if tuple(robot_pos) == goal:
        font = pygame.font.SysFont(None, 55)
        text = font.render("YOU ESCAPED!", True, (0, 255, 0))
        screen.blit(text, (WIDTH//2 - 150, HEIGHT//2))
        pygame.display.flip()
        pygame.time.wait(2000)
        maze = generate_maze(20, 15)
        robot_pos = [1, 1]
        ai_enabled = False

    # Draw everything
    screen.fill((0, 0, 0))
    # Draw maze
    for y in range(len(maze)):
        for x in range(len(maze[0])):
            if maze[y][x] == 1:
                pygame.draw.rect(screen, (100, 100, 100),
                                 (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE))
    # Draw path (AI)
    if ai_path:
        for i, pos in enumerate(ai_path):
            color = (0, 200, 0) if i >= ai_index else (0, 100, 0)
            pygame.draw.circle(screen, color,
                               (pos[0]*CELL_SIZE + CELL_SIZE//2,
                                pos[1]*CELL_SIZE + CELL_SIZE//2), 5)
    # Draw goal
    pygame.draw.circle(screen, (0, 255, 0),
                       (goal[0]*CELL_SIZE + CELL_SIZE//2,
                        goal[1]*CELL_SIZE + CELL_SIZE//2), 12)
    # Draw robot
    pygame.draw.circle(screen, (0, 100, 255),
                       (robot_pos[0]*CELL_SIZE + CELL_SIZE//2,
                        robot_pos[1]*CELL_SIZE + CELL_SIZE//2), 10)

    pygame.display.flip()
    clock.tick(10)  # Smooth 10 FPS