# N-Queens Visualizer - Trực quan hóa thuật toán Backtracking

Đây là một ứng dụng Python sử dụng thư viện Pygame để trực quan hóa cách giải bài toán N-Queens (N quân hậu) bằng thuật toán quay lui (backtracking). Chương trình cho phép người dùng theo dõi từng bước đi của thuật toán, từ việc đặt thử một quân hậu, kiểm tra xung đột, cho đến khi tìm ra một nghiệm hoàn chỉnh và quay lui để tìm nghiệm khác.

## Tính năng nổi bật

-   **Trực quan hóa bàn cờ:** Hiển thị bàn cờ, vị trí các quân hậu, và các ô đang được kiểm tra.
-   **Điều khiển từng bước:** Cho phép chạy tự động, tạm dừng, hoặc thực hiện từng bước của thuật toán.
-   **Điều chỉnh tốc độ:** Tăng/giảm tốc độ thực thi của thuật toán để tiện theo dõi.
-   **Giải thích chi tiết:** Một bảng thông báo giải thích hành động hiện tại của thuật toán (đặt hậu, kiểm tra, quay lui, tìm thấy nghiệm).
-   **Hiển thị trạng thái:** Trực quan hóa các mảng boolean dùng để kiểm soát các cột và đường chéo đã bị chiếm.

## Yêu cầu

-   Python 3.x
-   Thư viện Pygame

## Hướng dẫn cài đặt và chạy

1.  **Clone repository này về máy:**
    ```bash
    git clone [https://github.com/your-username/n-queens-visualizer.git](https://github.com/your-username/n-queens-visualizer.git)
    ```
    *(Nhớ thay `your-username/n-queens-visualizer` bằng thông tin của bạn)*

2.  **Di chuyển vào thư mục dự án:**
    ```bash
    cd n-queens-visualizer
    ```

3.  **Cài đặt thư viện Pygame:**
    ```bash
    pip install pygame
    ```

4.  **Chạy ứng dụng:**
    ```bash
    python nqueens_visualizer.py
    ```
    Chương trình sẽ yêu cầu bạn nhập kích thước `N` của bàn cờ trong terminal trước khi cửa sổ ứng dụng hiện lên.

## Cấu trúc thư mục

Để chương trình chạy đúng, hãy đảm bảo các file sau nằm trong cùng một thư mục:

-   `nqueens_visualizer.py`: File mã nguồn chính của chương trình.
-   `queens.png`: Hình ảnh quân hậu.
-   `NotoSans-Regular.ttf`: Font chữ để hiển thị tiếng Việt chính xác.
