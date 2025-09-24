import pygame
import sys
import time
from typing import List, Tuple

# Khởi tạo pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 950
BOARD_SIZE = 450
BOARD_OFFSET_X = 50
BOARD_OFFSET_Y = 100

# Vị trí cho bảng điều khiển bên phải
RIGHT_PANEL_X = BOARD_OFFSET_X + BOARD_SIZE + 50
ARRAY_DISPLAY_Y = BOARD_OFFSET_Y + BOARD_SIZE + 25

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BROWN_LIGHT = (240, 217, 181)
BROWN_DARK = (181, 136, 99)
QUEEN_COLOR = (220, 20, 60)
HIGHLIGHT_COLOR = (255, 255, 0)
CONFLICT_COLOR = (255, 100, 100)
SAFE_COLOR = (100, 255, 100)
BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER_COLOR = (100, 149, 237)
TEXT_COLOR = (50, 50, 50)
ARRAY_TRUE_COLOR = (255, 100, 100)
ARRAY_FALSE_COLOR = (200, 200, 200)
ARRAY_CHANGED_COLOR = (255, 200, 0)
SOLUTION_COLOR = (100, 200, 100)
PANEL_BG_COLOR = (240, 240, 255)

# Tên file font hỗ trợ tiếng Việt
FONT_FILE = "NotoSans-Regular.ttf"

class NQueensVisualizer:
    def __init__(self, n: int = 8):
        self.n = n
        self.solution = [-1] * n
        self.cols_used = [False] * n
        self.main_diag_used = [False] * (2 * n - 1)
        self.anti_diag_used = [False] * (2 * n - 1)
        # MẢNG MỚI: Lưu các vị trí đã thử và thất bại
        self.tried_positions = [[False for _ in range(n)] for _ in range(n)]

        # Animation control
        self.current_row = 0
        self.current_col = 0
        self.solutions_found = []
        self.is_running = False
        self.speed = 1.0
        self.last_step_time = 0
        self.backtracking = False
        self.highlight_pos = None
        self.solution_just_found = False
        self.safe_pos_found = None

        # Tracking changes
        self.last_solution = [-1] * n
        self.last_cols_used = [False] * n
        self.last_main_diag = [False] * (2 * n - 1)
        self.last_anti_diag = [False] * (2 * n - 1)
        self.step_explanation = "Chào mừng! Nhấn Start để bắt đầu thuật toán N-Queens."
        self.current_action = "SẴN SÀNG"

        # GUI và Fonts
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("N-Queens Algorithm Visualizer - Educational Version")
        try:
            self.font_small = pygame.font.Font(FONT_FILE, 16)
            self.font_medium = pygame.font.Font(FONT_FILE, 22)
            self.font_large = pygame.font.Font(FONT_FILE, 32)
        except pygame.error:
            print(f"Lỗi: Không tìm thấy file font '{FONT_FILE}'.")
            self.font_small, self.font_medium, self.font_large = pygame.font.SysFont('arial', 18), pygame.font.SysFont('arial', 24), pygame.font.SysFont('arial', 36)
        
        # Tải ảnh quân hậu
        try:
            self.queen_img_original = pygame.image.load("queens.png").convert_alpha()
            cell_size = BOARD_SIZE // self.n
            queen_size = int(cell_size * 0.8)
            self.queen_img = pygame.transform.smoothscale(self.queen_img_original, (queen_size, queen_size))
        except pygame.error:
            print("Lỗi: Không tìm thấy file 'queens.png'.")
            self.queen_img = None

        self.buttons = self.create_buttons()
        self.array_cell_size = max(15, min(30, (WINDOW_WIDTH - BOARD_OFFSET_X * 2) // (2 * n)))

    def create_buttons(self) -> List[dict]:
        # ... (Hàm này không thay đổi)
        button_width, button_height = 140, 40
        start_x, start_y = RIGHT_PANEL_X, BOARD_OFFSET_Y
        buttons = [
            {"rect": pygame.Rect(start_x, start_y, button_width, button_height), "text": "Start/Stop", "action": "toggle_run"},
            {"rect": pygame.Rect(start_x, start_y + 50, button_width, button_height), "text": "Bước tiếp", "action": "step_forward"},
            {"rect": pygame.Rect(start_x, start_y + 100, button_width, button_height), "text": "Reset", "action": "reset"},
            {"rect": pygame.Rect(start_x, start_y + 150, 65, button_height), "text": "Chậm", "action": "speed_down"},
            {"rect": pygame.Rect(start_x + 75, start_y + 150, 65, button_height), "text": "Nhanh", "action": "speed_up"},
        ]
        return buttons

    def is_safe(self, row: int, col: int) -> bool:
        # ... (Hàm này không thay đổi)
        main_diag_index = row - col + self.n - 1
        anti_diag_index = row + col
        return not (self.cols_used[col] or self.main_diag_used[main_diag_index] or self.anti_diag_used[anti_diag_index])

    def place_queen(self, row: int, col: int):
        self.solution[row] = col
        self.cols_used[col] = True
        main_diag_index = row - col + self.n - 1
        anti_diag_index = row + col
        self.main_diag_used[main_diag_index] = True
        self.anti_diag_used[anti_diag_index] = True
        self.current_action = "ĐẶT HẬU"
        self.step_explanation = f"Đặt hậu tại ({row}, {col}):\n- Solution[{row}] = {col}\n- Đánh dấu các cột và đường chéo liên quan.\n=> Chuyển sang hàng {row + 1}."
        
        # XÓA DẤU VẾT: Khi tiến tới, hàng tiếp theo phải là một "trang giấy trắng"
        next_row = row + 1
        if next_row < self.n:
            for c in range(self.n):
                self.tried_positions[next_row][c] = False

    def remove_queen(self, row: int):
        if self.solution[row] != -1:
            col = self.solution[row]
            
            # ĐÁNH DẤU: Vị trí (row, col) này đã dẫn đến ngõ cụt.
            self.tried_positions[row][col] = True
            
            main_diag_index, anti_diag_index = row - col + self.n - 1, row + col
            self.solution[row] = -1
            self.cols_used[col] = False
            self.main_diag_used[main_diag_index] = False
            self.anti_diag_used[anti_diag_index] = False
            self.current_action = "QUAY LUI"
            self.step_explanation = f"Quay lui từ hàng {row}:\n- Gỡ hậu khỏi ({row}, {col}).\n- Ô ({row}, {col}) được đánh dấu là đã thất bại."


    def solve_step(self) -> bool:
        # --- LOGIC MỚI ---
        # BƯỚC 2: Nếu bước trước đã tìm thấy ô an toàn, bây giờ mới ĐẶT HẬU
        if self.safe_pos_found:
            row, col = self.safe_pos_found
            self.place_queen(row, col)
            self.current_row += 1
            self.current_col = 0
            self.backtracking = False
            self.highlight_pos = None
            self.safe_pos_found = None # Reset lại trạng thái
            return True

        if self.solution_just_found:
            self.solution_just_found = False
            self.current_row -= 1
            if self.current_row >= 0:
                self.current_col = self.solution[self.current_row] + 1
                self.remove_queen(self.current_row)
            self.backtracking = True
            return True

        if self.current_row == self.n:
            self.solutions_found.append(self.solution[:])
            self.current_action = "TÌM THẤY NGHIỆM"
            self.step_explanation = f"Tìm thấy nghiệm #{len(self.solutions_found)}: {self.solution}\nNhấn 'Bước tiếp' hoặc 'Start' để tìm nghiệm khác."
            self.solution_just_found = True
            self.is_running = False
            return True

        if self.current_row < 0:
            self.current_action = "HOÀN THÀNH"
            self.step_explanation = f"Đã duyệt hết tất cả khả năng.\nTổng số nghiệm tìm được: {len(self.solutions_found)}\nNhấn Reset để thử lại."
            self.is_running = False
            return False

        while self.current_col < self.n:
            self.highlight_pos = (self.current_row, self.current_col)
            
            # BƯỚC 1: KIỂM TRA ô, nếu an toàn thì chỉ thông báo và dừng lại
            if self.is_safe(self.current_row, self.current_col) and not self.tried_positions[self.current_row][self.current_col]:
                self.current_action = "KIỂM TRA (AN TOÀN)"
                self.step_explanation = f"Kiểm tra ({self.current_row}, {self.current_col}):\nAN TOÀN. Đủ điều kiện đặt hậu.\nNhấn 'Bước tiếp' để xác nhận."
                self.safe_pos_found = (self.current_row, self.current_col) # Lưu lại vị trí an toàn
                self.is_running = False # Tạm dừng để người dùng thấy
                return True
            
            # Nếu vị trí không an toàn
            else:
                conflicts = []
                if not self.is_safe(self.current_row, self.current_col):
                    if self.cols_used[self.current_col]: conflicts.append(f"cột {self.current_col}")
                    main_idx = self.current_row - self.current_col + self.n - 1
                    if self.main_diag_used[main_idx]: conflicts.append("chéo chính")
                    anti_idx = self.current_row + self.current_col
                    if self.anti_diag_used[anti_idx]: conflicts.append("chéo phụ")
                if self.tried_positions[self.current_row][self.current_col]: conflicts.append("đã thử thất bại")
                
                self.current_action = "KIỂM TRA (XUNG ĐỘT)"
                self.step_explanation = f"Kiểm tra ({self.current_row}, {self.current_col}):\n KHÔNG AN TOÀN - Bị chặn bởi {', '.join(conflicts)}."
                self.current_col += 1
                return True

        # Nếu vòng lặp kết thúc (không còn cột nào để thử), thực hiện quay lui
        self.current_action = "QUAY LUI"
        self.step_explanation = f"Hàng {self.current_row}: Không còn vị trí nào hợp lệ.\n→ Quay về hàng {self.current_row - 1} để thử tiếp."
        self.highlight_pos = None
        self.current_row -= 1
        if self.current_row >= 0:
            self.current_col = self.solution[self.current_row] + 1
            self.remove_queen(self.current_row)
        self.backtracking = True
        return True

    def draw_board(self):
        cell_size = BOARD_SIZE // self.n
        for row in range(self.n):
            for col in range(self.n):
                x, y = BOARD_OFFSET_X + col * cell_size, BOARD_OFFSET_Y + row * cell_size
                color = BROWN_LIGHT if (row + col) % 2 == 0 else BROWN_DARK
                pygame.draw.rect(self.screen, color, (x, y, cell_size, cell_size))

                if self.solution[row] == col:
                    if self.queen_img:
                        img_rect = self.queen_img.get_rect(center=(x + cell_size // 2, y + cell_size // 2))
                        self.screen.blit(self.queen_img, img_rect)
                    else:
                        queen_text = self.font_medium.render("♛", True, QUEEN_COLOR)
                        self.screen.blit(queen_text, queen_text.get_rect(center=(x + cell_size // 2, y + cell_size // 2)))
                else:
                    if self.highlight_pos and row == self.highlight_pos[0] and col == self.highlight_pos[1]:
                        pygame.draw.rect(self.screen, HIGHLIGHT_COLOR, (x, y, cell_size, cell_size))
                    elif row == self.current_row and not self.solution_just_found and self.current_row >= 0:
                        highlight_surface = pygame.Surface((cell_size, cell_size), pygame.SRCALPHA)
                        
                        # CẬP NHẬT LOGIC TÔ MÀU
                        # Tô đỏ nếu không an toàn HOẶC đã thử và thất bại
                        is_tried = self.tried_positions[row][col]
                        if not self.is_safe(row, col) or is_tried:
                            final_color = CONFLICT_COLOR
                        else:
                            final_color = SAFE_COLOR
                            
                        highlight_surface.fill(final_color + (80,))
                        self.screen.blit(highlight_surface, (x, y))

        for i in range(self.n):
            text = self.font_small.render(str(i), True, TEXT_COLOR)
            self.screen.blit(text, (BOARD_OFFSET_X + i * cell_size + cell_size // 2 - 5, BOARD_OFFSET_Y - 25))
            self.screen.blit(text, (BOARD_OFFSET_X - 25, BOARD_OFFSET_Y + i * cell_size + cell_size // 2 - 10))
        pygame.draw.rect(self.screen, BLACK, (BOARD_OFFSET_X, BOARD_OFFSET_Y, BOARD_SIZE, BOARD_SIZE), 2)

    def draw_arrays_info(self):
        # ... (Hàm này không thay đổi)
        start_x, start_y = BOARD_OFFSET_X, ARRAY_DISPLAY_Y
        next_y = self.draw_array_visualization(self.solution, "Solution:", start_x, start_y)
        next_y = self.draw_array_visualization(self.cols_used, "Cột đã dùng:", start_x, next_y + 5)
        next_y = self.draw_array_visualization(self.main_diag_used, f"Đường chéo chính (ID: r-c+{self.n-1}):", start_x, next_y + 5)
        self.draw_array_visualization(self.anti_diag_used, "Đường chéo phụ (ID: r+c):", start_x, next_y + 5)

    def draw_array_visualization(self, array, title, start_x, start_y):
        cell_size = self.array_cell_size
        title_surface = self.font_medium.render(title, True, TEXT_COLOR)
        self.screen.blit(title_surface, (start_x, start_y))
        array_start_y = start_y + 30
        for i, value in enumerate(array):
            x = start_x + i * (cell_size + 2)
            if isinstance(value, bool): color = ARRAY_TRUE_COLOR if value else ARRAY_FALSE_COLOR
            elif value == -1: color = ARRAY_FALSE_COLOR
            else: color = SOLUTION_COLOR
            # ô mảng
            pygame.draw.rect(self.screen, color, (x, array_start_y, cell_size, cell_size))
            pygame.draw.rect(self.screen, BLACK, (x, array_start_y, cell_size, cell_size), 1)
            text_val = "T" if value is True else "F" if value is False else str(value) if value != -1 else ""
            if text_val:
                text_surface = self.font_small.render(text_val, True, BLACK)
                self.screen.blit(text_surface, text_surface.get_rect(center=(x + cell_size // 2, array_start_y + cell_size // 2)))
            # *** Thêm chỉ số ở dưới ô ***
            index_surface = self.font_small.render(str(i), True, TEXT_COLOR)
            index_rect = index_surface.get_rect(center=(x + cell_size // 2, array_start_y + cell_size + 10))
            self.screen.blit(index_surface, index_rect)

        return array_start_y + cell_size + 25  # tăng thêm khoảng cách cho index


    def draw_explanation_panel(self):
        # ... (Hàm này không thay đổi)
        panel_x, panel_y = RIGHT_PANEL_X, 430
        panel_width, panel_height = WINDOW_WIDTH - RIGHT_PANEL_X - 30, 200
        pygame.draw.rect(self.screen, PANEL_BG_COLOR, (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(self.screen, BLACK, (panel_x, panel_y, panel_width, panel_height), 2)
        action_surface = self.font_medium.render(self.current_action, True, (150, 0, 0))
        self.screen.blit(action_surface, (panel_x + 10, panel_y + 10))
        y_offset = 50
        for line in self.step_explanation.strip().split('\n'):
            if line.strip():
                text_surface = self.font_small.render(line.strip(), True, TEXT_COLOR)
                self.screen.blit(text_surface, (panel_x + 10, panel_y + y_offset))
                y_offset += 22

    def draw_buttons(self):
        # ... (Hàm này không thay đổi)
        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            color = BUTTON_HOVER_COLOR if button["rect"].collidepoint(mouse_pos) else BUTTON_COLOR
            pygame.draw.rect(self.screen, color, button["rect"], border_radius=5)
            pygame.draw.rect(self.screen, BLACK, button["rect"], 2, border_radius=5)
            text_surface = self.font_small.render(button["text"], True, WHITE)
            self.screen.blit(text_surface, text_surface.get_rect(center=button["rect"].center))

    def draw_status_info(self):
        # ... (Hàm này không thay đổi)
        info_x, info_y = RIGHT_PANEL_X, 310
        info_lines = [
            f"Hàng hiện tại: {self.current_row if self.current_row >= 0 else 'N/A'}",
            f"Cột đang thử: {self.current_col if self.current_row < self.n else 'N/A'}",
            f"Số nghiệm tìm được: {len(self.solutions_found)}",
            f"Tốc độ: {self.speed:.1f} bước/giây"
        ]
        for i, line in enumerate(info_lines):
            text_surface = self.font_small.render(line, True, TEXT_COLOR)
            self.screen.blit(text_surface, (info_x, info_y + i * 25))

    def handle_button_click(self, pos: Tuple[int, int]):
        # ... (Hàm này không thay đổi)
        for button in self.buttons:
            if button["rect"].collidepoint(pos):
                action = button["action"]
                if action == "toggle_run": self.is_running = not self.is_running
                elif action == "step_forward" and not self.is_running: self.solve_step()
                elif action == "reset": self.reset()
                elif action == "speed_down": self.speed = max(0.2, self.speed / 1.5)
                elif action == "speed_up": self.speed = min(10.0, self.speed * 1.5)

    def reset(self):
        self.solution = [-1] * self.n
        self.cols_used = [False] * self.n
        self.main_diag_used = [False] * (2 * self.n - 1)
        self.anti_diag_used = [False] * (2 * self.n - 1)
        # RESET LẠI MẢNG GHI NHỚ
        self.tried_positions = [[False for _ in range(self.n)] for _ in range(self.n)]
        
        self.current_row, self.current_col, self.solutions_found = 0, 0, []
        self.is_running, self.backtracking = False, False
        self.highlight_pos = None
        self.solution_just_found = False
        self.safe_pos_found = None
        self.step_explanation = "Đã reset! Nhấn Start hoặc 'Bước tiếp' để bắt đầu."
        self.current_action = "SẴN SÀNG"

    def run(self):
        # ... (Hàm này không thay đổi)
        clock, running = pygame.time.Clock(), True
        while running:
            current_time = time.time()
            for event in pygame.event.get():
                if event.type == pygame.QUIT: running = False
                elif event.type == pygame.MOUSEBUTTONDOWN: self.handle_button_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE: self.is_running = not self.is_running
                    elif event.key == pygame.K_RIGHT and not self.is_running: self.solve_step()
                    elif event.key == pygame.K_r: self.reset()
            if self.is_running and current_time - self.last_step_time > 1.0 / self.speed:
                self.solve_step()
                self.last_step_time = current_time
            self.screen.fill(WHITE)
            title = self.font_large.render(f"N-Queens ({self.n}×{self.n}) - Thuật toán Backtracking", True, TEXT_COLOR)
            self.screen.blit(title, (BOARD_OFFSET_X, 30))
            self.draw_board()
            self.draw_buttons()
            self.draw_status_info()
            self.draw_explanation_panel()
            self.draw_arrays_info()
            legend_y, x_offset = WINDOW_HEIGHT - 30, BOARD_OFFSET_X
            legend_items = [("Đang kiểm tra", ARRAY_CHANGED_COLOR), ("True/Đã dùng", ARRAY_TRUE_COLOR), ("False/Trống", ARRAY_FALSE_COLOR), ("Vị trí an toàn", SOLUTION_COLOR)]
            for text, color in legend_items:
                pygame.draw.rect(self.screen, color, (x_offset + 800, legend_y, 15, 15))
                text_surface = self.font_small.render(text, True, TEXT_COLOR)
                self.screen.blit(text_surface, (x_offset + 820, legend_y - 2))
                x_offset += text_surface.get_width() + 40
            pygame.display.flip()
            clock.tick(60)
        pygame.quit()
        sys.exit()

def main():
    # ... (Hàm này không thay đổi)
    print("🎓 N-Queens Algorithm Visualizer - Educational Version")
    while True:
        try:
            n_input = input("Chọn kích thước bàn cờ N (khuyến nghị 4-12, mặc định 8): ")
            if not n_input: n = 8; break
            n = int(n_input)
            if 1 <= n <= 16:
                if n > 12: print(" Giá trị lớn có thể chậm và khó quan sát!")
                break
            else: print("Vui lòng nhập số từ 1 đến 16.")
        except ValueError: print("Đầu vào không hợp lệ. Vui lòng nhập một số nguyên.")
    print(f"🚀 Khởi tạo bài toán {n}-Queens...")
    visualizer = NQueensVisualizer(n)
    visualizer.run()

if __name__ == "__main__":
    main()