# Kiến trúc MDC

Ví dụ gốc trong `docs/legacy/RequestIdFilter.java` tạo UUID nhưng không đặt vào MDC, và thiếu khai báo checked exceptions cho `filterChain.doFilter`; đây là hai vấn đề riêng. Profile `mdc-baseline` dùng bản tương đương biên dịch được, chỉ để tái hiện lỗi, không kích hoạt trong prod thông thường.

`RequestIdFilter` tạo UUID phía server, lưu giá trị `requestId` cũ, gọi `MDC.put` trước chuỗi xử lý và đặt header `X-Request-ID`. `finally` xóa key nếu trước đó không có, hoặc khôi phục giá trị trước đó; không xóa các key MDC khác. Không tin tưởng request ID do client gửi. Controller và service ghi log đồng bộ cùng thread.

Console dùng `[%X{requestId}]`; log startup không thuộc request có `[]`. Mỗi event bắt đầu bằng UUID, còn các dòng tiếp theo của stack trace đa dòng là phần tiếp nối event, không có tiền tố riêng. FILE vẫn là RollingFileAppender với LogstashEncoder và metadata `app_name`, `env`; MDC được ghi dưới dạng trường JSON `requestId`.

MDC thường theo thread; các tác vụ executor, CompletableFuture, @Async, reactive, async/error dispatch cần xử lý và cleanup context có chủ đích. UUID là correlation ID, không xác định người dùng và không tự tạo distributed tracing.
