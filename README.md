# ĐỒ ÁN TÌM ĐƯỜNG ĐỘNG — D* Lite và LPA*

**Nhóm 1:** Nguyễn Trọng Bính – Tăng Thế Ngọc Song  
**Giảng viên:** Nguyễn Thị Lương  
**Python 3.12 · VS Code · Pygame**

Nghiên cứu, cài đặt và đánh giá hiệu năng thuật toán D* Lite và Lifelong Planning A* trong bài toán tìm đường động trên bản đồ dạng lưới.

## 1. Chạy ngay trên Windows

1. Giải nén ZIP vào **thư mục mới** (không ghi đè project cũ đang có .venv và Git).
2. Mở thư mục Dynamic_Path_Planning vừa giải nén bằng VS Code: File > Open Folder.
3. Cách nhanh nhất: chạy đúp `INSTALL_AND_RUN.bat`. File này tạo .venv riêng, cài các thư viện cần thiết và mở giao diện. Cần Python đã cài và Internet nếu thư viện chưa có.
4. Những lần sau chạy đúp `START_DEMO.bat`. Chạy đúp `RUN_BENCHMARK.bat` để làm thực nghiệm nhanh.

Hoặc thao tác trong terminal VS Code (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Không cần kích hoạt .venv hay thay ExecutionPolicy. Nếu `py` không có, thay lệnh đầu bằng `python -m venv .venv`. Nếu muốn dùng môi trường Python đã cài trong project cũ, chạy Python bằng đường dẫn đầy đủ đến .venv cũ **từ thư mục mới**, không phải sao chép .venv. Có thể lựa chọn Python: Select Interpreter trong VS Code, chọn .venv mới. Không đóng gói Python hay thư viện nhị phân vào ZIP.

## 2. Hướng dẫn mô phỏng nhanh

Mặc định mở D* Lite trên lưới **3 hàng × 5 cột**, chế độ V5 tự tạo ví dụ vật cản. Tọa độ (x,y), y hướng lên. Không đi chéo. Chi phí cạnh đi được = 1, cạnh nối vật cản = ∞.

```
y=2  F  H  I  J  P
y=1  S  A  B  C  G
y=0  K  L  M  N  O
x    0  1  2  3  4
```

- **Bước ▶** hoặc phím Space/mũi tên phải: thực hiện đúng một lần pop trong ComputeShortestPath, hoặc một sự kiện di chuyển/vật cản nếu đã dừng tính.
- **Tự chạy** hoặc Enter: chạy liên tục; nhấn lại để dừng.
- **D* Lite / LPA***: chọn thuật toán độc lập.
- **V5 Bật/Tắt**: bật kịch bản C tự động (chỉ lưới 3×5), tắt để thử tùy ý.
- **Chuột trái**: thêm/gỡ vật cản ở ô (không được chặn S, G hoặc robot).
- **Chuột phải**: chọn một ô xem phép tính; cuộn ở bảng phải để đọc toàn bộ UpdateVertex.
- **Lưới**: chuyển 3×5 → 20×20 → 50×50 → 100×100. Không chọn V5 cho lưới lớn.
- **Đặt lại** (R): làm lại. **Tốc độ**: đổi tốc độ tự chạy. Esc: đóng.
- Màu xanh dương: vừa pop; cam: rhs đổi; vàng: trong U; xanh lá: nhất quán hữu hạn; đỏ: vật cản; xám: chưa biết. Viền tím: robot; viền xanh sáng: đường tối ưu (chỉ sau khi thuật toán dừng).
- Mỗi ô nhỏ có g, rhs, m, Manhattan h, Key tính lại. Bảng Queue hiển thị Key **lưu**, có thể khác Key tính lại. Bảng giải thích có phép cộng từng hàng xóm, min, điều kiện đưa/loại U và điều kiện dừng. Với lưới lớn dùng chuột phải để xem một ô.
- Pop và mở rộng khác nhau: pop có thể chỉ cập nhật Key cũ và đưa lại U, không mở rộng.

### Kịch bản D* Lite theo V5

1. Khởi tạo rhs(G)=0, g tất cả = ∞, km=0.
2. Nhấn Bước 5 lần: G, C, B, A, S. g(S)=rhs(S)=4.
3. Bước tiếp theo robot đi S→A, rồi A→B. Robot chưa vào C.
4. Bước tiếp: phát hiện C, km = 0 + h(S,B) = 2; cập nhật rhs(C) và các đỉnh liên quan. Giao diện thực hiện phát hiện, cập nhật km và UpdateVertex trong **một sự kiện**, thay vì tách ra ba slide V5. F có Key tính lại [10,5] nhưng Key lưu cũ [6,5]; P có [6,1].
5. 10 vòng sửa: C, B, O, P, J, N, A, I, M, B. Tại B, g(B)=rhs(B)=4; đường còn lại B→I→J→P→G (4 cạnh).
6. Nhấn Bước tiếp để robot đi vòng đến G. Tổng hành trình S→A→B→I→J→P→G = 6 cạnh. Không cần LPA* để robot chạy.

### Kịch bản LPA* theo V5

1. Chọn LPA*, rhs(S)=0, không có km. S cố định.
2. 5 vòng: S, A, B, C, G. g(G)=rhs(G)=4.
3. Nhấn Bước tiếp: C trở thành vật cản (S vẫn cố định).
4. 13 vòng: C, G, F, K, H, L, I, M, J, N, O, P, G.
5. Đường mới S→F→H→I→J→P→G = 6 cạnh. Hai đường vòng có thể cùng chi phí; quy tắc trích xuất ưu tiên y lớn hơn, sau đó x nhỏ hơn. LPA* ở chế độ học không di chuyển robot.

**Không kết luận tốc độ hai thuật toán chỉ từ 10 và 13 vòng trên:** hai bài sửa có vị trí xuất phát khác nhau. Benchmark fixed bên dưới mới dùng chung hai đầu mút; moving kiểm tra theo chính sách robot khác.

## 3. Cấu trúc mã nguồn (nên mở theo thứ tự)

| File | Nhiệm vụ |
|---|---|
| main.py | Điểm bắt đầu, mở giao diện |
| core/grid.py | Lưới, hàng xóm, chi phí, BFS kiểm chứng (không dùng để tính đường trong hai thuật toán) |
| core/heuristic.py | Manhattan |
| core/priority_queue.py | Heap, Key so sánh từ điển, bỏ mục hết hạn |
| algorithms/base.py | g/rhs, Key, UpdateVertex, ComputeShortestPath và step dùng chung |
| algorithms/dstar_lite.py | Hướng tìm ngược, cập nhật start; kế thừa km từ base |
| algorithms/lpa_star.py | Hướng tìm xuôi, S cố định |
| simulation/robot.py | Sự kiện, bước robot, kịch bản V5 |
| simulation/visualizer.py | Vẽ và đọc trạng thái thật từ thuật toán |
| experiments/generate_data.py | Tạo dữ liệu có seed |
| experiments/benchmark.py | Ghép cặp kịch bản, đo thời gian, kiểm chứng BFS |
| experiments/statistics.py | Tổng hợp CSV, Wilcoxon, biểu đồ |
| run_all.py | Điều phối thực nghiệm |
| tests/test_algorithms.py | Kiểm thử tự động |
| data/ | Dành cho dữ liệu nhập ngoài sau này |
| results/ | Kết quả mỗi lần thực nghiệm, theo timestamp |
| docs/ | Ảnh giao diện và dữ liệu chạy thử có thật |

## 4. Giải thích lõi thuật toán

D* Lite: rhs(G)=0. Với u khác G, rhs(u)=min[c(u,v)+g(v)] theo các đỉnh kế tiếp v. h(u)=Manhattan(start_robot,u); Key=[min(g,rhs)+h+km,min(g,rhs)]. Khi phát hiện thay đổi cạnh, km tăng bằng h(start_lần_cập_nhật_trước,start_hiện_tại). So sánh Key lưu với Key mới trước khi xử lý.

LPA*: rhs(S)=0. Với u khác S, rhs(u)=min[g(v)+c(v,u)] theo đỉnh tiền nhiệm. h(u)=Manhattan(u,G); Key=[min(g,rhs)+h,min(g,rhs)]. Không có km; dùng cùng cấu trúc heap. Vì đồ thị lưới hai chiều đối xứng, cùng hàm neighbors/cost dùng được cho hai hướng.

UpdateVertex: tính rhs, loại mục cũ khỏi U và đưa lại nếu g≠rhs.  
ComputeShortestPath: lặp nếu TopKey(U)<Key(target) **hoặc** g(target)≠rhs(target). target = robot đối với D* Lite, G đối với LPA*. Nếu g>rhs, g←rhs và cập nhật hàng xóm. Nếu g<rhs, g←∞, cập nhật chính u và các hàng xóm. D* Lite xử lý thêm nhánh Key lưu < Key mới. Khi dừng, g(target)=∞ nghĩa là không có đường (không có nghĩa tìm thành công); U không nhất thiết rỗng. Không reset toàn bộ khi đổi vật cản trong thử nghiệm fixed.

## 5. Thực nghiệm và kiểm định

Trong VS Code, mở terminal tại thư mục project (dùng Python của .venv):

```powershell
.\.venv\Scripts\python.exe run_all.py --quick
.\.venv\Scripts\python.exe run_all.py --full --mode fixed
.\.venv\Scripts\python.exe run_all.py --full --mode moving
```

Quick mặc định 6 kịch bản (20×20, mật độ 10% hoặc 30%, 5 sự kiện, 3 seed), mỗi kịch bản 2 thuật toán × 2 chế độ = 24 lần chạy. Full: 3 kích thước 20/50/100, 3 mật độ 10/20/30%, 3 số sự kiện 5/10/20, 30 seed = 810 cặp / chế độ (1.620 lượt); --mode both cho 3.240 lượt. Có thể mất nhiều phút tùy máy. Chọn `--seeds 5` để thử quy mô trung gian, `--output my_run` để dùng thư mục mới khác. Từng dòng thô lưu ngay vào raw_progress.csv; config status=running nếu dừng giữa chừng.

- **fixed (so sánh lõi):** cùng S/G cố định; cùng bản đồ và chuỗi thêm/gỡ ô; phát hiện tất cả thay đổi ngay. D* Lite và LPA* đều cập nhật tăng dần, không reset.
- **moving (mô phỏng hành trình):** biết bản đồ ban đầu; cùng lịch sự kiện theo tick; cảm biến chỉ phát hiện ô kề robot. Nếu sự kiện chặn chính robot, bỏ qua sự kiện đó; robot có thể gặp tập sự kiện khác do đường đi khác, hoặc tới G sớm nên không nhận hết sự kiện. D* Lite sử dụng km và dữ liệu cũ; LPA* nguyên bản giữ gốc cố định, do đó khi robot đã di chuyển và nhận thay đổi, khởi tạo lại tại vị trí robot rồi tính đường; nếu chưa di chuyển thì sửa tăng dần. Đây là chính sách so sánh mô phỏng, **không phải LPA* hỗ trợ gốc động nguyên bản**. Khi không có đường robot chờ các tick sự kiện tương lai, rồi kết thúc nếu vẫn không đi được. Giới hạn tick chống vòng lặp.
- Mỗi trường hợp ghép cặp theo seed, size, density, events, mode; luân phiên thứ tự chạy hai thuật toán. Dữ liệu đầu vào lưu scenarios.jsonl. Bản đồ ngẫu nhiên có thể mất kết nối (giữ cả thất bại, không loại tùy ý).
- Thời gian (ms) = khởi tạo hoặc cập nhật cạnh + ComputeShortestPath + trích xuất đường, không tính sinh input, BFS kiểm chứng, GUI, robot di chuyển hoặc vẽ biểu đồ. Dùng perf_counter_ns. Mỗi đường được so với BFS độc lập trong bản đồ biết được. Không lấy thời gian BFS vào kết quả.
- initial_ms, total_planning_ms, total_replan_ms, mean_replan_ms (trống nếu không có replan), pops, expanded, rekeys, updates, replan_pops, lpa_resets, success, path_cost. fixed: path_cost đường cuối, success có đường sau sự kiện cuối. moving: path_cost số bước thực tế đến G nếu thành công, moves giữ cả bước khi thất bại. Không so sánh path_cost thất bại như 0.
- wilcoxon.csv: Wilcoxon signed-rank hai phía, ghép đúng seed trong từng tổ hợp, xét các cặp có đủ hai giá trị. W, p_value, median paired difference (D* Lite − LPA*), n_pairs, n_nonzero. Nếu mọi chênh lệch bằng 0 hoặc không có cặp đầy đủ, để trống W,p; quick chỉ để kiểm tra pipeline, mẫu quá nhỏ để kết luận. p-value thô, chưa điều chỉnh đa kiểm định; nếu phân tích nhiều nhóm thực hiện Holm hoặc chọn giả thuyết chính trước. Không diễn giải p-value là độ lớn hiệu ứng.
- summary.csv: số run, tỷ lệ thành công, median thời gian/số pop/chi phí. comparison_fixed.png và comparison_moving.png: biểu đồ tổng hợp theo size; không gộp hai chế độ. Kiểm tra config.json để biết môi trường, thông số và status=complete.
- docs/sample_results chứa kết quả **chạy thử thật trên môi trường Linux/Python 3.12**, KHÔNG phải số liệu chính thức máy của bro. Chạy full trên máy Windows rồi dùng số liệu mới trong báo cáo. Không lấy quick để khẳng định thuật toán luôn nhanh hơn.

## 6. Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Hoặc `python -m pytest -q` (nếu đã cài pytest). Kiểm tra thứ tự vòng V5, đường đi, km, hàng đợi, thêm/gỡ vật cản, mất đường/khôi phục, nhiều lưới ngẫu nhiên với BFS làm tham chiếu, benchmark. Kiểm tra GUI đã được thực hiện trên SDL dummy của Linux; Windows chưa thử trực tiếp, nhưng sử dụng Pygame và Python đa nền tảng.

## 7. Tài liệu gốc của thuật toán

[1] S. Koenig and M. Likhachev, "D* Lite," Proc. AAAI, 2002, pp. 476–483.  
[2] S. Koenig, M. Likhachev, and D. Furcy, "Lifelong Planning A*," Artificial Intelligence, vol. 155, nos. 1–2, pp. 93–146, 2004. doi: 10.1016/j.artint.2003.12.001.

Bản cài đặt phục vụ học tập và nghiên cứu trên lưới đơn vị 4 hướng; không tuyên bố mô phỏng động lực học, điều khiển hoặc an toàn robot vật lý.
