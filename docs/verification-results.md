# Kết quả xác minh

| Hạng mục | Quan sát | Kết quả |
|---|---|---|
| Baseline không MDC | Header `91944a6a-248f-416c-8ad9-9f7cbafad7ab`; bốn dòng có tiền tố `[]` | PASS |
| Request thành công | HTTP 200, bốn event cùng UUID | PASS |
| Request khác | UUID khác | PASS |
| Request lỗi | HTTP 500 có kiểm soát, UUID `ac665631-8531-438c-8efa-00eecb7a3480`, JSON ERROR có stack_trace | PASS |
| Concurrent | 16 request, 8 worker, chồng lấp; 16 UUID khác nhau | PASS |
| Console và JSON | Đối chiếu từng marker với header UUID và metadata | PASS |
| Cleanup MDC | 4 test, không lỗi, gồm exception và cùng thread | PASS |
| Maven | 5 test tổng cộng, build thành công | PASS |
| Ảnh | 11 ảnh bắt buộc và 1 ảnh JSON; SHA-256 trong `evidence/screenshot-sha256.txt` | PASS |

Các ảnh được chụp từ Kitty thật trên màn hình Xvfb biệt lập, hiển thị source hoặc bằng chứng đã ghi; không ghi màn hình các ứng dụng khác. Ứng dụng kiểm thử đã dừng sau mỗi lần chạy.
