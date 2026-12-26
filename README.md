# Session 18 — Bài 02: Tương quan request với MDC

Bài lab kế thừa SS18 bài 01 commit `71c85b4750de79355a0b7be6d74294c874be5704`, sử dụng Java 21, Spring Boot 3.5.16, SLF4J/Logback và LogstashEncoder 8.1. Mỗi request đồng bộ nhận UUID do server sinh; `RequestIdFilter` đặt `MDC.put("requestId", requestId)` trước filter chain, trả `X-Request-ID` và dọn hoặc khôi phục key trong `finally`. Nó không tin tưởng header do client gửi. Ví dụ cũ tạo UUID nhưng thiếu MDC và thiếu khai báo checked exception; baseline tương đương đã được thực thi riêng.

Console dùng `%X{requestId}` để thêm UUID đầu mỗi event. JSON rolling file vẫn có MDC, `app_name`, `env` và stack trace. `seq-one` HTTP 200 dùng `7b94db51-c439-4289-a88e-e6e2d5a33d01` trong header và bốn event; request lỗi HTTP 500 có kiểm soát dùng `ac665631-8531-438c-8efa-00eecb7a3480` trong ba event, gồm ERROR. 16 request đồng thời qua 8 worker có 16 UUID riêng; bốn test kiểm tra cleanup, exception, context cũ, key không liên quan và hai request trên cùng thread. Xem [kết quả](docs/verification-results.md).

```bash
mvn clean package
scripts/verify-mdc-requests.sh
java -jar target/logging-profile-demo.jar --spring.profiles.active=prod
curl -i 'http://127.0.0.1:18182/api/transactions/verify?case=success&probeId=manual-one'
```

Hai cổng mặc định 18182 và 19182 chỉ lắng nghe loopback; script tự chọn cổng rảnh và dừng process riêng. Giá trị `case=failure` tạo lỗi giả lập, không có giao dịch thực. `mdc-baseline` là profile chỉ dành cho tái hiện lỗi. Lọc local với `grep -F <UUID> docs/evidence/runtime-console.log` hoặc `jq -c --arg id <UUID> 'select(.requestId == $id)' docs/evidence/runtime-json.log`. Ví dụ Kibana trong báo cáo chỉ minh họa, không thực thi.

MDC gắn thread hiện tại; không tự bảo đảm lan sang executor, CompletableFuture, @Async, reactive, async/error dispatch. Cần truyền và dọn context riêng cho các trường hợp đó. Đây là correlation ID, không xác định người dùng hay cung cấp distributed tracing. Với exception nhiều dòng, chỉ event đầu có tiền tố UUID; các dòng stack trace là tiếp nối.

![MDC filter](homework/session_18/exercise_02/03_corrected_mdc_request_id_filter.png)
![Kết quả đồng thời](homework/session_18/exercise_02/08_concurrent_request_id_isolation.png)

[Tài liệu nghiên cứu](docs/research-notes.md) · [Kiến trúc MDC](docs/mdc-architecture.md) · [Tương quan request](docs/request-correlation-report.md) · [Đồng thời và cleanup](docs/concurrency-and-cleanup-report.md) · [Bằng chứng](docs/evidence/)
