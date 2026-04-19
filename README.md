# StarCook — Flask Web App 🍴

Ứng dụng web công thức nấu ăn với đầy đủ tính năng: đăng nhập, đăng ký, tìm kiếm đa tiêu chí, CRUD, REST API.

---

## 🚀 Cài đặt & Chạy

```bash
# 1. Cài dependencies
pip install -r requirements.txt

# 2. Chạy app (tự động tạo DB + seed 26 món ăn)
python app.py
```

Truy cập: **http://localhost:5000**

---

## 👤 Tài khoản demo

| Username | Password  | Role  |
|----------|-----------|-------|
| admin    | admin123  | Admin |

---

## 🌐 Tính năng Web

| Trang | URL |
|-------|-----|
| Trang chủ + tìm kiếm | `/` |
| Chi tiết món ăn | `/recipe/<id>` |
| Thêm công thức | `/recipe/new` |
| Sửa công thức | `/recipe/<id>/edit` |
| Đăng nhập | `/login` |
| Đăng ký | `/register` |
| Hồ sơ | `/profile` |
| Tài liệu API | `/api-docs` |

---

## 🔍 Tìm kiếm đa tiêu chí

- **Từ khóa**: tên món ăn
- **Vùng miền**: Miền Bắc / Miền Trung / Miền Nam
- **Quốc gia**: Việt Nam, Thái Lan, Trung Quốc, Hàn Quốc, Nhật Bản, Ý, Pháp
- **Calo**: min – max
- **Tìm nhanh**: Ít calo, Món Việt, Miền Bắc, Healthy

---

## 📡 REST API (Postman)

### Xác thực (dùng session cookie)

```
POST /api/auth/login
Body: {"username": "admin", "password": "admin123"}

POST /api/auth/register
Body: {"username": "...", "email": "...", "password": "..."}

POST /api/auth/logout
GET  /api/me
```

### Công thức

```
GET    /api/recipes                        ← Danh sách (có filter)
GET    /api/recipes/<id>                   ← Chi tiết
POST   /api/recipes          [🔐 Auth]    ← Tạo mới
PUT    /api/recipes/<id>     [🔐 Auth]    ← Cập nhật
DELETE /api/recipes/<id>     [🔐 Auth]    ← Xóa
```

### Query params cho GET /api/recipes

| Param | Ví dụ |
|-------|-------|
| q | `?q=phở` |
| country | `?country=viet-nam` |
| region | `?region=mien-bac` |
| cal_min | `?cal_min=200` |
| cal_max | `?cal_max=500` |
| page | `?page=1` |
| limit | `?limit=10` |

### Tạo công thức (POST /api/recipes)

```json
{
  "name": "Canh chua cá lóc",
  "description": "Món canh chua miền Nam",
  "country": "viet-nam",
  "region": "mien-nam",
  "calories": 180,
  "time": "40 phút",
  "servings": "4 người",
  "image": "https://...",
  "video": "https://www.youtube.com/embed/...",
  "ingredients": ["Cá lóc 500g", "Cà chua", "Thơm"],
  "steps": ["Sơ chế nguyên liệu", "Nấu nước dùng", "Thêm cá"],
  "is_public": true
}
```

### Hướng dẫn Postman

1. **Bật cookie**: Settings → General → bật cookie management
2. **Đăng nhập**: `POST /api/auth/login` → Postman tự lưu session cookie
3. **Gọi API**: Postman tự gửi cookie kèm theo
4. **Environment**: Tạo `base_url = http://localhost:5000`

---

## 🗄️ Database

Tự động tạo file `starcook.db` (SQLite) khi chạy lần đầu với 26 món ăn:

- 🇻🇳 **Việt Nam**: Phở bò, Bún chả, Bánh cuốn, Bún bò Huế, Mì Quảng, Cao lầu, Hủ tiếu, Bánh xèo, Cơm tấm + món healthy
- 🇹🇭 **Thái Lan**: Pad Thai, Tom Yum, Som Tam
- 🇨🇳 **Trung Quốc**: Mì xào Quảng Đông, Gà Kung Pao
- 🇰🇷 **Hàn Quốc**: Bibimbap, Kimchi Jjigae
- 🇯🇵 **Nhật Bản**: Ramen, Sushi
- 🇮🇹 **Ý**: Pasta Carbonara, Pizza Margherita
- 🇫🇷 **Pháp**: Coq au Vin, Ratatouille

---

## 📁 Cấu trúc

```
starcook/
├── app.py              ← Flask app + API + seed data
├── requirements.txt
├── starcook.db         ← SQLite (tự tạo)
├── templates/
│   ├── base.html       ← Layout chung
│   ├── index.html      ← Trang chủ + tìm kiếm
│   ├── profile.html    ← Hồ sơ người dùng
│   ├── api_docs.html   ← Tài liệu API
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   └── recipe/
│       ├── detail.html
│       └── form.html
└── static/
    ├── css/main.css    ← StarCook design system
    └── js/main.js
```
