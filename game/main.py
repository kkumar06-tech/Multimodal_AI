import pygame, sys, os, json, random, math
from datetime import datetime
from maze import Maze
from bot import get_bot_move
from utils import save_board_image, log_turn
from collections import deque
from generate_language_dataset import generate_language_dataset


# --- Settings ---
WIDTH, HEIGHT = 1024, 1024
ROWS, COLS = 30, 30   #To change the maze
CELL_SIZE = min(WIDTH // COLS, HEIGHT // ROWS)


pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Maze Run")
clock = pygame.time.Clock()

USE_SAVED_PATH = False #To load a maze change it to true
SAVED_MAZE_PATH = "../data/mazes/maze_20251115_024101.json" #specify the path of maze you want to load

if USE_SAVED_PATH and os.path.exists(SAVED_MAZE_PATH):
    print(f"Loading saved maze from: {SAVED_MAZE_PATH}")
    mazeObj = Maze(WIDTH, HEIGHT, ROWS, COLS, CELL_SIZE, screen)  
    mazeObj.load_maze(SAVED_MAZE_PATH)
else:
    print("Generating new maze")
    mazeObj = Maze(WIDTH, HEIGHT, ROWS, COLS, CELL_SIZE, screen)
    mazeObj.save_maze() # saves every new maze

maze = mazeObj.get_maze()
FPS = 3
MAX_STEPS = 200  # safety to prevent infinite loop



# --- Paths ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
FRAMES_DIR = os.path.join(BASE_DIR, "../data/frames")
LOGS_DIR = os.path.join(BASE_DIR, "../data/logs")
os.makedirs(FRAMES_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
log_file = os.path.join(LOGS_DIR, f"game_{timestamp}.json")
log_data = {"game_id": timestamp, "steps": []}

bot_pos = mazeObj.get_random_empty_cell() #Set Start Point
exit_pos = mazeObj.get_end_point()        #Set End Point

line_start = (bot_pos[1] * CELL_SIZE + CELL_SIZE // 2,
              bot_pos[0] * CELL_SIZE + CELL_SIZE // 2)
line_end = line_start
line_points = [line_start]
step = 0
running = True
# --- Helpers ---
def compute_move(prev_pos, curr_pos):
    dr, dc = curr_pos[0]-prev_pos[0], curr_pos[1]-prev_pos[1]
    if dr==-1: return "up"
    if dr==1: return "down"
    if dc==-1: return "left"
    if dc==1: return "right"
    return "none"

def bfs_distance(start, goal, maze):
    queue = deque([(start, 0)])
    visited = set([start])
    while queue:
        (r,c), dist = queue.popleft()
        if (r,c) == goal:
            return dist
        for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr,nc = r+dr,c+dc
            if 0<=nr<ROWS and 0<=nc<COLS and maze[nr][nc]!=1 and (nr,nc) not in visited:
                visited.add((nr,nc))
                queue.append(((nr,nc), dist+1))
    return -1

def bfs_next_step(start, goal, maze):
    queue = deque([(start, [])])
    visited = set([start])
    while queue:
        (r,c), path = queue.popleft()
        if (r,c)==goal:
            return path[0] if path else start
        for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr,nc = r+dr,c+dc
            if 0<=nr<ROWS and 0<=nc<COLS and maze[nr][nc]!=1 and (nr,nc) not in visited:
                visited.add((nr,nc))
                queue.append(((nr,nc), path+[(nr,nc)]))
    return start

def neighboring_cells_status(pos, maze):
    """
    Returns two lists of neighboring cells:
    """
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    dangerous_cells = []
    safe_cells = []

    for dr, dc in dirs:
        nr, nc = pos[0] + dr, pos[1] + dc
        if nr < 0 or nr >= ROWS or nc < 0 or nc >= COLS or maze[nr][nc] == 1:
            dangerous_cells.append((nr, nc))
        else:
            safe_cells.append((nr, nc))

    return dangerous_cells, safe_cells


def natural_bot_step(bot_pos, maze, exit_pos, exploration_rate=0.25):
    """
    dirs = [(-1,0),(1,0),(0,-1),(0,1)]
    random.shuffle(dirs)
    if random.random() < exploration_rate:
        valid_moves = [(bot_pos[0]+dr,bot_pos[1]+dc) for dr,dc in dirs
                       if 0<=bot_pos[0]+dr<ROWS and 0<=bot_pos[1]+dc<COLS and maze[bot_pos[0]+dr][bot_pos[1]+dc]!=1]
        if valid_moves:
            return random.choice(valid_moves), "random_explore"
    """
    next_pos = get_bot_move(bot_pos, maze, exit_pos)
    return next_pos, "optimal"
   
def draw_line(line_end):
    line_points.append(line_end)
    size = len(line_points)
    go_back = 1
    max_revisits = go_back <= math.ceil((size/2) - 1) #Calculates max. no of reverse steps a bot can make
    for x in range(0, size-1):
        if ((line_points[x+1] == line_points[x-go_back]) and max_revisits):
            pygame.draw.line(screen,'red', line_points[x],line_points[x+1], width=9)
            go_back += 2
        else:
            pygame.draw.line(screen,'green', line_points[x],line_points[x+1], width=7)
            if(go_back != 1): 
                go_back = 1

# --- Game Loop ---
while running and step < MAX_STEPS:
    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    prev_pos = bot_pos
    next_pos, reason = natural_bot_step(bot_pos, maze, exit_pos)
    move = compute_move(prev_pos, next_pos)
    
    # Computed fields
    bot_pos = next_pos
    mazeObj.set_bot_pos(bot_pos, prev_pos)
    closer_to_exit = bfs_distance(bot_pos, exit_pos, maze) < bfs_distance(prev_pos, exit_pos, maze)
    steps_to_exit = bfs_distance(bot_pos, exit_pos, maze)
    optimal_pos = bfs_next_step(bot_pos, exit_pos, maze)
    optimal_move = compute_move(bot_pos, optimal_pos)
    danger_cells, safe_cells = neighboring_cells_status(bot_pos, maze)

    
    line_end = (bot_pos[1]*CELL_SIZE+CELL_SIZE//2, bot_pos[0]*CELL_SIZE+CELL_SIZE//2)

    # Draw maze, bot, and trace
    mazeObj.draw_grid_with_coordinates()
    draw_line(line_end)
    pygame.draw.circle(screen, (70,130,180), line_end, CELL_SIZE//3)
    pygame.display.flip()

    step += 1

    # Save frame
    img_path = os.path.join(FRAMES_DIR, f"{timestamp}_step{step:03d}.png")
    save_board_image(screen, img_path)

    # Log step
    log_turn(log_data, step, bot_pos,move,exit_pos=exit_pos,
             closer_to_exit=closer_to_exit,
             steps_to_exit=steps_to_exit,
             optimal_move=optimal_move,
             dangerous_dirs=danger_cells,
             safe_dirs=safe_cells)
    
    with open(log_file, "w") as f:
        json.dump(log_data, f, indent=2)

    generate_language_dataset(mazeObj, prev_pos, current_game_id=timestamp)

    if bot_pos == exit_pos:
        print(f"✅ Bot reached the exit in {step} steps!")
        break





# --- Save log ---
with open(log_file, "w") as f:
    json.dump(log_data, f, indent=2)

pygame.quit()
sys.exit()

