# Bài 6: AWS Region, Availability Zone (AZ) & Quản Lý Quyền Truy Cập (IAM)

Để đưa dự án Microservices chạy thực tế trên môi trường đám mây AWS, bạn cần trả lời hai câu hỏi cốt lõi: **"Ứng dụng của tôi đang nằm ở đâu vật lý?"** và **"Ai được phép chạm vào nó?"**. Bài học này giải quyết hai câu hỏi này thông qua các khái niệm **Region**, **Availability Zone (AZ)** và **IAM**.

---

## 1. Vị trí ứng dụng: Region và Availability Zone (AZ)

Khi thuê máy chủ trên AWS, bạn không ném ứng dụng lên một "đám mây" vô hình. Dữ liệu của bạn được lưu tại các trung tâm dữ liệu vật lý thực sự trên toàn cầu.

- **Region (Khu vực):** Là một khu vực địa lý rộng lớn trên thế giới (ví dụ: Singapore, Tokyo, US-East). Khi chọn Region, bạn nên chọn nơi gần với tập khách hàng của mình nhất để giảm độ trễ (**latency**).
- **Availability Zone - AZ (Vùng khả dụng):** Bên trong mỗi Region có nhiều AZ (thường từ 3 trở lên) cách nhau hàng chục kilomet. Một AZ không phải là một máy chủ đơn lẻ, mà là một hoặc một cụm nhiều trung tâm dữ liệu (Data Center) hoạt động hoàn toàn độc lập về nguồn điện, mạng internet và hệ thống làm mát.

### Vì sao phải triển khai ứng dụng trên nhiều AZ (Multi-AZ)?

Nếu toàn bộ Microservices của bạn chỉ đặt ở một AZ duy nhất, khi trung tâm dữ liệu đó gặp sự cố (mất điện, đứt cáp, hỏa hoạn), ứng dụng sẽ ngừng hoạt động hoàn toàn. Triển khai rải rác trên nhiều AZ giúp giảm thiểu rủi ro này.

> **Lưu ý sinh tồn:** Đặt ứng dụng ở nhiều AZ không đồng nghĩa với việc AWS sẽ tự động chuyển hướng truy cập (**failover**) khi có sự cố. AWS chỉ cung cấp hạ tầng độc lập; còn việc làm sao để Database tự động đồng bộ chéo giữa các AZ, hay làm sao để Load Balancer tự chuyển luồng mạng sang AZ còn sống là do bạn phải tự thiết kế và cấu hình.

---

## 2. Quản lý quyền truy cập: AWS IAM

**IAM (Identity and Access Management)** là "người gác cổng" của toàn bộ tài khoản AWS. Nó quyết định ai được phép đăng nhập và được làm gì với các tài nguyên (như máy chủ EC2 hay Database).

Ba khái niệm cốt lõi tạo nên IAM:

- **User (Người dùng):** Định danh cụ thể tạo ra cho một cá nhân hoặc một hệ thống máy móc (như pipeline CI/CD cần quyền deploy).
- **Group (Nhóm):** Một tập hợp nhiều User (ví dụ: `DevTeam`, `Admin`). Group giúp bạn quản lý quyền hàng loạt thay vì gán quyền lẻ tẻ cho từng người.
- **Policy (Chính sách):** Đây là "luật lệ" ở định dạng JSON, quy định rõ hành động nào được phép (`Allow`) hoặc bị cấm (`Deny`).

### Hai nguyên tắc bất di bất dịch trong IAM

1. **Đặc quyền tối thiểu (Least Privilege):** Nếu một lập trình viên chỉ cần xem log máy chủ để tìm bug, hãy chỉ cấp quyền `Read-Only` (chỉ đọc). Tuyệt đối không cấp quyền `Admin` (toàn quyền tạo/xóa tài nguyên) một cách dễ dãi.
2. **Từ chối tuyệt đối (Explicit Deny):** Policy có thể gắn trực tiếp vào User hoặc gắn thông qua Group mà User tham gia. Nếu User nhận được quyền `Allow` từ Group nhưng lại có một policy `Deny` gắn trực tiếp cho cùng hành động đó, thì **`Deny` luôn chiến thắng**.

---

## 3. Lưu ý quan trọng sau khi thay đổi quyền

AWS là một hệ thống phân tán toàn cầu, do đó các thay đổi trong IAM không phải lúc nào cũng có hiệu lực tức thì trong 1 phần nghìn giây mà sẽ có độ trễ cập nhật (**eventual consistency**).

- Nếu bạn vừa gỡ một policy cấp quyền của User, đừng vội kết luận hệ thống lỗi nếu User đó vẫn tạm thời thao tác được thêm vài giây.
- Một User có thể nhận quyền từ nhiều nguồn khác nhau (Group, Role, inline policy...), nên cần kiểm tra chéo kỹ bằng đúng danh tính và thao tác thực tế để xác nhận quyền đã thực sự bị chặn.

---

## Bài Tập Thực Hành Số 6

### Tình huống 1: Hạ tầng

Bạn đang chạy một service Frontend ở **AZ-A** và một service Database ở **AZ-B**. Đột nhiên **AZ-B** bị đứt cáp quang và mất mạng hoàn toàn. Lúc này, người dùng truy cập vào Frontend của bạn có đọc được dữ liệu không? Tại sao?

### Tình huống 2: Bảo mật

Tài khoản `Dev_User` của bạn được thêm vào group `Backend_Team`. Group này có policy cho phép (`Allow`) xóa máy chủ EC2. Tuy nhiên, tài khoản `Dev_User` lại vô tình bị gắn trực tiếp một policy cấm (`Deny`) xóa máy chủ EC2. Theo bạn, khi bạn dùng tài khoản này để nhấn nút xóa server, lệnh đó sẽ thành công hay thất bại?

---

## Đáp Án & Giải Thích Chi Tiết

### 1. Giải thích Tình huống Hạ tầng

- **Kết luận:** Người dùng **vẫn truy cập được giao diện Frontend**, nhưng **KHÔNG đọc được dữ liệu** (ứng dụng sẽ báo lỗi hoặc treo khi gọi API lấy dữ liệu).
- **Tại sao:**
  - Frontend nằm ở **AZ-A** vẫn hoạt động bình thường vì các AZ độc lập về điện và mạng.
  - Tuy nhiên, Database duy nhất lại nằm ở **AZ-B** đang bị mất mạng hoàn toàn, khiến Frontend (hoặc Backend) không thể kết nối tới AZ-B để truy vấn dữ liệu.
  - Chỉ đặt Frontend và Database ở 2 AZ khác nhau **không tự tạo ra khả năng chịu lỗi (High Availability)**. Để không bị gián đoạn, bạn cần thiết kế kiến trúc **Multi-AZ đúng nghĩa**: chạy thêm bản sao dự phòng (Replica / Standby) của Database ở AZ-A (hoặc AZ-C) có đồng bộ dữ liệu, và cấu hình cơ chế tự động chuyển hướng (**failover**) khi AZ-B gặp sự cố.

### 2. Giải thích Tình huống Bảo mật

- **Kết luận:** Lệnh xóa máy chủ EC2 sẽ **THẤT BẠI** (bị từ chối quyền - `Access Denied`).
- **Tại sao:**
  - Theo nguyên tắc **Explicit Deny (Từ chối tuyệt đối)** trong AWS IAM: khi đánh giá quyền của một danh tính, AWS gom toàn bộ Policy áp dụng lên tài khoản đó (từ User, Group, Role...).
  - Chỉ cần xuất hiện **một** quy tắc `Deny` tường minh cho hành động đó, **`Deny` luôn thắng mọi `Allow`** — bất kể `Allow` đến từ Group hay gắn trực tiếp ở đâu.
  - Đây là cơ chế an toàn giúp quản trị viên chặn cứng các thao tác nguy hiểm (như xóa EC2/Database) ngay cả khi User nằm trong một Group có quyền rộng.
