# Bài toán 1-Center ngược trên cây có trọng số và ứng dụng

**Đồ án 1 — Ngành Khoa học Dữ liệu**  
**Trường Đại học Kỹ thuật - Công nghệ Cần Thơ (CTUT)**  
**Sinh viên thực hiện:** Võ Thị Mộng Quỳnh - KHDL2411047  
**Năm thực hiện:** 2026

---

## 1. Giới thiệu dự án

Dự án hiện thực hóa giải thuật tổ hợp chính xác có độ phức tạp thời gian $O(n^2)$ cho **Bài toán 1-Center ngược trên cây có trọng số dưới hàm chi phí tuyến tính đồng nhất (RCTU)** theo công trình của Nguyễn Trung Kiên (2015), kết hợp minh họa bài toán tối ưu hóa tổ hợp ngược cực đại thứ $k$ (Huỳnh Đức Quốc và cộng sự, 2018) và triển khai quy trình Khoa học Dữ liệu khép kín ứng dụng vào bài toán **tối ưu hóa độ trễ truyền tải trong hệ thống mạng máy chủ phân tán toàn cầu**.

### Các kết quả chính
- **Kiểm chứng giải tích (Chương 3):** Chế độ số học hữu tỷ chính xác (`Fraction`) khớp $100\%$ với lời giải tính tay trên Ví dụ 3.2 ($7$ đỉnh, $6$ cạnh, $B = 8$, $D_{\max}^* = \frac{216}{11} \approx 19{,}6364$) qua đủ $5$ vòng lặp và vượt qua kiểm định tự động $3$ tầng (`assert`).
- **Kiểm chứng độ phức tạp $O(n^2)$ (Chương 3):** Thực nghiệm trên $90$ cây ngẫu nhiên ($n \in [100, 3000]$) xác nhận số vòng lặp tăng tuyến tính $O(n)$ ($R^2 = 0{,}9996$) và thời gian thực thi tăng bậc hai $O(n^2)$ ($R^2 = 0{,}9975$), giải cây $3.000$ đỉnh trong trung bình $\approx 0{,}810$ giây.
- **Ứng dụng mạng máy chủ toàn cầu (Chương 4):** Trên cây khung MST trích xuất từ dữ liệu đo ping 24 giờ của WonderProxy và dân số đô thị Kaggle ($246$ cụm máy chủ, $245$ tuyến cáp, tâm $v^*$ tại Copenhagen), thuật toán giải tối ưu toàn cục trong $3\text{--}4$ ms, vượt trội các chiến lược đối chứng từ $14{,}03\%$ đến $57{,}25\%$, và xác định chính xác ngưỡng bão hòa vật lý $B_{\text{sat}} = 248{,}20$ ms ($10{,}84\%$ tổng tiềm năng cắt giảm, tiết kiệm $89{,}16\%$ vốn đầu tư).

---

## 2. Cấu trúc thư mục

```text
reverse-1-center-tree/
├── data/
│   ├── raw/                                # Dữ liệu thô đầu vào (tải từ nguồn bên dưới)
│   │   ├── servers-2020-07-19.csv
│   │   ├── pings-2020-07-19-2020-07-20.csv
│   │   └── worldcities.csv
│   └── processed/                          # Dữ liệu cây sạch sinh từ notebook 03
│       ├── ch4_tree_nodes.csv
│       └── ch4_tree_edges.csv
├── notebooks/
│   ├── 01_ch3_verify_example4.ipynb        # Kiểm chứng Ví dụ 3.2 bằng số hữu tỷ Fraction
│   ├── 02_ch3_benchmark_on2.ipynb          # Đo hiệu năng và hồi quy độ phức tạp O(n^2)
│   ├── 03_ch4_data_cleaning.ipynb          # Tiền xử lý dữ liệu, lọc Haversine, trích xuất MST
│   └── 04_ch4_optimization_eval.ipynb      # Tối ưu hóa, đối chứng baselines & phân tích độ nhạy
├── outputs/
│   ├── figures/                            # Biểu đồ 300 DPI xuất cho báo cáo LaTeX
│   └── tables/                             # Bảng số liệu CSV & CSV chuẩn LaTeX
├── src/
│   ├── solver.py                           # Module lõi: WeightedTree & Reverse1CenterSolver O(n^2)
│   └── baselines.py                        # 3 chiến lược phân bổ đối chứng (Chương 4)
├── ch2_plot_breakpoints.py                 # Script vẽ minh họa hàm x^t(e) và g(t) (Chương 2)
├── requirements.txt                        # Danh sách thư viện Python cần thiết
└── README.md
```

---

## 3. Cài đặt môi trường

Yêu cầu **Python $\ge 3.9$** (khuyến nghị chạy trong môi trường ảo `venv` hoặc `conda`):

```bash
# Tạo và kích hoạt môi trường ảo (tùy chọn)
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# Cài đặt các thư viện phụ thuộc
pip install -r requirements.txt
```

---

## 4. Nguồn dữ liệu thực nghiệm (Chương 4)

Trước khi chạy các notebook Chương 4, tải và đặt 3 tệp dữ liệu gốc vào thư mục `data/raw/`:

1. **WonderProxy Global Ping Dataset (July 19–20, 2020):** `servers-2020-07-19.csv` và `pings-2020-07-19-2020-07-20.csv` (hỗ trợ tự động nhận diện nén Gzip).  
   Nguồn: https://wonderproxy.com/blog/a-day-in-the-life-of-the-internet/
2. **SimpleMaps World Cities Database (Kaggle):** `worldcities.csv`.  
   Nguồn: https://www.kaggle.com/datasets/juanmah/world-cities

---

## 5. Hướng dẫn chạy thực nghiệm

1. **Minh họa điểm gãy Chương 2:**
   ```bash
   python ch2_kth_max_breakpoints.py
   ```
2. **Kiểm chứng và đo độ phức tạp thuật toán Chương 3:**  
   Mở Jupyter Notebook / VS Code và chạy lần lượt:
   - `notebooks/01_ch3_verify_example4.ipynb`
   - `notebooks/02_ch3_benchmark_on2.ipynb`
3. **Tiền xử lý dữ liệu và tối ưu hóa mạng phân tán Chương 4:**  
   Chạy lần lượt:
   - `notebooks/03_ch4_data_cleaning.ipynb` (sinh `data/processed/ch4_tree_*.csv`, Bảng 4.1 và Hình 4.1)
   - `notebooks/04_ch4_optimization_eval.ipynb` (sinh Bảng 4.2, Bảng 4.3 và Hình 4.2–4.4)

Toàn bộ bảng biểu và hình ảnh đầu ra sẽ được lưu tự động trong `outputs/tables/` và `outputs/figures/`.

---

## 6. Tài liệu tham khảo chính

1. S. Nickel, *Discrete and Network Location Theory*, Lecture Notes (SS 98), Universität Kaiserslautern, 2000.
2. D. Q. Huynh, T. K. Nguyen, T. C. T. Trinh, H. H. Ly, and N. T. Vo, "Inverse version of the $k$th maximization combinatorial optimization problem," *Can Tho University Journal of Science*, vol. 54, no. 5, pp. 72–76, 2018.
3. K. T. Nguyen, "Reverse 1-center problem on weighted trees," *Optimization: A Journal of Mathematical Programming and Operations Research*, 2015.