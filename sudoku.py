import pygame
import sys
from copy import deepcopy

CELL_SIZE = 60
GRID_PADDING = 20
FPS = 60

BG_COLOR = (255, 240, 245) 
COLOR_PINK_DARK = (120, 120, 120)  
COLOR_PINK_LIGHT = (255, 204, 213)
LINE_COLOR = COLOR_PINK_DARK
HIGHLIGHT_BLOCK_COLOR = COLOR_PINK_LIGHT

FIXED_NUM_COLOR = COLOR_PINK_DARK
FIXED_NUM_COLOR = (192, 108, 132) 
SOLVE_STEP_COLOR = (46, 204, 113) 
USER_NUM_COLOR = (192, 108, 132)  


SELECT_COLOR = (255, 230, 150)
WRONG_COLOR = (231, 76, 60)

BTN_SOLVE = (100, 170, 100)
BTN_ACTION = (120, 120, 120)

GRID_OFFSET_Y = GRID_PADDING + 40

START_BOARD = [
    [7,8,0,4,0,0,1,2,0],
    [6,0,0,0,7,5,0,0,9],
    [0,0,0,6,0,1,0,7,8],
    [0,0,7,0,4,0,2,6,0],
    [0,0,1,0,5,0,9,3,0],
    [9,0,4,0,6,0,0,0,5],
    [0,7,0,3,0,0,0,1,2],
    [1,2,0,0,0,7,4,0,0],
    [0,4,9,2,0,6,0,0,7]
]

def valid(board, num, pos):
    row, col = pos
    for c in range(9):
        if board[row][c] == num and c != col:
            return False
    for r in range(9):
        if board[r][col] == num and r != row:
            return False
    box_x = col // 3
    box_y = row // 3
    for r in range(box_y * 3, box_y * 3 + 3):
        for c in range(box_x * 3, box_x * 3 + 3):
            if board[r][c] == num and (r, c) != pos:
                return False
    return True

def find_empty(board):
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                return (r, c)
    return None

def solver_generator(board):
    empty = find_empty(board)
    if not empty:
        yield ('done', deepcopy(board))
        return
    r, c = empty
    for num in range(1, 10):
        if valid(board, num, (r, c)):
            board[r][c] = num
            yield ('place', (r, c), num)
            for step in solver_generator(board):
                if step[0] == 'done':
                    yield step
                    return
                else:
                    yield step
            board[r][c] = 0
            yield ('remove', (r, c))
    yield ('backtrack_fail', (r, c))
    return

def pos_to_cell(pos):
    x, y = pos
    gx = GRID_PADDING
    gy = GRID_OFFSET_Y
    if x < gx or y < gy:
        return None
    rel_x = x - gx
    rel_y = y - gy
    c = rel_x // CELL_SIZE
    r = rel_y // CELL_SIZE
    if 0 <= r < 9 and 0 <= c < 9:
        return (r, c)
    return None

def draw_grid(screen, board, fixed_positions, selected_cell, highlight_steps, wrong_cells, fonts, solving):
    total_size = CELL_SIZE * 9
    screen.fill(BG_COLOR)
    title_font = fonts['big']
    title = title_font.render("SUDOKU", True, COLOR_PINK_DARK)
    screen.blit(title, title.get_rect(center=(screen.get_width()//2, GRID_PADDING//2 + 15)))
    
    if selected_cell:
        r_sel, c_sel = selected_cell
        pygame.draw.rect(screen, HIGHLIGHT_BLOCK_COLOR, (GRID_PADDING, GRID_OFFSET_Y + r_sel*CELL_SIZE, total_size, CELL_SIZE))
        pygame.draw.rect(screen, HIGHLIGHT_BLOCK_COLOR, (GRID_PADDING + c_sel*CELL_SIZE, GRID_OFFSET_Y, CELL_SIZE, total_size))
        br, bc = (r_sel//3)*3, (c_sel//3)*3
        for i in range(br, br+3):
            for j in range(bc, bc+3):
                pygame.draw.rect(screen, HIGHLIGHT_BLOCK_COLOR, (GRID_PADDING + j*CELL_SIZE, GRID_OFFSET_Y + i*CELL_SIZE, CELL_SIZE, CELL_SIZE))
                
    for r in range(9):
        for c in range(9):
            x = GRID_PADDING + c*CELL_SIZE
            y = GRID_OFFSET_Y + r*CELL_SIZE
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, (255,255,255), rect)
            if selected_cell == (r,c):
                pygame.draw.rect(screen, SELECT_COLOR, rect)
                pygame.draw.rect(screen, COLOR_PINK_DARK, rect, 3)
            if (r,c) in wrong_cells:
                pygame.draw.rect(screen, WRONG_COLOR, rect, 4)
            val = board[r][c]
            if val != 0:
                font = fonts['num']
                if (r,c) in fixed_positions:
                    color = FIXED_NUM_COLOR
                elif solving and highlight_steps and highlight_steps[0][0]=='place' and (r,c)==highlight_steps[0][1]:
                    color = SOLVE_STEP_COLOR
                else:
                    color = USER_NUM_COLOR
                screen.blit(font.render(str(val), True, color), font.render(str(val), True, color).get_rect(center=rect.center))
    for step in highlight_steps:
        if step[0]=='place':
            r,c = step[1]
            s = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            s.fill((46,204,113,100))
            screen.blit(s, (GRID_PADDING+c*CELL_SIZE, GRID_OFFSET_Y+r*CELL_SIZE))
    for i in range(10):
        lw = 4 if i%3==0 else 1
        pygame.draw.line(screen, LINE_COLOR, (GRID_PADDING + i*CELL_SIZE, GRID_OFFSET_Y), (GRID_PADDING + i*CELL_SIZE, GRID_OFFSET_Y + total_size), lw)
        pygame.draw.line(screen, LINE_COLOR, (GRID_PADDING, GRID_OFFSET_Y + i*CELL_SIZE), (GRID_PADDING + total_size, GRID_OFFSET_Y + i*CELL_SIZE), lw)


def draw_buttons(screen, font, solving, screen_size):
    y0 = GRID_OFFSET_Y + 9*CELL_SIZE + 30
    btn_w, btn_h, gap = 90,30,8
    buttons_info = [
        ('Solve', BTN_SOLVE if not solving else WRONG_COLOR),
        ('Step', BTN_ACTION),
        ('Reset', BTN_ACTION),
        ('Quit', BTN_ACTION)
    ]
    total_width = btn_w*len(buttons_info) + gap*(len(buttons_info)-1)
    start_x = (screen_size - total_width)//2
    current_x = start_x
    for name,color in buttons_info:
        rect = pygame.Rect(current_x, y0, btn_w, btn_h)
        pygame.draw.rect(screen, color, rect, 0, 5)
        pygame.draw.rect(screen, COLOR_PINK_DARK, rect, 2, 5)
        screen.blit(font.render(name, True, (255,255,255)), font.render(name, True, (255,255,255)).get_rect(center=rect.center))
        current_x += btn_w + gap
    status = f"{'Solving (Auto)' if solving else 'Idle (Manual)'}"
    screen.blit(font.render(status, True, COLOR_PINK_DARK), font.render(status, True, COLOR_PINK_DARK).get_rect(center=(screen_size//2, y0+btn_h+15)))

def get_button_at(pos, screen_size):
    x,y = pos
    y0 = GRID_OFFSET_Y + 9*CELL_SIZE + 30
    btn_w, btn_h, gap = 90,30,8
    buttons_count = 4
    total_width = btn_w*buttons_count + gap*(buttons_count-1)
    start_x = (screen_size - total_width)//2
    current_x = start_x
    for i in range(buttons_count):
        rect = pygame.Rect(current_x, y0, btn_w, btn_h)
        if rect.collidepoint(pos):
            return i
        current_x += btn_w + gap
    return None
def main():
    pygame.init()
    total_grid_size = CELL_SIZE*9
    grid_w = total_grid_size + GRID_PADDING*2
    grid_h = GRID_OFFSET_Y + total_grid_size + 20 + 70
    screen = pygame.display.set_mode((grid_w, grid_h))
    pygame.display.set_caption("Sudoku Solver & Visualizer")
    clock = pygame.time.Clock()
    
    font = pygame.font.SysFont('Arial',20)
    bigfont = pygame.font.SysFont('Arial',36,bold=True)
    numfont = pygame.font.SysFont('Arial',38,bold=True)
    fonts = {'small':font,'big':bigfont,'num':numfont}

    board = deepcopy(START_BOARD)
    fixed_positions = {(r,c) for r in range(9) for c in range(9) if START_BOARD[r][c]!=0}
    selected=None
    solving=False
    solver_gen=None
    highlight_steps=[]
    wrong_cells=set()
    auto_step_timer=0

    def update_fixed_positions(current_board):
        nonlocal fixed_positions
        fixed_positions = {(r,c) for r in range(9) for c in range(9) if current_board[r][c]!=0}
    def reset_board():
        nonlocal board,fixed_positions,selected,solving,solver_gen,highlight_steps,wrong_cells
        board=deepcopy(START_BOARD)
        update_fixed_positions(board)
        selected=None
        solving=False
        solver_gen=None
        highlight_steps=[]
        wrong_cells=set()

    reset_board()
    running=True
    step_once=False
    speed=60
    while running:
        dt=clock.tick(FPS)
        auto_step_timer+=dt
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                running=False
            elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                btn_index = get_button_at(event.pos, grid_w)
                if btn_index is not None:
                    if btn_index==0:
                        if not solving:
                            solver_gen=solver_generator(deepcopy(board))
                            solving=True
                            highlight_steps=[]
                            wrong_cells=set()
                        else:
                            solving=False
                            solver_gen=None
                    elif btn_index==1:
                        if not solving:
                            solver_gen=solver_generator(deepcopy(board))
                            solving=True
                        step_once=True
                    elif btn_index==2:
                        reset_board()
                    elif btn_index==3:
                        running=False
                else:
                    cell = pos_to_cell(event.pos)
                    if cell:
                        selected=cell
                        solving=False
                        solver_gen=None
            elif event.type==pygame.KEYDOWN:
                if selected and selected not in fixed_positions and not solving:
                    r,c = selected
                    if event.unicode.isdigit() and 1<=int(event.unicode)<=9:
                        board[r][c]=int(event.unicode)
                    elif event.key in (pygame.K_BACKSPACE, pygame.K_DELETE) or event.unicode=='0':
                        board[r][c]=0

        if solving and solver_gen:
            do_step = step_once or auto_step_timer>=speed
            if do_step:
                try:
                    step=next(solver_gen)
                    auto_step_timer=0
                    step_type=step[0]
                    if step_type=='place':
                        r,c=step[1]
                        board[r][c]=step[2]
                        highlight_steps=[step]
                    elif step_type=='remove':
                        r,c=step[1]
                        board[r][c]=0
                        highlight_steps=[]
                    elif step_type=='done':
                        board=deepcopy(step[1])
                        solving=False
                        solver_gen=None
                        highlight_steps=[]
                    elif step_type=='backtrack_fail':
                        highlight_steps=[]
                    step_once=False
                except StopIteration:
                    solving=False
                    solver_gen=None
                    highlight_steps=[]

        if not solving:
            wrong_cells=set()
            for r in range(9):
                for c in range(9):
                    val=board[r][c]
                    if val!=0:
                        temp=board[r][c]
                        board[r][c]=0
                        if not valid(board,temp,(r,c)):
                            wrong_cells.add((r,c))
                        board[r][c]=temp
        else:
            wrong_cells=set()

        draw_grid(screen,board,fixed_positions,selected,highlight_steps,wrong_cells,fonts,solving)
        draw_buttons(screen,font,solving,grid_w)
        pygame.display.flip()
    pygame.quit()
    sys.exit()

if __name__=='__main__':
    main()
