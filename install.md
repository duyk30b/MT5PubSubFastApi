# Install app on Windows
## 1. Config
- Kiểm tra và chỉnh giờ Windows
- Bật Virtual Terminal Processing cho CMD vĩnh viễn
`reg add HKCU\Console /v VirtualTerminalLevel /t REG_DWORD /d 1 /f`

## 2. Install choco & make:
```
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
Invoke-Expression ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
choco --version
choco install make -y
make --version
```
## 3. Install Autologon & Visual C++ Redistributable for Visual Studio 2015: 
- Cần auto login (để có thể chạy Task Scheduler: tự động chạy nginx và fastapi khi khởi động lại)
- Download: https://learn.microsoft.com/en-us/sysinternals/downloads/autologon
- Chạy Autologon64.exe bằng quyền Administrator.

## 4. Install Visual C++ Redistributable for Visual Studio 2015
- https://www.microsoft.com/en-us/download/details.aspx?id=48145

## 5. Install Gitbash && SSH

## 6. Install Nginx
- Hướng dẫn lấy cert và key trên cloudflare
Website
 └─ SSL/TLS
      └─ Origin Server
      => Create Certificate

- Download and install: https://nginx.org/en/download.html
- Giải nén tại thư mục C://Programs/nginx
- Copy thư mục ./nginx/ssl vào thư mục: C://Programs/nginx
- Config file: C://Programs/nginx/conf/nginx.conf (copy phần server và upstream từ file api_mt5.mediai.vn.conf vào trong phần http)
- Auto run chương trình khi khởi động windows bằng Task Scheduler

## 7. Install Redis
- Download and Install: https://github.com/microsoftarchive/redis/releases
- Run Service on folder install
```
redis-server.exe redis.windows-service.conf
sc qc Redis
```
- Run CLI on folder install
```
redis-cli
127.0.0.1:6379> CONFIG GET requirepass # Lấy password hiện tại
127.0.0.1:6379> CONFIG SET requirepass MyStrongPassword123 # Set password
127.0.0.1:6379> AUTH MyStrongPassword123 # Vì có pass rồi nên cần điền pass trước các thao tác khác
127.0.0.1:6379> CONFIG REWRITE # Lưu vào file cấu hình
127.0.0.1:6379> PING # Test PING, nếu trả về PONG là ok
127.0.0.1:6379> set name Duy # Test 
127.0.0.1:6379> get name # Test

# Hoặc có thể gõ luôn trong 1 câu lệnh
redis-cli -a MyStrongPassword123 CONFIG GET requirepass
redis-cli -a MyStrongPassword123 ping
```
- Restart
```
net stop Redis
net start Redis
# OR
sc stop Redis
sc start Redis
```

- Remove Redis
```
redis-server.exe --service-uninstall
net stop Redis
sc delete Redis
```

## 8. Install MT5
- Install .exe
- Copy C:\Program Files\MetaTrader 5 => C:\Programs\MetaTrader5\instance01
- Đăng nhập các tài khoản vào các instance
- ***IMPORTANT*** Cài đặt MT5 => Tools > Options > Experts > Allow algorithmic trading

## 9. Install uv and fastapi
- Clone git vào ở thư mục: C:\Projects\MT5PubSubFastApi> 
- Chạy uv: `uv sync --reinstall --frozen`

## 10. Install Task Scheduler
- Power shell
```
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass; & "C:\Projects\MT5PubSubFastApi\scripts\start_fastapi.ps1"
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass; & "C:\Projects\MT5PubSubFastApi\scripts\start_nginx.ps1"
```

## 11. When upgrade
- cd C:\Projects\MT5PubSubFastApi
- `make production-upgrade`
- Restart windows => Auto restart app
