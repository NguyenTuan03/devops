# Bài 7: Quy Hoạch Mạng AWS VPC (CIDR, Subnet, Route Table, IGW, NAT Gateway & NACL)

Nếu ở các bài trước chúng ta đã biết cách thuê VPS và chạy Docker, thì hôm nay chúng ta sẽ tự tay quy hoạch cả một "thành phố mạng" (**VPC**) trên AWS để phục vụ cho dự án Microservice.

---

## 1. VPC, CIDR và Subnet – Xây Dựng Bản Đồ Mạng

- **VPC (Virtual Private Cloud):** Tuyệt đối không nhầm lẫn VPC với máy chủ (như EC2). VPC là hạ tầng mạng nền tảng — giống như trước khi cắm điện dùng laptop ở nhà, bạn cần đường truyền, mạng LAN và router Wi-Fi; VPC chính là bộ hạ tầng đó trên đám mây.
- **CIDR (Dải IP):** Khi lập VPC, bạn phải cấp cho nó một "quỹ đất", tức là một dải IP (ví dụ `10.0.0.0/16`). Số sau dấu `/` càng nhỏ thì dải IP hệ thống mạng được cấp càng lớn (với `/16` là khoảng 65.536 IP).
- **Subnet (Phân khu):** Từ quỹ đất VPC lớn đó, bạn chia nhỏ thành các phân khu (**Subnet**) để dễ quản lý và phân quyền. Mỗi Subnet trích ra một dải IP nhỏ nằm trong CIDR của VPC. **Hai Subnet trong cùng một VPC tuyệt đối không được chồng lấn dải IP lên nhau.**

---

## 2. Giao Thông Mạng: Route Table, IGW và NAT Gateway

Sau khi có phân khu, bạn cần xây dựng đường giao thông và các cổng kiểm soát:

- **Route Table (Bảng định tuyến):** Là hệ thống biển báo giao thông, chỉ định dữ liệu từ Subnet này phải đi đường nào để tới Subnet khác hoặc ra ngoài Internet.
- **Internet Gateway (IGW):** Cổng kết nối quốc tế. Bất kỳ Subnet nào có Route Table trỏ trực tiếp ra IGW thì được gọi là **Public Subnet**.
- **NAT Gateway:** "Đường hầm" an toàn dành riêng cho **Private Subnet** (những khu không có đường ra trực tiếp tới IGW). Nếu một API đặt ở Private Subnet muốn gọi ra ngoài (ví dụ gọi API thanh toán bên thứ ba), nó phải đi qua NAT Gateway (thường đặt ở Public Subnet). NAT Gateway sẽ biến đổi Private IP thành Public IP để đi ra ngoài lấy dữ liệu về, nhưng **tuyệt đối không cho phép Internet chủ động khởi tạo kết nối ngược vào trong**. Nhờ vậy, API vừa gọi được ra ngoài, vừa không bị lộ trước Internet.

---

## 3. Trạm Gác Biên Phòng: Network ACL (NACL)

Nếu Route Table là biển báo chỉ đường, thì **NACL (Network ACL)** là trạm gác kiểm soát luồng dữ liệu (**traffic**) ở cấp độ ranh giới Subnet:

- Quyết định traffic nào được phép đi vào (**Inbound**) và đi ra (**Outbound**) khỏi các Subnet được liên kết.
- **Đặc điểm cốt lõi:** NACL là **stateless** (không ghi nhớ trạng thái kết nối). Tức là nếu bạn viết một luật mở cửa cho dữ liệu đi vào (hoặc đi ra), bạn bắt buộc phải tự tay viết thêm một luật tương ứng ở chiều ngược lại để cho phép gói tin phản hồi đi qua, nếu không nó sẽ bị trạm gác chặn đứng.

---

## 4. Chiến Lược Đặt Quân (Public vs Private)

Khi thiết kế hạ tầng thực tế, vị trí đặt các thành phần quyết định mức độ an toàn và sống còn của hệ thống:

- **Database (DB):** Luôn giấu trong **Private Subnet**. Không bao giờ mở cổng cho Internet truy cập trực tiếp vào DB ngoài ý muốn; chỉ cấp quyền kết nối nội bộ cho các service (API) cần dùng tới nó.
- **API / Backend:** Vẫn ưu tiên đặt ở **Private Subnet**. Đường định tuyến mạng và quyền truy cập là hai khái niệm khác nhau: API ở Private Subnet vẫn khởi tạo kết nối ra ngoài thông qua **NAT Gateway**, trong khi luồng từ người dùng bên ngoài đi vào sẽ được kiểm soát qua bộ cân bằng tải (**Load Balancer**).
- **Web (Frontend):** Việc đặt Web server ở đâu thuộc về tư duy thiết kế hạ tầng mạng, hoàn toàn tách biệt với việc bạn code Frontend bằng kỹ thuật nào (Client-side Rendering hay Server-side Rendering).

---

## Bài Tập Thực Hành Số 7

Hãy đóng vai một Cloud Architect thiết kế hạ tầng mạng cho hệ thống Microservice và giải quyết 3 tình huống sau:

### Tình huống 1: Lỗi thiết kế cơ bản
Một đồng nghiệp mới vô tình đặt **Database ở Public Subnet** và **API ở Private Subnet**. Dựa trên nguyên tắc của buổi học, bạn hãy phân tích rủi ro của cách sắp xếp này.

### Tình huống 2: Xử lý sự cố mạng
Backend API của bạn (đặt ở **Private Subnet**) cần gọi một API bên ngoài để cập nhật tỷ giá ngoại tệ, nhưng log liên tục báo lỗi **`Timeout`**. Dựa vào bài học, thành phần hạ tầng nào đang bị thiếu hoặc cấu hình sai trong **Route Table** của Subnet này?

### Tình huống 3: Tư duy NACL
Bạn viết một luật trên **NACL** cho phép kết nối **SSH** đi vào Subnet để bảo trì máy chủ. Tuy nhiên, trên màn hình Terminal kết nối cứ bị treo. Nhớ lại tính **"stateless"** của NACL, bạn đã quên cấu hình điều gì ở chiều ngược lại?
