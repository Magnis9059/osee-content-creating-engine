# Panduan Deployment OSEE Content Studio di VPS (Ubuntu / Debian Linux)

Engine ini adalah aplikasi berbasis **FastAPI (Python 3.10+)** yang mencakup dashboard web studio, background cron-job trending mingguan, image compositing pipeline (Pillow), dan integrasi API Aidelly.

---

## Opsi 1: Menggunakan Docker & Docker Compose (Sangat Direkomendasikan)

Metode ini paling cepat, bersih, dan otomatis mengisolasi font, dependencies, serta restart otomatis jika VPS reboot.

### Langkah-langkah:
1. Ekstrak ZIP di VPS:
   ```bash
   unzip osee-content-studio-vps.zip -d /opt/osee-content-studio
   cd /opt/osee-content-studio
   ```

2. Jalankan dengan Docker Compose:
   ```bash
   docker compose up -d --build
   ```

3. Cek status container:
   ```bash
   docker compose ps
   docker compose logs -f
   ```

Aplikasi langsung berjalan di port `8080` VPS Anda: `http://IP_VPS:8080`.

---

## Opsi 2: Deployment Langsung (Native Python + Systemd Service)

Jika tidak menggunakan Docker:

### 1. Install Dependencies Sistem:
```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv fonts-dejavu-core fonts-freefont-ttf
```

### 2. Setup Virtual Environment:
```bash
cd /opt/osee-content-studio
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Buat Systemd Service (Agar Otomatis Jalan di Background & Saat Boot):
```bash
sudo nano /etc/systemd/system/osee-studio.service
```

Isi dengan:
```ini
[Unit]
Description=OSEE Content Studio FastAPI Service
After=network.target

[Service]
User=root
WorkingDirectory=/opt/osee-content-studio
ExecStart=/opt/osee-content-studio/venv/bin/python main.py
Restart=always
RestartSec=5
Environment="PORT=8080"
Environment="PYTHONUNBUFFERED=1"

[Install]
WantedBy=multi-user.target
```

Nyalakan service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable osee-studio
sudo systemctl start osee-studio
sudo systemctl status osee-studio
```

---

## Setup Domain & SSL (Nginx Reverse Proxy)

Jika ingin diakses menggunakan custom domain (misal: `studio.oseedigital.id`):

1. Install Nginx & Certbot:
   ```bash
   sudo apt install -y nginx certbot python3-certbot-nginx
   ```

2. Konfigurasi virtual host Nginx:
   ```bash
   sudo nano /etc/nginx/sites-available/osee-studio
   ```

   Isi:
   ```nginx
   server {
       server_name studio.oseedigital.id;

       location / {
           proxy_pass http://127.0.0.1:8080;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

3. Aktifkan & restart Nginx:
   ```bash
   sudo ln -s /etc/nginx/sites-available/osee-studio /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl reload nginx
   ```

4. Pasang SSL Gratis (Let's Encrypt HTTPS):
   ```bash
   sudo certbot --nginx -d studio.oseedigital.id
   ```

---

## Verifikasi & Port:
* Port default: `8080` (bisa diubah via environment variable `PORT`).
* API Aidelly terintegrasi otomatis melalui token resmi OSEE.
* Direktori `storage/` dan `outputs/` menyimpan database JSON serta gambar hasil render.
