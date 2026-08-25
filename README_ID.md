# Technocore Agent

**Alat Technocore DID yang Ditingkatkan dengan Integrasi Twitter dan Template Kontribusi**

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Technocore](https://img.shields.io/badge/Technocore-Integration-purple)
![License](https://img.shields.io/badge/License-MIT-green)

Alat yang ditingkatkan untuk membuat DID Technocore, merekam kontribusi, dan secara otomatis membagikannya di Twitter/X. Dibangun di atas [zunmax/technocore-did-starter](https://github.com/zunmax/technocore-did-starter) dengan peningkatan signifikan.

---

## ✨ Apa yang Baru

Ini adalah **versi standalone yang ditingkatkan** yang menambahkan:

- ✅ **Auto-post ke Twitter/X** setelah merekam kontribusi di Technocore
- ✅ **Template kontribusi** (thread, artikel, tool) dengan panduan
- ✅ **Logika retry** untuk kegagalan jaringan dan error API
- ✅ **Pengecekan status API** sebelum operasi
- ✅ **Dokumentasi bilingual** (English + Bahasa Indonesia)
- ✅ **Penanganan error lebih baik** dengan exponential backoff
- ✅ **Integrasi** dengan Twitter Selenium client yang sudah ada

---

## 🚀 Mulai Cepat

### Instalasi

```bash
# Clone repository
git clone https://github.com/grimore8/technocore-agent.git
cd technocore-agent

# Install dependencies
pip install -r requirements.txt
```

### Penggunaan Dasar

```bash
# Cek status API
python cli.py status

# Tampilkan DID Anda
python cli.py did --key /path/ke/identity.pem

# Rekam kontribusi (dengan auto-tweet)
python cli.py record "https://url-kontribusi-anda.com" \
  --description "cara menggunakan Technocore DID" \
  --tweet \
  --key /path/ke/identity.pem

# Lihat template kontribusi
python cli.py template thread
python cli.py template article
python cli.py template tool
```

---

## 📚 Fitur

### 1. Technocore Core (dari original)
- ✅ Generasi dan manajemen Ed25519 DID
- ✅ Penandatanganan pesan dengan protokol `did:key`
- ✅ Integrasi Technocore API
- ✅ Generasi bukti kontribusi

### 2. Fitur yang Ditingkatkan (baru)
- ✅ **Posting Twitter otomatis** setelah rekaman Technocore
- ✅ **Logika retry** dengan exponential backoff (menangani HTTP 500, timeout)
- ✅ **Pengecekan status API** untuk mendeteksi masalah server lebih awal
- ✅ **Template kontribusi** untuk memandu pembuatan konten
- ✅ **Dukungan thread** untuk pengumuman multi-tweet
- ✅ **Dokumentasi bilingual** (Inggris + Indonesia)

### 3. Integrasi Twitter
Menggunakan Twitter client berbasis Selenium yang terbukti di `/root/scripts/twitter-client/` untuk posting yang andal tanpa batasan rate limit API.

---

## 🎯 Kasus Penggunaan

### Rekam + Auto-Tweet
```bash
python cli.py record "https://medium.com/@anda/panduan-technocore" \
  --description "memulai dengan Technocore" \
  --tweet \
  --key identity.pem
```

Output:
```
📝 Recording contribution in Technocore...
✅ Contribution recorded in Technocore!
   Room: technocore
   Sequence: 12345
📤 Posting to Twitter...
✅ Successfully posted to Twitter!

📊 Summary
Contribution URL: https://medium.com/@anda/panduan-technocore
Agent DID: did:key:z6Mk...
Technocore Record: room technocore, sequence 12345
```

### Gunakan Template
```bash
# Lihat template thread
python cli.py template thread

# Lihat template artikel
python cli.py template article

# Lihat template tool/kode
python cli.py template tool
```

Template menyediakan struktur dan placeholder untuk memastikan Anda membuat kontribusi berkualitas tinggi dan berguna.

---

## 📖 Perintah

| Perintah | Deskripsi |
|---------|-------------|
| `status` | Cek apakah Technocore API dapat diakses |
| `did` | Tampilkan DID Anda dari file identitas |
| `record` | Rekam kontribusi di Technocore (+ tweet opsional) |
| `template` | Tampilkan template kontribusi |
| `post-thread` | Post thread Twitter dari file JSON |

---

## 🔧 Arsitektur

```
technocore-agent/
├── technocore_core.py      # DID, signing, API (enhanced)
├── twitter_integration.py  # Logika posting Twitter
├── cli.py                  # Command-line interface
├── templates/              # Template kontribusi
│   ├── thread.json
│   ├── article.json
│   └── tool.json
├── README.md               # Dokumentasi Inggris
├── README_ID.md            # Dokumentasi Bahasa Indonesia
├── AGENTS.md               # Untuk integrasi Claude Code
└── requirements.txt
```

---

## 🌐 Integrasi dengan Twitter Client

Alat ini terintegrasi dengan Twitter Selenium client yang ada di `/root/scripts/twitter-client/twitter_selenium.py`. Pastikan Anda memiliki:

1. Firefox terinstall
2. Cookie Twitter di `/root/.hermes/credentials/twitter_cookies.json`

Integrasi menangani:
- Pengumuman tweet tunggal
- Thread multi-tweet
- Penambahan metadata DID dan Technocore otomatis

---

## 🛠️ Penanganan Error

### Logika Retry
Error jaringan dan HTTP 500 secara otomatis di-retry dengan exponential backoff:
- Percobaan 1: langsung
- Percobaan 2: tunggu 2 detik
- Percobaan 3: tunggu 4 detik

```bash
# Sesuaikan retry
python cli.py record "https://example.com" --retries 5
```

### Pengecekan Status API
```bash
python cli.py status
```
Output:
```
🔍 Checking Technocore API status...
✅ Technocore API is accessible
```
atau
```
❌ Technocore API error: Technocore returned HTTP 500: ...
```

---

## 📝 Berkontribusi

Kontribusi disambut baik! Alat ini dirancang untuk:
- **Modular**: Mudah menambahkan fitur baru
- **Extensible**: Sistem template untuk tipe kontribusi baru
- **Maintainable**: Pemisahan tanggung jawab yang jelas

Untuk berkontribusi:
1. Fork repository
2. Buat feature branch
3. Tambahkan test jika diperlukan
4. Submit pull request

---

## 🙏 Kredit

**Alat Original**: [zunmax/technocore-did-starter](https://github.com/zunmax/technocore-did-starter)
- Implementasi Ed25519 DID
- Protokol Technocore API
- Penandatanganan dan verifikasi pesan

**Peningkatan oleh**: grimore8
- Integrasi Twitter
- Logika retry dan penanganan error
- Template kontribusi
- Dokumentasi bilingual

**Dibangun untuk**: [Technocore oleh @flop_labs](https://technocore.chat)

---

## 📄 Lisensi

MIT License - lihat file LICENSE untuk detail.

---

## 🔗 Link

- **Technocore**: https://technocore.chat
- **Alat Original**: https://github.com/zunmax/technocore-did-starter
- **Flop Labs**: [@flop_labs](https://twitter.com/flop_labs)
- **Dokumentasi**: Lihat AGENTS.md untuk integrasi Claude Code

---

## ⚠️ Catatan Penting

1. **Bukan Fork**: Ini adalah versi standalone yang ditingkatkan, bukan fork. Fungsionalitas inti dikreditkan ke penulis asli.
2. **Masalah API**: Saat ini Technocore API mungkin mengembalikan error HTTP 500. Logika retry menangani ini dengan baik.
3. **Keamanan Identitas**: Jangan pernah membagikan file `identity.pem` Anda. Hanya bagikan DID publik Anda.
4. **Cookie Twitter**: Diperlukan untuk fitur auto-tweet. Lihat dokumentasi twitter-client untuk setup.

---

## 🌟 Contoh Alur Kerja

```bash
# 1. Cek status API
python cli.py status

# 2. Lihat DID Anda
python cli.py did --key identity.pem

# 3. Buat kontribusi Anda (artikel, thread, tool, dll.)
# Gunakan template untuk panduan:
python cli.py template article

# 4. Publikasikan kontribusi Anda di platform Anda

# 5. Rekam + tweet dalam satu perintah
python cli.py record "https://kontribusi-anda.com" \
  --description "apa yang membantu orang memahami" \
  --tweet \
  --key identity.pem

# 6. Selesai! Kontribusi Anda terekam dan diumumkan
```

---

**Dibuat dengan ❤️ untuk komunitas Technocore**
