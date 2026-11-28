# Bài 8: Bảo Mật Mạng VPC (NACL & Security Group), Quy Trình 4 Bước Dựng VPC Thủ Công & Kiểm Tra Kết Nối EC2

---

## 1. Hai Lớp Bảo Vệ Cốt Lõi: NACL và Security Group

Mọi luồng dữ liệu ra vào VPC đều phải vượt qua hai trạm kiểm soát an ninh độc lập để đảm bảo an toàn cho hệ thống:

- **Network ACL (NACL):** Hoạt động ở cấp độ **Subnet** (trạm gác vòng ngoài). Khi bạn đặt một quy tắc trên NACL, nó sẽ áp dụng lên **tất cả** các máy chủ (instance) nằm bên trong Subnet đó.
- **Security Group:** Hoạt động ở cấp độ **Instance** (cụ thể là cấp network interface — trạm gác vòng trong). Bạn có thể áp dụng một Security Group cho nhiều máy chủ khác nhau, cho phép kiểm soát chặt chẽ từng thiết bị cụ thể.

Để hệ thống hoạt động, dữ liệu phải đi qua (pass) cả hai lớp này. Ví dụ, nếu một **Database (DB)** cần nhận dữ liệu từ một **API**:
- **Ở lớp NACL (bảo vệ Subnet chứa DB):** Phải có quy tắc **Inbound** cho phép dải IP của mạng chứa API đi qua.
- **Ở lớp Security Group (bảo vệ trực tiếp Instance DB):** Phải có quy tắc **Inbound** cho phép đích danh Security Group của máy chủ API gọi vào.

### Quy tắc xác định Inbound và Outbound

Luôn đứng ở góc nhìn của **thực thể đang được cấu hình**. Ví dụ, khi cấu hình Security Group cho Database:
- **Inbound:** Dữ liệu từ bên ngoài (API) gọi **vào** Database.
- **Outbound:** Dữ liệu từ Database gọi **ra** bên ngoài.

---

## 2. Quy Trình 4 Bước Dựng VPC Thủ Công

Việc tạo tay các thành phần giúp bạn hiểu rõ bản chất luồng mạng thay vì để công cụ AWS tự động khởi tạo.

### Bước 1: Tạo VPC
- Chọn một **Region** gần nhất với người dùng của bạn (ví dụ: Singapore) để giảm độ trễ (**latency**).
- Khai báo một dải IP (**CIDR**) mới cho toàn bộ VPC, ví dụ `10.0.0.0/16`. Không nên sử dụng lại VPC default có sẵn.

### Bước 2: Tạo Subnet (Public và Private)
- Cắt nhỏ dải IP của VPC để cấp cho các Subnet. Các dải IP này tuyệt đối **không được trùng lấp (overlap)** lên nhau.
- Để chống thảm họa (**Disaster Recovery**), bạn phải đặt các subnet có cùng vai trò trải dài trên **ít nhất 2 Availability Zone (AZ)** khác nhau.
- **Lưu ý:** Lúc mới tạo, mọi subnet đều giống hệt nhau; tên gọi "Public" hay "Private" chỉ có ý nghĩa khi bạn gắn **Route Table** cho chúng.

### Bước 3: Tạo Internet Gateway (IGW) và Route Table cho Public Subnet
1. Tạo **IGW** và đính kèm (**attach**) vào VPC.
2. Tạo một **Route Table**, thêm quy tắc cho phép mọi IP (`0.0.0.0/0`) đi ra IGW.
3. Gắn (**associate**) Route Table này vào các subnet bạn muốn công khai. Lúc này, chúng chính thức trở thành **Public Subnet**.

### Bước 4: Tạo NAT Gateway và Route Table cho Private Subnet
- Private Subnet chứa dữ liệu nhạy cảm (như DB) nên không được nối thẳng ra IGW, nhưng chúng vẫn cần kết nối Internet để tải bản cập nhật hoặc gọi API bên ngoài.
- Tạo **NAT Gateway** (bắt buộc phải đặt trong **Public Subnet**) và cấp cho nó một **Elastic IP** (IP công khai cố định). NAT Gateway sẽ dịch IP nội bộ của Private Subnet thành IP công khai để đi ra Internet, đồng thời chặn mọi truy cập chủ động từ Internet gọi ngược vào.
- Tạo một **Route Table** mới, định tuyến `0.0.0.0/0` trỏ vào NAT Gateway, rồi gắn nó cho **Private Subnet**.

---

## 3. Khởi Tạo EC2, Kiểm Tra Kết Nối và Các Lỗi "Tử Huyệt"

Để xác nhận VPC thủ công hoạt động đúng, bạn khởi tạo một máy chủ **EC2** (chọn hệ điều hành Ubuntu, gắn key pair và Security Group) đặt vào **Public Subnet**. Nhớ bật tính năng **Auto-assign public IP**, nếu không máy chủ sẽ không có IP công khai để giao tiếp dù nằm trong Public Subnet.

Sử dụng công cụ **VPC Reachability Analyzer** để mô phỏng đường đi của dữ liệu. Nếu cấu hình chuẩn xác, luồng dữ liệu từ Internet vào máy chủ sẽ đi theo thứ tự:

`Internet Gateway → NACL (của subnet) → Security Group (của instance) → Instance`

### Các lỗi thường gặp nhất khi dựng VPC thủ công

- **Sai vị trí AZ:** Đặt mọi subnet vào chung 1 AZ. Nếu AZ đó mất điện, toàn bộ hệ thống sập.
- **Trùng lấp CIDR:** Chia dải IP của các subnet bị đè lên nhau, AWS sẽ báo lỗi ngay từ bước tạo.
- **Thiếu Elastic IP hoặc sai vị trí NAT:** Đặt NAT Gateway kiểu Zonal vào Private Subnet (chúng phải nằm ở Public Subnet để có đường ra IGW).
- **Quên Associate Route Table:** Đã tạo đường đi nhưng quên gắn bảng định tuyến vào Subnet, dẫn đến mạng bị cô lập.
- **Quên xóa NAT Gateway:** NAT Gateway tốn phí duy trì liên tục (khoảng 40 USD/tháng). Bắt buộc phải **xóa ngay NAT Gateway và giải phóng Elastic IP** sau khi thực hành xong để tránh mất tiền oan.

---

## Bài Tập Thực Hành Số 8

Dựa vào kiến thức về hệ thống mạng VPC, bạn hãy phân tích và giải quyết 3 tình huống sau:

### Tình huống 1: Gỡ rối EC2
Bạn vừa khởi tạo thành công một máy chủ EC2, đặt nó vào **Public Subnet** và đã cấu hình **Route Table** trỏ ra Internet Gateway. Tuy nhiên, khi dùng máy tính cá nhân để **SSH** vào máy chủ thì không thể kết nối được. Hãy liệt kê **2 nguyên nhân khả dĩ nhất** liên quan đến bài học hôm nay khiến kết nối này thất bại.

### Tình huống 2: Lỗi thiết kế NAT Gateway
Một thành viên trong team tạo **NAT Gateway** nhưng lại chọn đặt nó vào bên trong một **Private Subnet**, sau đó trỏ Route Table của Private Subnet đó về NAT Gateway vừa tạo. Theo bạn, các máy chủ trong Private Subnet này có gọi được ra Internet không? Tại sao?

### Tình huống 3: Quy tắc Stateless của NACL
Bạn cấu hình **NACL** cho Public Subnet với một quy tắc **Inbound** cho phép tất cả các IP (`0.0.0.0/0`) đi vào qua cổng `80` (HTTP). Tuy nhiên, người dùng truy cập web vẫn báo lỗi **timeout**. Nhớ lại tính chất của NACL so với Security Group, bạn đang cấu hình thiếu điều gì trên NACL?
