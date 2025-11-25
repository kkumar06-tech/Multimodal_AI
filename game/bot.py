from collections import deque

def get_bot_move(bot_pos, maze, exit_pos):
    """Returns next step toward exit using BFS pathfinding."""
    rows, cols = len(maze), len(maze[0])
    queue = deque([(bot_pos, [])])
    visited = set([bot_pos])

    while queue:
        (r,c), path = queue.popleft()
        if (r,c) == exit_pos:
            return path[0] if path else bot_pos
        for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols and maze[nr][nc] != 1 and (nr,nc) not in visited:
                visited.add((nr,nc))
                queue.append(((nr,nc), path+[(nr,nc)]))
    return bot_pos  # fallback (no path)

