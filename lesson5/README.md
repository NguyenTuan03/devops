# Bài 5: Đưa Ứng Dụng Lên VPS, Quản Lý Tên Miền & Cấu Hình Nginx Reverse Proxy (HTTPS)

Đưa ứng dụng ra môi trường Internet thực tế đòi hỏi một máy chủ hoạt động liên tục 24/7 với địa chỉ IP công khai, và đó chính là vai trò của **VPS (Virtual Private Server)**. Bài học này hệ thống hóa toàn bộ quy trình đưa dự án microservice lên VPS, từ cách chọn phương pháp triển khai, kết nối tên miền, đến việc thiết lập Nginx làm trạm trung chuyển an toàn (Reverse Proxy) với HTTPS.

---

## 1. Đưa Ứng Dụng Lên VPS: Hai Trường Phái

VPS về cơ bản là một máy tính từ xa (thường chạy hệ điều hành Ubuntu). Mọi thứ bạn làm được trên máy cá nhân đều làm được trên VPS. Có hai cách để đưa dự án lên VPS:

### Cách 1: Đẩy toàn bộ mã nguồn (Source Code) lên VPS

- **Quy trình:** SSH vào server → Dùng lệnh `git clone` để kéo code về → Cài đặt các thư viện (`node_modules`) → Chạy `docker compose up` để tự động build và khởi chạy.
- **Ưu điểm:** Cực kỳ đơn giản, luồng làm việc giống hệt như lúc bạn đang code trên máy tính cá nhân.
- **Nhược điểm:** Server phải tốn tài nguyên (CPU, RAM) cho quá trình build ứng dụng. Toàn bộ mã nguồn thô của bạn sẽ nằm phơi bày trên server, không tối ưu cho bảo mật.

### Cách 2: Đóng gói sẵn thành Docker Image

- **Quy trình:** Build Image hoàn chỉnh ở máy cá nhân → Đẩy (Push) lên một kho chứa như Docker Hub → Lên VPS, chỉ cần gõ lệnh `docker pull` kéo image về và chạy.
- **Ưu điểm:** Môi trường Production cực kỳ sạch sẽ. VPS không cần tốn sức build, cũng không chứa mã nguồn thô, giúp tăng tốc độ khởi động và bảo mật.
- **Nhược điểm:** Bạn phải thiết lập `Dockerfile` riêng cho Production, quản lý các phiên bản tag của Image, và bắt buộc phải nhớ khóa quyền riêng tư (`Private`) cho kho chứa trên Docker Hub để không bị lộ mã nguồn.

> **Lời khuyên thực chiến:** Nếu server yếu và bạn muốn giấu code, hãy dùng **Cách 2**. Nếu muốn nhanh gọn và server đủ mạnh, **Cách 1** là lựa chọn tốt để bắt đầu.

---

## 2. Quản Lý Tên Miền (Domain) và DNS

Người dùng không thể nhớ một dãy số IP khô khan (ví dụ: `142.250.191.46`). Bạn cần mua một Tên miền (Domain) và thực hiện phân giải DNS:

1. Truy cập vào trang quản trị của nhà cung cấp tên miền.
2. Tạo một bản ghi DNS loại **A (`A Record`)** và trỏ nó về đúng địa chỉ IP public của con VPS.

> **Lưu ý sinh tồn:** Hệ thống DNS toàn cầu cần thời gian để lan truyền dữ liệu mới (**DNS Propagate**). Sẽ mất từ vài phút đến vài giờ để tên miền thực sự kết nối được với VPS. Tuyệt đối không hoảng hốt test lỗi ngay giây đầu tiên và đi sửa cấu hình lung tung khi mạng chưa kịp cập nhật.

---

## 3. Nginx Reverse Proxy và Cấu Hình HTTPS

Chạy ứng dụng trần trụi qua giao thức HTTP (cổng `80`) là điều tối kỵ trong môi trường Production vì dữ liệu không được mã hóa. Hệ thống cần chạy qua HTTPS (cổng `443`) với chứng chỉ bảo mật SSL (như Let's Encrypt hoặc ZeroSSL).

Thay vì bắt từng microservice tự xử lý HTTPS nặng nề, chúng ta đặt **Nginx** đứng chắn phía trước làm "lễ tân" (**Reverse Proxy**):

- **Nhiệm vụ 1 (Cổng 80):** Lắng nghe mọi luồng truy cập HTTP không an toàn và dùng lệnh `return 301` ép chuyển hướng sang HTTPS.
- **Nhiệm vụ 2 (Cổng 443):** Nginx dùng chứng chỉ SSL để giải mã luồng HTTPS an toàn, sau đó dùng lệnh `proxy_pass` đóng gói dữ liệu ném ngược vào bên trong VPS cho ứng dụng thật (ví dụ cổng nội bộ `5000`) xử lý. Ứng dụng xử lý xong đưa kết quả cho Nginx trả về cho khách.

---

## 4. Các Lỗi "Tử Huyệt" Cần Tránh Khi Deploy

- **Chạy nhầm Dev Server trên Production:** Đối với các framework Frontend như React hay Vue, tuyệt đối không mang lệnh `npm run dev` (hoặc `npm start`) lên server thật. Bắt buộc phải chạy `npm run build` để ép ra các file HTML/JS/CSS tĩnh, rồi dùng Nginx hoặc một static server để hiển thị chúng.
- **Quên mở port Firewall:** Ứng dụng đã chạy xanh lè bên trong Docker, nhưng bên ngoài gõ IP mãi không vào được. Nguyên nhân thường là do tường lửa (Firewall) của VPS chưa được mở cho cổng mà bạn đang dùng.
- **Thiếu thư viện:** Khi dùng Cách 1 (clone code), nếu quên chạy `npm install` để tải lại `node_modules` thì ứng dụng sẽ báo lỗi sập ngay lập tức.
- **Sai đường dẫn cấu hình Nginx:** Thiếu đường dẫn tới tệp chứng chỉ SSL (`ssl_certificate`) hoặc mount nhầm thư mục từ VPS vào Nginx Container sẽ khiến Nginx từ chối khởi động.

---

## Bài Tập Thực Hành Số 5

Hãy áp dụng tư duy vận hành của bạn để xử lý hai kịch bản sau:

### Nhiệm vụ 1: Tư duy thiết kế luồng Nginx

Hãy viết một cấu hình Nginx cơ bản gồm 2 khối `server` (tham khảo file [nginx.conf](./nginx.conf)):

- **Khối 1:** Lắng nghe cổng `80` và chuyển hướng toàn bộ sang HTTPS.
- **Khối 2:** Lắng nghe cổng `443` (có bật SSL), nhận chứng chỉ bảo mật và `proxy_pass` toàn bộ traffic về ứng dụng Backend đang chạy ngầm ở cổng `8080`.

### Nhiệm vụ 2: Xử lý sự cố

Dự án React của bạn đã dùng Cách 1 (`git clone`) lên VPS. Bạn gõ lệnh `npm run dev` và để đó. Ứng dụng chạy được, nhưng mỗi khi lượng người dùng tăng nhẹ, server lại bị treo và ứng dụng load rất chậm.

Dựa vào kiến thức bài học, lỗi cốt lõi ở đây là gì và bạn sẽ thay đổi quy trình chạy Frontend này như thế nào?
