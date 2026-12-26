# Ghi chú nghiên cứu

Nguồn: SS18 bài 01 commit `71c85b4750de79355a0b7be6d74294c874be5704`, Java OpenJDK 21.0.13.1, Spring Boot 3.5.16, Logback 1.5.34, LogstashEncoder 8.1. Giữ ứng dụng web, profile, Actuator loopback và file JSON rolling.

- [SLF4J manual](https://www.slf4j.org/manual.html): SLF4J là facade, MDC cung cấp context cho backend.
- [Logback MDC](https://logback.qos.ch/manual/mdc.html): MDC gắn với thread hiện tại; thread pool có thể tái sử dụng, do đó cần cleanup trong finally. Việc gán giá trị mới không thay thế nhu cầu cleanup.
- [Logback layouts](https://logback.qos.ch/manual/layouts.html): `%X{requestId}` lấy giá trị theo key của MDC trong PatternLayout.
- [OncePerRequestFilter, Spring Framework 6.2](https://docs.spring.io/spring-framework/docs/6.2.x/javadoc-api/org/springframework/web/filter/OncePerRequestFilter.html): lọc một lần cho mỗi dispatch trong thread; async/error dispatch có lifecycle riêng. `@Order(HIGHEST_PRECEDENCE)` đặt filter sớm trong chuỗi được đăng ký một lần bởi component scanning.
- [Logstash Logback Encoder 8.1](https://github.com/logfellow/logstash-logback-encoder/tree/logstash-logback-encoder-8.1): encoder đưa MDC vào JSON mặc định; file thực tế xác nhận `requestId` ở root và exception trong `stack_trace`.
- [Spring Boot 3.5 logging](https://docs.spring.io/spring-boot/3.5/reference/features/logging.html): starter mặc định dùng Logback; `logback-spring.xml` hỗ trợ cấu hình tích hợp Spring.

MDC không tự truyền an toàn qua mọi executor, CompletableFuture, @Async hay reactive pipeline. Những luồng đó cần cơ chế truyền và dọn context riêng; filter này chỉ chứng minh xử lý servlet đồng bộ, không phải distributed tracing.
