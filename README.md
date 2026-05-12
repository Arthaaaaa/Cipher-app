<div align="center">

<br>

```
 ██████╗██╗██████╗ ██╗  ██╗███████╗██████╗ ██╗      █████╗ ██████╗
██╔════╝██║██╔══██╗██║  ██║██╔════╝██╔══██╗██║     ██╔══██╗██╔══██╗
██║     ██║██████╔╝███████║█████╗  ██████╔╝██║     ███████║██████╔╝
██║     ██║██╔═══╝ ██╔══██║██╔══╝  ██╔══██╗██║     ██╔══██║██╔══██╗
╚██████╗██║██║     ██║  ██║███████╗██║  ██║███████╗██║  ██║██████╔╝
 ╚═════╝╚═╝╚═╝     ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═════╝
```

**Classical Cryptography Workbench**

*Encrypt. Decrypt. Understand — step by step.*

<br>

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0%2B-000000?style=for-the-badge&logo=flask&logoColor=white)
![Gunicorn](https://img.shields.io/badge/Gunicorn-WSGI-499848?style=for-the-badge&logo=gunicorn&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-Vanilla-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-Vanilla-1572B6?style=for-the-badge&logo=css3&logoColor=white)

</div>

---

## 🔐 Tentang Proyek

**CipherLab** adalah aplikasi web interaktif untuk mempelajari dan mempraktikkan **5 algoritma sandi klasik** — dirancang sebagai alat bantu belajar untuk mata kuliah **Ethical Hacking**. Lebih dari sekadar "kalkulator enkripsi", CipherLab memperlihatkan **setiap langkah kalkulasi** secara transparan sehingga pengguna benar-benar *memahami* bagaimana setiap karakter diproses.

> Proyek ini dibuat sebagai tugas mata kuliah **Ethical Hacking** — Semester 6, di bawah bimbingan **Bapak Bayu**.

---

## ✨ Fitur Unggulan

| Fitur | Deskripsi |
|-------|-----------|
| 🔢 **5 Cipher Lengkap** | Caesar, Vigenère, Affine, Hill (2×2 & 3×3), Playfair |
| 📊 **Step-by-Step Process** | Setiap karakter divisualisasikan dengan rumus dan kalkulasinya |
| 🌓 **Dark / Light Mode** | Tema dapat diubah dan disimpan di localStorage |
| 📋 **Session History** | 10 operasi terakhir tersimpan otomatis di browser |
| 📐 **Hill 2×2 & 3×3** | Input matriks dinamis, validasi determinan, dan invers mod 26 |
| 🟦 **Playfair Key Square** | Visualisasi tabel 5×5 real-time saat mengetik keyword |
| ⚡ **Async API** | Setiap operasi dikirim ke backend Flask via `fetch()` |
| 📱 **Responsive Design** | Tampilan optimal di desktop maupun mobile |
| ♿ **Accessible** | ARIA labels, role alert, keyboard-friendly |

---

## 🗺️ Cipher yang Didukung

### `C` — Caesar Cipher
> Sandi paling klasik — menggeser setiap huruf sebesar **k** posisi dalam alfabet.

```
E(x) = (x + k) mod 26
D(y) = (y - k) mod 26
```
- Preserves case (huruf besar/kecil tetap terjaga)
- Non-alfabet (spasi, angka, tanda baca) tidak diubah
- Shift besar dinormalisasi otomatis: `shift % 26`

---

### `V` — Vigenère Cipher
> Sandi **polyalphabetic** — setiap huruf digeser oleh karakter kunci yang berbeda.

```
E(x) = (x + k_i) mod 26
D(y) = (y - k_i) mod 26
```
- Kunci diulang sepanjang pesan (*key cycling*)
- Non-alfabet dilewati tanpa menggeser posisi kunci

---

### `A` — Affine Cipher
> Sandi **linear substitution** menggunakan dua kunci `a` dan `b`.

```
E(x) = (a·x + b) mod 26
D(y) = a⁻¹ · (y - b) mod 26
```
- `a` harus **koprima dengan 26** → valid: `{1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25}`
- `a⁻¹` dihitung dengan **Extended Euclidean Algorithm**
- Proses panel menampilkan nilai `a⁻¹` dan tiap langkah transformasi

---

### `H` — Hill Cipher ⭐ *Featured*
> Sandi **poligrafik berbasis matriks** — kelompok huruf diproses sekaligus menggunakan perkalian matriks.

```
C = K × P mod 26       (enkripsi)
P = K⁻¹ × C mod 26    (dekripsi)
```

| Ukuran | Blok | Keterangan |
|--------|------|------------|
| **2×2** | 2 huruf per blok | 4 input nilai matriks |
| **3×3** | 3 huruf per blok | 9 input nilai matriks |

- Teks otomatis di-pad dengan `X` agar kelipatan n
- Determinan divalidasi: `gcd(det(K) mod 26, 26) == 1`
- Invers matriks mod 26 dihitung via metode **kofaktor/adjugat**
- Proses panel menampilkan matriks kunci, vektor, dan tiap perkalian

---

### `P` — Playfair Cipher ⭐ *Featured*
> Sandi **digraf** — memproses teks dua huruf sekaligus menggunakan tabel 5×5.

**Aturan enkripsi:**
- **Baris sama** → geser kanan (+1)
- **Kolom sama** → geser bawah (+1)
- **Persegi panjang** → tukar kolom (rectangle swap)

- `I` dan `J` berbagi satu sel dalam tabel
- Huruf kembar dalam pasangan dipisahkan dengan `X`
- Visualisasi tabel 5×5 live saat keyword diketik

---

## 🏗️ Arsitektur Proyek

```
cipher-app/
│
├── app.py                  # Flask backend — semua logika cipher & routing
├── requirements.txt        # Dependensi Python (Flask, Gunicorn)
├── Procfile                # Konfigurasi deploy Gunicorn
│
├── templates/
│   └── index.html          # Single-page app (SPA) — UI + JavaScript
│
└── static/
    └── style.css           # Design system lengkap + dark/light mode
```

### Alur Data

```
Browser (HTML/JS)
      │
      │  POST /caesar  { text, shift, mode }
      ▼
Flask Backend (app.py)
      │
      │  Validasi → Proses → Return JSON
      ▼
Browser
      │
      │  Render result + step-by-step process panel
      ▼
localStorage (History)
```

---

## 🚀 Cara Menjalankan

### Prasyarat

- **Python 3.10+**
- **pip**

### Instalasi Lokal

```bash
# 1. Clone repositori
git clone https://github.com/<username>/cipher-app.git
cd cipher-app

# 2. Buat virtual environment (opsional tapi dianjurkan)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS

# 3. Install dependensi
pip install -r requirements.txt

# 4. Jalankan server Flask
python app.py
```

Buka browser dan akses: **http://localhost:5000**

### Menjalankan dengan Gunicorn (Production)

```bash
gunicorn app:app --bind 0.0.0.0:5000
```

---

## 🌐 Deploy

Aplikasi ini siap di-deploy ke **Heroku** (atau platform WSGI-compatible lainnya) menggunakan `Procfile` yang sudah tersedia:

```
web: gunicorn app:app --bind 0.0.0.0:$PORT
```

### Deploy ke Heroku

```bash
# Login Heroku
heroku login

# Buat app baru
heroku create nama-app-kamu

# Push ke Heroku
git push heroku main

# Buka di browser
heroku open
```

---

## 📡 API Reference

Semua endpoint menerima `Content-Type: application/json` via **POST** dan mengembalikan JSON.

### `POST /caesar`

```json
// Request
{ "text": "Hello World", "shift": 3, "mode": "encrypt" }

// Response
{ "result": "Khoor Zruog", "mode": "encrypt" }
```

### `POST /vigenere`

```json
// Request
{ "text": "Attack at dawn", "key": "SECRET", "mode": "encrypt" }

// Response
{ "result": "Sxvrgn gh zcer", "mode": "encrypt" }
```

### `POST /affine`

```json
// Request
{ "text": "Affine", "a": 5, "b": 8, "mode": "encrypt" }

// Response
{ "result": "Ihhwvc", "mode": "encrypt" }
```

### `POST /hill`

```json
// Request
{
  "text": "ACT",
  "size": 2,
  "key_matrix": [3, 3, 2, 5],
  "mode": "encrypt"
}

// Response
{ "result": "POH", "mode": "encrypt", "size": 2 }
```

### `POST /playfair`

```json
// Request
{ "text": "Hide the gold", "key": "MONARCHY", "mode": "encrypt" }

// Response
{ "result": "BMNDZBXDKIAY", "mode": "encrypt" }
```

### Error Response

```json
{ "error": "Pesan error yang deskriptif" }
// HTTP Status: 400
```

---

## 🧮 Implementasi Kriptografi

Seluruh algoritma diimplementasikan **from scratch** di Python (tanpa library kriptografi eksternal):

| Fungsi | File | Keterangan |
|--------|------|------------|
| `caesar_encrypt/decrypt` | `app.py` | Shift mod 26, preserve case |
| `vigenere_encrypt/decrypt` | `app.py` | Key cycling, skip non-alpha |
| `affine_encrypt/decrypt` | `app.py` | Extended Euclidean untuk `a⁻¹` |
| `hill_encrypt/decrypt` | `app.py` | Matrix mul mod 26, 2×2 & 3×3 |
| `_mat_inv2_mod26` | `app.py` | Invers 2×2 via adjugat |
| `_mat_inv3_mod26` | `app.py` | Invers 3×3 via kofaktor |
| `playfair_encrypt/decrypt` | `app.py` | 5×5 Polybius square, digraphs |

Selain itu, **JavaScript frontend** juga mengimplementasikan ulang semua kalkulasi secara independen — khusus untuk menampilkan **process panel** (langkah demi langkah) tanpa memerlukan round-trip ke server.

---

## 🛠️ Tech Stack

| Layer | Teknologi |
|-------|-----------|
| **Backend** | Python 3, Flask 3.0+ |
| **WSGI Server** | Gunicorn |
| **Frontend** | HTML5, Vanilla CSS, Vanilla JavaScript (ES2020+) |
| **Penyimpanan** | `localStorage` (history & theme) |
| **Komunikasi** | `fetch()` API (async/await) |
| **Deploy** | Heroku (Procfile) |

---

## 👥 Tim Pengembang

<div align="center">

Dibuat dengan ❤️ untuk tugas **Ethical Hacking** — Semester 6

> *"Kriptografi klasik bukan sekadar sejarah — ia adalah fondasi dari semua keamanan digital modern."*

</div>

---

## 📄 Lisensi

Proyek ini dibuat untuk keperluan **akademik**. Silakan gunakan, modifikasi, dan pelajari sesuai kebutuhan.

---

<div align="center">

**CipherLab** — *Decode the past, secure the future.*

</div>
