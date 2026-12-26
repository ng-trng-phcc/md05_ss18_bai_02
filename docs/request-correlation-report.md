# Kết quả tương quan request

Baseline riêng: header UUID `91944a6a-248f-416c-8ad9-9f7cbafad7ab` được sinh nhưng bốn dòng probe bắt đầu `[]`, vì filter baseline không `MDC.put`. Xem `evidence/baseline-headers.txt` và `baseline-console.log`.

Lần chạy đã sửa: request thành công `seq-one` trả HTTP 200, header `7b94db51-c439-4289-a88e-e6e2d5a33d01`; bốn event controller/service có cùng UUID này trong console và JSON. Request `seq-two` trả UUID khác `74cc7897-3b90-4e24-8234-b54d788aca6b`. Request lỗi `failure-one` trả HTTP 500 có kiểm soát và UUID `ac665631-8531-438c-8efa-00eecb7a3480`; ba event gồm `Transaction started`, `Order validated`, `Transaction Failed` cùng ID; JSON ERROR có `stack_trace`. Request tiếp theo `2d170dca-cfa6-49d5-baf6-44cd3d7b27db` thành công và khác ID. Response không đưa stack trace cho client. Dữ liệu chỉ là probe tổng hợp, không thực hiện thanh toán.

Lọc cục bộ (đã thực hiện với UUID thực tế):

```bash
grep -F 'ac665631-8531-438c-8efa-00eecb7a3480' docs/evidence/runtime-console.log
jq -c --arg id 'ac665631-8531-438c-8efa-00eecb7a3480' 'select(.requestId == $id)' docs/evidence/runtime-json.log
```

Ví dụ truy vấn Kibana cho tương lai, **chưa thực thi Kibana**:

```text
requestId: "ac665631-8531-438c-8efa-00eecb7a3480"
requestId: "ac665631-8531-438c-8efa-00eecb7a3480" and level: "ERROR"
```

Header baseline được lưu dạng văn bản với ký tự xuống dòng chuẩn hóa từ CRLF; nội dung header lấy từ HTTP thực.
