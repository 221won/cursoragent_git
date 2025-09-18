import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
GRID_WIDTH = 10
GRID_HEIGHT = 20
CELL_SIZE = 30
GRID_X_OFFSET = 50
GRID_Y_OFFSET = 50

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)
BLUE = (0, 0, 255)
ORANGE = (255, 165, 0)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)
PURPLE = (128, 0, 128)
RED = (255, 0, 0)
GRAY = (128, 128, 128)

# Tetris pieces (tetrominoes)
PIECES = [
    # I piece
    [['.....',
      '..#..',
      '..#..',
      '..#..',
      '..#..'],
     ['.....',
      '.....',
      '####.',
      '.....',
      '.....']],
    
    # O piece
    [['.....',
      '.....',
      '.##..',
      '.##..',
      '.....']],
    
    # T piece
    [['.....',
      '.....',
      '.#...',
      '###..',
      '.....'],
     ['.....',
      '.....',
      '.#...',
      '.##..',
      '.#...'],
     ['.....',
      '.....',
      '.....',
      '###..',
      '.#...'],
     ['.....',
      '.....',
      '.#...',
      '##...',
      '.#...']],
    
    # S piece
    [['.....',
      '.....',
      '.##..',
      '##...',
      '.....'],
     ['.....',
      '.#...',
      '.##..',
      '..#..',
      '.....']],
    
    # Z piece
    [['.....',
      '.....',
      '##...',
      '.##..',
      '.....'],
     ['.....',
      '..#..',
      '.##..',
      '.#...',
      '.....']],
    
    # J piece
    [['.....',
      '.#...',
      '.#...',
      '##...',
      '.....'],
     ['.....',
      '.....',
      '#....',
      '###..',
      '.....'],
     ['.....',
      '.##..',
      '.#...',
      '.#...',
      '.....'],
     ['.....',
      '.....',
      '###..',
      '..#..',
      '.....']],
    
    # L piece
    [['.....',
      '..#..',
      '..#..',
      '.##..',
      '.....'],
     ['.....',
      '.....',
      '###..',
      '#....',
      '.....'],
     ['.....',
      '##...',
      '.#...',
      '.#...',
      '.....'],
     ['.....',
      '.....',
      '..#..',
      '###..',
      '.....']]
]

PIECE_COLORS = [CYAN, YELLOW, PURPLE, GREEN, RED, BLUE, ORANGE]

class TetrisPiece:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.piece_type = random.randint(0, len(PIECES) - 1)
        self.rotation = 0
        self.color = PIECE_COLORS[self.piece_type]
    
    def get_rotated_piece(self):
        return PIECES[self.piece_type][self.rotation % len(PIECES[self.piece_type])]
    
    def get_cells(self):
        cells = []
        piece = self.get_rotated_piece()
        for row in range(len(piece)):
            for col in range(len(piece[row])):
                if piece[row][col] == '#':
                    cells.append((self.x + col, self.y + row))
        return cells

class TetrisGame:
    def __init__(self):
        self.grid = [[BLACK for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = TetrisPiece(GRID_WIDTH // 2 - 2, 0)
        self.score = 0
        self.lines_cleared = 0
        self.fall_time = 0
        self.fall_speed = 500  # milliseconds
        self.game_over = False
        
        # Screen setup
        self.screen_width = GRID_WIDTH * CELL_SIZE + 2 * GRID_X_OFFSET + 200
        self.screen_height = GRID_HEIGHT * CELL_SIZE + 2 * GRID_Y_OFFSET
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Tetris")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
    
    def is_valid_position(self, piece, dx=0, dy=0, rotation=0):
        test_piece = TetrisPiece(piece.x + dx, piece.y + dy)
        test_piece.piece_type = piece.piece_type
        test_piece.rotation = (piece.rotation + rotation) % len(PIECES[piece.piece_type])
        
        for x, y in test_piece.get_cells():
            if x < 0 or x >= GRID_WIDTH or y >= GRID_HEIGHT:
                return False
            if y >= 0 and self.grid[y][x] != BLACK:
                return False
        return True
    
    def place_piece(self, piece):
        for x, y in piece.get_cells():
            if y >= 0:
                self.grid[y][x] = piece.color
        
        # Check for completed lines
        self.clear_lines()
        
        # Create new piece
        self.current_piece = TetrisPiece(GRID_WIDTH // 2 - 2, 0)
        
        # Check if game is over
        if not self.is_valid_position(self.current_piece):
            self.game_over = True
    
    def clear_lines(self):
        lines_to_clear = []
        for y in range(GRID_HEIGHT):
            if all(cell != BLACK for cell in self.grid[y]):
                lines_to_clear.append(y)
        
        for y in lines_to_clear:
            del self.grid[y]
            self.grid.insert(0, [BLACK for _ in range(GRID_WIDTH)])
        
        self.lines_cleared += len(lines_to_clear)
        self.score += len(lines_to_clear) * 100
    
    def move_piece(self, dx, dy):
        if self.is_valid_position(self.current_piece, dx, dy):
            self.current_piece.x += dx
            self.current_piece.y += dy
            return True
        return False
    
    def rotate_piece(self):
        if self.is_valid_position(self.current_piece, rotation=1):
            self.current_piece.rotation = (self.current_piece.rotation + 1) % len(PIECES[self.current_piece.piece_type])
    
    def drop_piece(self):
        while self.move_piece(0, 1):
            pass
        self.place_piece(self.current_piece)
    
    def update(self, dt):
        if self.game_over:
            return
        
        self.fall_time += dt
        if self.fall_time >= self.fall_speed:
            if not self.move_piece(0, 1):
                self.place_piece(self.current_piece)
            self.fall_time = 0
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw grid
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                rect = pygame.Rect(
                    GRID_X_OFFSET + x * CELL_SIZE,
                    GRID_Y_OFFSET + y * CELL_SIZE,
                    CELL_SIZE,
                    CELL_SIZE
                )
                pygame.draw.rect(self.screen, self.grid[y][x], rect)
                pygame.draw.rect(self.screen, WHITE, rect, 1)
        
        # Draw current piece
        if not self.game_over:
            for x, y in self.current_piece.get_cells():
                if y >= 0:
                    rect = pygame.Rect(
                        GRID_X_OFFSET + x * CELL_SIZE,
                        GRID_Y_OFFSET + y * CELL_SIZE,
                        CELL_SIZE,
                        CELL_SIZE
                    )
                    pygame.draw.rect(self.screen, self.current_piece.color, rect)
                    pygame.draw.rect(self.screen, WHITE, rect, 1)
        
        # Draw score and info
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        lines_text = self.font.render(f"Lines: {self.lines_cleared}", True, WHITE)
        
        self.screen.blit(score_text, (GRID_X_OFFSET + GRID_WIDTH * CELL_SIZE + 20, 50))
        self.screen.blit(lines_text, (GRID_X_OFFSET + GRID_WIDTH * CELL_SIZE + 20, 100))
        
        # Draw game over message
        if self.game_over:
            game_over_text = self.font.render("GAME OVER", True, RED)
            restart_text = self.font.render("Press R to restart", True, WHITE)
            
            text_rect = game_over_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            restart_rect = restart_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 50))
            
            self.screen.blit(game_over_text, text_rect)
            self.screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
    
    def restart(self):
        self.__init__()

def main():
    game = TetrisGame()
    running = True
    
    while running:
        dt = game.clock.tick(60)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.KEYDOWN:
                if game.game_over:
                    if event.key == pygame.K_r:
                        game.restart()
                else:
                    if event.key == pygame.K_LEFT:
                        game.move_piece(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        game.move_piece(1, 0)
                    elif event.key == pygame.K_DOWN:
                        if game.move_piece(0, 1):
                            game.score += 1
                    elif event.key == pygame.K_UP:
                        game.rotate_piece()
                    elif event.key == pygame.K_SPACE:
                        game.drop_piece()
        
        game.update(dt)
        game.draw()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()