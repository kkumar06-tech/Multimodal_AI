import array, pygame, random, os, json
from datetime import datetime
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

import time

# Initialize pygame
pygame.init()

class Maze:

    # Colors
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    RED = (255, 0, 0)     
    GOLD = (255, 215, 0)   # For highlighting Goal
    

    def __init__(self, WIDTH, HEIGHT, ROWS, COLS, CELL_SIZE, screen):
        self.WIDTH = WIDTH
        self.HEIGHT = HEIGHT
        self.ROWS = ROWS
        self.COLS = COLS
        self.CELL_SIZE = CELL_SIZE
        self.screen = screen
        self.path = []
        self.text_grid = []

        # Initialize grid with walls
        self.grid = [[1 for _ in range(self.ROWS)] for _ in range(self.COLS)]
        self.text_grid = [["⯀ " for _ in range(self.ROWS)] for _ in range(self.COLS)]  

        # Start from a random cell
        self.start_y, self.start_x = random.randint(0, self.ROWS-1), random.randint(0, self.COLS-1) 
        self.generate_maze()
    
    def draw_grid(self, current=None, frontier=None):
        self.screen.fill(self.BLACK)

        for row in range(self.ROWS):
            for col in range(self.COLS):
                if(self.grid[row][col] == 0):
                    color = self.WHITE
                elif(self.grid[row][col] == 2):
                    color = self.GOLD
                else:
                    color = self.BLACK
                pygame.draw.rect(self.screen, color, 
                            (col * self.CELL_SIZE, row * self.CELL_SIZE, 
                                self.CELL_SIZE, self.CELL_SIZE))

        pygame.display.flip()

    def generate_maze(self):
             
        self.grid[self.start_y][self.start_x] = 0
        self.text_grid[self.start_y][self.start_x] = "· "
        
        # Initialize frontier cells
        frontier = []
        self.add_frontier_cells(self.start_y, self.start_x, frontier)
        
        while frontier:
            # Handle pygame events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return None
            
            # Pick a random frontier cell
            current = random.choice(frontier)
            frontier.remove(current)
            y, x = current
            
            # Find neighbors that are paths
            neighbors = []
            for dy, dx in [(0, 2), (2, 0), (0, -2), (-2, 0)]:
                ny, nx = y + dy, x + dx
                if 0 <= ny < self.ROWS and 0 <= nx < self.COLS and self.grid[ny][nx] == 0:
                    neighbors.append((ny, nx))
            
            if neighbors:
                # Connect to a random neighbor
                ny, nx = random.choice(neighbors)

                # Mark the cell and the wall between as path
                self.grid[y][x] = 0
                self.text_grid[y][x] = "· "
                self.path.append((y,x))

                ywall = y + (ny - y) // 2
                xwall = x + (nx - x) // 2
                self.grid[ywall][xwall] = 0
                self.text_grid[ywall][xwall] = "· "
                self.path.append((ywall, xwall))

                # Add new frontier cells
                self.add_frontier_cells(y, x, frontier)

        if self.path:
            (y, x) = random.choice(self.path)
            self.grid[y][x] = 2
            self.end_point = (y,x)
            self.text_grid[y][x] = "G "
        
    def add_frontier_cells(self, y, x, frontier):

        # Check in all four directions
        for dy, dx in [(0, 2), (2, 0), (0, -2), (-2, 0)]:
            ny, nx = y + dy, x + dx
            if (0 <= ny < self.ROWS and 0 <= nx < self.COLS and 
                self.grid[ny][nx] == 1 and 
                (ny, nx) not in frontier):
                frontier.append((ny, nx))

    def draw_grid_with_coordinates(self):
    
        # 1. Draw the maze first (walls, paths, etc.)
        self.draw_grid()
        
        # 2. Draw grid lines
        GRID_COLOR = (50, 50, 50)  # Dark gray - subtle
        
        # Vertical lines (for X axis)
        for col in range(self.COLS+1):
            x = col * self.CELL_SIZE
            pygame.draw.line(self.screen, GRID_COLOR, 
                            (x, 0), (x, self.HEIGHT), 1)
        
        # Horizontal lines (for Y axis)
        for row in range(self.ROWS+1):
            y = row * self.CELL_SIZE
            pygame.draw.line(self.screen, GRID_COLOR,
                            (0, y), (self.WIDTH, y), 1)
        """
        # 3. Draw coordinate labels
        font = pygame.font.Font(None, 16)  # Small font
        LABEL_COLOR = (200, 200, 200)  # Light gray
        
        # X-axis labels (top)
        for col in range(self.COLS):y
            if col % 5 == 0:  # Label every 5th column to avoid clutter
                x = col * self.CELL_SIZE + self.CELL_SIZE // 2
                label = font.render(str(col), True, LABEL_COLOR)
                label_rect = label.get_rect(center=(x, 10))
                self.screen.blit(label, label_rect)
        
        # Y-axis labels (left)
        for row in range(self.ROWS):
            if row % 5 == 0:  # Label every 5th row
                y = row * self.CELL_SIZE + self.CELL_SIZE // 2
                label = font.render(str(row), True, LABEL_COLOR)
                label_rect = label.get_rect(center=(10, y))
                self.screen.blit(label, label_rect)
        """
        pygame.display.flip()
    
    def save_maze(self, filepath=None, maze_name=None):
        """
        Save the current maze to a JSON file
        
        Args:
            filepath: Full path to save file. If None, auto-generates in ../data/mazes/
            maze_name: Optional name for the maze. If None, uses timestamp
        
        Returns:
            Path to saved file
        """
        # Create mazes directory if it doesn't exist
        if filepath is None:
            base_dir = os.path.abspath(os.path.dirname(__file__))
            mazes_dir = os.path.join(base_dir, "../data/mazes")
            os.makedirs(mazes_dir, exist_ok=True)
            
            # Generate filename
            if maze_name is None:
                maze_name = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = os.path.join(mazes_dir, f"maze_{maze_name}.json")
        
        # Prepare maze data
        maze_data = {
            "dimensions": {
                "width": self.WIDTH,
                "height": self.HEIGHT,
                "rows": self.ROWS,
                "cols": self.COLS,
                "cell_size": self.CELL_SIZE
            },
            "grid": self.grid,
            "start_point": [self.start_y, self.start_x],
            "end_point": list(self.end_point) if self.end_point else None,
            "path": self.path,
            "metadata": {
                "created_at": datetime.now().isoformat(),
                "total_path_cells": len(self.path)
            }
        }
        
        # Save to file
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(maze_data, f, indent=2)
        
        print(f"✓ Maze saved to: {filepath}")
        return filepath


    def load_maze(self, filepath):
        """
        Load a maze from a JSON file
        
        Args:
            filepath: Path to the maze JSON file
        
        Returns:
            True if successful, False otherwise
        """
        if not os.path.exists(filepath):
            print(f"❌ Maze file not found: {filepath}")
            return False
        
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                maze_data = json.load(f)
            
            # Verify dimensions match
            dims = maze_data["dimensions"]
            if (dims["rows"] != self.ROWS or dims["cols"] != self.COLS):
                print(f"⚠️  Warning: Maze dimensions ({dims['rows']}x{dims['cols']}) "
                    f"don't match current settings ({self.ROWS}x{self.COLS})")
                print("   Loading anyway, but display might be incorrect.")
            
            # Load maze data
            self.grid = maze_data["grid"]
            self.start_y, self.start_x = maze_data["start_point"]
            self.end_point = tuple(maze_data["end_point"]) if maze_data["end_point"] else None
            self.path = [tuple(p) if isinstance(p, list) else p for p in maze_data["path"]]
            
            # Rebuild text_grid from loaded grid
            self.rebuild_text_grid()
            
            print(f"✓ Maze loaded from: {filepath}")
            print(f"  Start: ({self.start_y}, {self.start_x})")
            print(f"  End: {self.end_point}")
            print(f"  Path cells: {len(self.path)}")
            return True
            
        except Exception as e:
            print(f"❌ Error loading maze: {e}")
            return False


    def rebuild_text_grid(self):
        """Rebuild text_grid from grid to ensure consistency"""
        self.text_grid = [["⯀ " for _ in range(self.COLS)] for _ in range(self.ROWS)]
        
        for row in range(self.ROWS):
            for col in range(self.COLS):
                if self.grid[row][col] == 0:
                    self.text_grid[row][col] = "· "
                elif self.grid[row][col] == 2:
                    self.text_grid[row][col] = "G "
                else:
                    self.text_grid[row][col] = "⯀ "


    def get_end_point(self):
        return self.end_point

    def get_random_empty_cell(self):
        return random.choice(self.path)
    
    def get_maze(self):
        return self.grid
    
    def get_dimensions(self):
        return self.WIDTH, self.HEIGHT

    def get_cell_size(self):
        return self.CELL_SIZE
    
    def get_rows_cols(self):
        return self.ROWS, self.COLS

    def get_current_state(self):
        
        string_row = ["".join(row) for row in self.text_grid]
        string_grid = "\n".join(string_row)

        return string_grid

    def set_bot_pos(self, bot_pos, prev_pos):
        y,x = bot_pos
        py, px = prev_pos
        
        if prev_pos != ():
            (y,x) = prev_pos
            self.text_grid[y][x] = "○ "  
        
        (y,x) = bot_pos
        self.text_grid[y][x] = "B "

        if self.end_point == bot_pos:
            self.text_grid[y][x] = "X "