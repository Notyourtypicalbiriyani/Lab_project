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