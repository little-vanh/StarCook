# StarCook — Flask Web App

StarCook là ứng dụng web quản lý và khám phá công thức món ăn được xây dựng bằng Flask.

## Tổng quan

Dự án cho phép người dùng tìm kiếm, xem chi tiết, thêm và chỉnh sửa công thức món ăn. Ứng dụng cũng cung cấp REST API để phục vụ kiểm thử và tích hợp dữ liệu.

## Tính năng chính

- Tìm kiếm công thức theo nhiều tiêu chí.
- Xem chi tiết món ăn.
- Thêm, sửa, xóa công thức.
- Đăng ký, đăng nhập, xem hồ sơ người dùng.
- Có sẵn tài liệu API.

## Chạy ứng dụng

```bash
pip install -r requirements.txt
python app.py
```

Sau khi khởi chạy, ứng dụng sẽ có tại:

```bash
http://localhost:5000
```

## Tài khoản demo

| Username | Password | Role |
|---|---|---|
| admin | admin123 | Admin |

## Cấu trúc dự án

```text
starcook/
├── app.py
├── templates/
├── static/
├── requirements.txt
└── starcook.db
```

## Công nghệ sử dụng

## Công nghệ sử dụng

- Flask
- REST API
- JSON
- SQLite
- SQLAlchemy
- Flask-Login
- Flask-WTF
- Session/Cookie Authentication
- HTML / CSS / JavaScript
