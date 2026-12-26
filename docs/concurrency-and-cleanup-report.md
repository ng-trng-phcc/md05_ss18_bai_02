# Đồng thời và cleanup

Script gửi 16 HTTP request với 8 worker, gồm 12 thành công và 4 lỗi có kiểm soát; khoảng thời gian client chồng lấp và log thực tế xen kẽ nhiều servlet thread. Mỗi request có UUID riêng; script đối chiếu header, marker probe, các event controller/service, tiền tố console và trường JSON. Không quan sát thấy lẫn context trong workload hữu hạn này. Tổng cộng 20 UUID phân biệt bao gồm bốn request tuần tự. Kết quả chi tiết nằm trong `evidence/concurrent-request-results.json`.

Bốn test `RequestIdFilterTest` xác nhận context hiện diện trong chuỗi đồng bộ, giữ nguyên tại downstream, bị xóa sau hoàn thành bình thường và sau exception, khôi phục giá trị cũ khi exception và không xóa key khác. Test hai request tuần tự gọi trực tiếp filter trên **cùng thread** và kiểm tra cleanup giữa hai lần; không giả định hai HTTP request tuần tự luôn được container giao cho cùng thread. Test suite có thêm bài test controller kế thừa.
