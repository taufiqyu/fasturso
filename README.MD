# Dokumentasi MyAPI

Backend FastAPI yang modular dengan autentikasi JWT, database Turso (libSQL), dan deploy serverless di Vercel. Seluruh pengembangan bisa dilakukan dari HP: tulis kode di editor, push ke GitHub, Vercel yang membangun dan menjalankan.

## 1. Ringkasan

- Framework: FastAPI
- Database: Turso (libSQL) lewat `libsql-client` (HTTP, tanpa build native)
- Autentikasi: JWT HS256 (`pyjwt`), password di-hash dengan `scrypt` bawaan Python
- Hosting: Vercel (Python serverless)
- Dependensi: `fastapi`, `libsql-client`, `pyjwt`

## 2. Struktur Proyek

```
myapi/
├── index.py
├── requirements.txt
├── .gitignore
└── src/
    ├── main.py
    ├── core/
    │   ├── config.py
    │   ├── db.py
    │   └── security.py
    └── modules/
        ├── registry.py
        ├── users/
        │   ├── tables.py
        │   ├── repository.py
        │   ├── schemas.py
        │   └── router.py
        └── auth/
            ├── schemas.py
            ├── service.py
            ├── deps.py
            └── router.py
```

Folder `src/`, `core/`, `modules/`, `users/`, dan `auth/` masing-masing berisi `__init__.py` kosong.

Peran tiap bagian:

- `index.py`: pintu masuk Vercel, isinya hanya `from src.main import app`.
- `src/main.py`: membuat objek `app`, mendaftarkan router dan skema dari `registry.py`.
- `src/core/`: fondasi yang dipakai semua modul (konfigurasi, koneksi database, keamanan). Tidak boleh mengimpor apa pun dari `modules`.
- `src/modules/<nama>/`: satu folder per fungsi. Semua yang menyangkut fungsi itu tinggal di folder itu.
- `src/modules/registry.py`: satu-satunya tempat yang mendaftar modul.

## 3. Arsitektur

Setiap modul dibagi menjadi tiga lapisan dengan tanggung jawab terpisah.

| Lapisan | File | Tanggung jawab |
| --- | --- | --- |
| Router | `router.py` | Urusan HTTP: terima request, panggil service, ubah error bisnis menjadi status HTTP |
| Service | `service.py` | Logika bisnis murni, tanpa kode HTTP, melempar exception bisnis |
| Repository | `repository.py` | Semua query SQL untuk tabel milik modul itu |

File pendukung: `schemas.py` (validasi input dan bentuk output dengan Pydantic), `tables.py` (DDL tabel), `deps.py` (dependency FastAPI).

### Aturan dependensi

1. `core` tidak boleh mengimpor `modules`.
2. Modul boleh mengimpor `repository` atau `service` dari modul lain, tidak pernah `router`-nya.
3. Router hanya memanggil service, tidak menulis SQL.
4. Service tidak mengimpor FastAPI (`HTTPException` dan sejenisnya hanya di router dan deps).
5. Query SQL hanya ada di repository, selalu memakai parameter `?`.

### Alur request

```
Request -> router -> service -> repository -> Turso
                         ^
          exception bisnis dipetakan ke HTTP di router
```

## 4. Environment Variables

| Nama | Isi |
| --- | --- |
| `TURSO_URL` | URL database, contoh `libsql://nama-db-xxx.turso.io` (otomatis diubah ke `https://`) |
| `TURSO_TOKEN` | Token akses database dari Turso |
| `JWT_SECRET` | String acak panjang untuk menandatangani token, minimal 32 karakter |

Isi di Vercel pada Project Settings, Environment Variables. Setelah menambah atau mengubah variabel, lakukan redeploy agar berlaku. Jangan pernah commit nilai ini ke GitHub.

Contoh membuat `JWT_SECRET` di terminal: `openssl rand -hex 32`.

## 5. Setup Turso

1. Buka dashboard turso.tech lalu buat database baru.
2. Salin URL database (berawalan `libsql://`).
3. Buat token akses untuk database itu lalu salin.
4. Masukkan keduanya sebagai `TURSO_URL` dan `TURSO_TOKEN` di Vercel.

Tabel dibuat otomatis oleh aplikasi saat request pertama setelah cold start (`CREATE TABLE IF NOT EXISTS`), jadi tidak perlu menjalankan migrasi manual untuk tabel baru.

## 6. Deploy ke Vercel

1. Pastikan `index.py` ada di root repo dan di dalamnya ada `app`.
2. Pastikan tidak ada `vercel.json` dan tidak ada folder `api/`.
3. Isi `requirements.txt` dengan tiga baris: `fastapi`, `libsql-client`, `pyjwt`.
4. Tambahkan `.env` dan `.venv` ke `.gitignore`.
5. Push ke GitHub.
6. Di vercel.com pilih Add New Project, import repo, isi tiga environment variable, lalu Deploy.
7. Setiap push ke branch utama akan otomatis redeploy.

Untuk melihat error, buka tab Deployments, pilih deploy terbaru, lalu lihat Build Logs (saat build) atau Logs (saat runtime).

## 7. Referensi API

Dokumentasi interaktif tersedia di `/docs` (Swagger) dan `/redoc`.

### GET /

Cek kesehatan layanan.

```
200 {"ok": true}
```

### POST /auth/register

Mendaftarkan user baru.

Body:

```
{"email": "budi@example.com", "password": "minimal8karakter"}
```

Aturan: email harus berformat valid (maksimal 254 karakter), password 8 sampai 128 karakter. Email disimpan dalam huruf kecil.

Respons:

| Status | Arti | Isi |
| --- | --- | --- |
| 201 | Berhasil | `{"id": 1, "email": "budi@example.com"}` |
| 409 | Email sudah terdaftar | `{"detail": "Email sudah terdaftar"}` |
| 422 | Validasi gagal | Detail field yang salah |

### POST /auth/login

Masuk dan mendapatkan token.

Body sama seperti register.

| Status | Arti | Isi |
| --- | --- | --- |
| 200 | Berhasil | `{"access_token": "eyJ...", "token_type": "bearer"}` |
| 401 | Email atau password salah | `{"detail": "Email atau password salah"}` |
| 422 | Validasi gagal | Detail field yang salah |

### GET /me

Data user yang sedang login. Butuh header `Authorization: Bearer <access_token>`.

| Status | Arti | Isi |
| --- | --- | --- |
| 200 | Berhasil | `{"id": 1, "email": "budi@example.com"}` |
| 401 | Token tidak valid, kedaluwarsa, atau user sudah tidak ada | `{"detail": "Token tidak valid"}` |

### Contoh pemakaian dengan curl

```
curl -X POST https://domainmu.vercel.app/auth/register -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"rahasia123"}'

curl -X POST https://domainmu.vercel.app/auth/login -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"rahasia123"}'

curl https://domainmu.vercel.app/me -H 'Authorization: Bearer TOKEN_DARI_LOGIN'
```

## 8. Alur Autentikasi

1. Client mengirim email dan password ke `/auth/login`.
2. `auth.service.login` mengambil user lewat `users.repository.get_by_email`, lalu memverifikasi password dengan `verify_pw`.
3. Jika cocok, `make_token` membuat JWT berisi `sub` (id user) dan `exp` (7 hari).
4. Client menyimpan token dan mengirimnya di header `Authorization: Bearer ...` pada request berikutnya.
5. Dependency `current_user` di `auth/deps.py` membaca token, lalu mengecek ulang user ke database pada setiap request. Jadi user yang dihapus langsung kehilangan akses.

Untuk membuat route yang butuh login, cukup tambahkan `user=Depends(current_user)` pada fungsi route.

## 9. Keamanan

Yang sudah diterapkan:

- Password di-hash dengan `scrypt` (n=2^14, r=8, p=1) dan salt acak 16 byte per user. Perbandingan hash memakai `hmac.compare_digest`.
- Pesan error login sama untuk email salah dan password salah, supaya email terdaftar tidak bisa ditebak.
- Semua query memakai parameter `?`, aman dari SQL injection.
- Token punya masa berlaku dan algoritma dikunci ke HS256 saat decode.
- Input divalidasi Pydantic (panjang dan format).
- Rahasia hanya di environment variable.

Yang belum ada dan layak ditambahkan saat dibutuhkan:

- Pembatasan percobaan login (rate limit), karena endpoint login bisa ditebak berulang.
- Refresh token dan logout (saat ini token berlaku sampai kedaluwarsa).
- Verifikasi email dan reset password.
- Pembatasan CORS bila diakses dari browser di domain lain (pakai `CORSMiddleware` dengan daftar domain yang eksplisit).

## 10. Menambah Modul Baru

Contoh: modul `items` milik user yang login.

Buat folder `src/modules/items/` berisi `__init__.py` kosong dan file berikut.

`tables.py`

```python
SCHEMA = [
    'CREATE TABLE IF NOT EXISTS items ('
    'id INTEGER PRIMARY KEY AUTOINCREMENT, '
    'owner_id INTEGER NOT NULL, '
    'title TEXT NOT NULL, '
    'created_at INTEGER NOT NULL)'
]
```

`repository.py`

```python
import time


async def create(c, owner_id: int, title: str) -> int:
    rs = await c.execute(
        'INSERT INTO items (owner_id, title, created_at) VALUES (?, ?, ?)',
        [owner_id, title, int(time.time())],
    )
    return rs.last_insert_rowid


async def list_by_owner(c, owner_id: int):
    rs = await c.execute(
        'SELECT id, title FROM items WHERE owner_id = ? ORDER BY id DESC',
        [owner_id],
    )
    return [{'id': r[0], 'title': r[1]} for r in rs.rows]
```

`schemas.py`

```python
from pydantic import BaseModel, Field


class ItemIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class ItemOut(BaseModel):
    id: int
    title: str
```

`service.py`

```python
from . import repository as repo


async def add(c, owner_id: int, title: str):
    title = title.strip()
    item_id = await repo.create(c, owner_id, title)
    return {'id': item_id, 'title': title}


async def list_mine(c, owner_id: int):
    return await repo.list_by_owner(c, owner_id)
```

`router.py`

```python
from fastapi import APIRouter, Depends
from ...core.db import get_db
from ..auth.deps import current_user
from . import service
from .schemas import ItemIn, ItemOut

router = APIRouter(prefix='/items', tags=['items'])


@router.post('', status_code=201, response_model=ItemOut)
async def create_item(body: ItemIn, user=Depends(current_user), c=Depends(get_db)):
    return await service.add(c, user['id'], body.title)


@router.get('', response_model=list[ItemOut])
async def my_items(user=Depends(current_user), c=Depends(get_db)):
    return await service.list_mine(c, user['id'])
```

Terakhir, daftarkan di `registry.py`:

```python
from .auth import router as auth_router
from .users import router as users_router
from .users import tables as users_tables
from .items import router as items_router
from .items import tables as items_tables

ROUTERS = [auth_router.router, users_router.router, items_router.router]
SCHEMAS = [*users_tables.SCHEMA, *items_tables.SCHEMA]
```

Selesai. Tidak ada file lain yang perlu diubah. Dalam satu request, `Depends(get_db)` yang dipakai bersama `current_user` memakai koneksi yang sama karena FastAPI men-cache dependency per request.

### Checklist modul baru

- Folder sendiri di `src/modules/`.
- Query SQL hanya di `repository.py`.
- Logika bisnis di `service.py`, error bisnis berupa exception sendiri.
- Router memetakan exception ke status HTTP.
- Data milik user selalu difilter dengan `owner_id` dari `current_user`, jangan percaya id dari body request.
- Didaftarkan di `registry.py`.

## 11. Perubahan Skema Database

`CREATE TABLE IF NOT EXISTS` hanya membuat tabel yang belum ada. Ia tidak mengubah tabel yang sudah ada. Untuk menambah kolom pada tabel yang sudah berisi data:

1. Jalankan `ALTER TABLE nama_tabel ADD COLUMN ...` lewat SQL shell di dashboard Turso.
2. Sesuaikan `tables.py`, repository, dan schemas di kode.
3. Push dan redeploy.

Urutan itu penting: ubah database dulu, baru kode yang memakai kolom baru. Jika perubahan makin sering, pertimbangkan membuat tabel `schema_migrations` dan menjalankan file migrasi berurutan.

## 12. Batasan Serverless

- Filesystem Vercel tidak permanen. Jangan simpan file atau data di disk, semuanya lewat Turso.
- Variabel global (seperti penanda skema sudah dibuat) hanya hidup selama instance berjalan. Setelah cold start, `CREATE TABLE IF NOT EXISTS` dijalankan lagi, ini aman.
- Setiap request membuat koneksi HTTP baru ke Turso lalu menutupnya. Ini sederhana dan sesuai serverless.
- Hash `scrypt` memakan CPU dan memori sebentar. Jangan menaikkan parameter `n` tanpa menguji batas fungsi Vercel.
- Ada batas waktu eksekusi per request. Hindari pekerjaan berat di dalam request.

## 13. Troubleshooting

| Gejala | Penyebab dan solusi |
| --- | --- |
| `{"detail":"Not Found"}` | Deploy jalan tapi path tidak ada. Cek URL (`/`, `/docs`, `/auth/login`), pastikan `index.py` di root dan variabelnya bernama `app` |
| 500 dengan `KeyError: 'TURSO_URL'` (atau `JWT_SECRET`) | Environment variable belum diisi atau belum redeploy setelah diisi |
| Build gagal | Buka Build Logs. Periksa isi `requirements.txt` dan ejaan nama paket |
| `attempted relative import` | Jangan menjalankan file di `src/` langsung. Selalu lewat `index.py` |
| 401 Token tidak valid | Token kedaluwarsa, salah salin, atau `JWT_SECRET` berubah sejak token dibuat. Login ulang |
| 409 saat register | Email sudah dipakai |
| 422 | Format email salah atau password kurang dari 8 karakter |
| Error `pydantic-core` saat `pip install` di Termux | Terjadi karena Termux native tidak punya wheel. Tidak perlu instal lokal, biarkan Vercel yang menginstal |
| Perubahan tidak muncul | Pastikan sudah push dan deploy terbaru berstatus Ready |

## 14. Rencana Pengembangan

Urutan yang disarankan, kerjakan hanya saat benar-benar dibutuhkan:

1. Rate limit pada `/auth/login`.
2. Pengujian otomatis untuk service (karena service tidak bergantung pada HTTP, mudah diuji).
3. Refresh token dan logout.
4. Peran user (misalnya admin) lewat kolom `role` dan dependency `require_role`.
5. Verifikasi email dan reset password.
6. Pencatatan log terstruktur untuk memudahkan debug di Vercel.
