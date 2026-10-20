import os
import sys
import datetime
import json

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from engine.content_generator import generate_full_copy, generate_image_prompt
from engine.image_pipeline import resolve_visual_base, composite_post_image
from app import load_generated_db, save_generated_db

# 5 Days Plan: Wednesday 21 Oct to Sunday 25 Oct 2026
five_days_plan = [
    # ==================== OSEE.CO.ID (10:00 WIB) ====================
    {
        'workspace': 'osee.co.id',
        'date_wib': 'Wednesday, 21 October 2026 10:00 WIB',
        'iso_utc': '2026-10-21T03:00:00.000Z',
        'custom_keyword': 'Panduan Pendaftaran Tes TOEIC Online Resmi ETS 2026',
        'headline': 'CARA DAFTAR TOEIC ONLINE!',
        'subheadline': 'Registrasi Cepat, Pilih Jadwal Fleksibel & Hasil Instan Berlisensi ETS!',
        'bullets': [
            'Pilih Jadwal Tes Online Kapan Saja dari Rumah',
            'Sertifikat Resmi Berlisensi ETS Lengkap Barcode',
            'Hasil Skor Akurat Diakui BUMN & Global Company',
            'Bimbingan CS Responsif Siap Dampingi Sampai Tes Selesai'
        ],
        'cta': 'Amankan slot tes online resmimu sekarang di osee.co.id!'
    },
    {
        'workspace': 'osee.co.id',
        'date_wib': 'Thursday, 22 October 2026 10:00 WIB',
        'iso_utc': '2026-10-22T03:00:00.000Z',
        'custom_keyword': 'Syarat Skor TOEIC Lolos Bank Mandiri BRI BNI 2026',
        'headline': 'KARIR PERBANKAN & BUMN!',
        'subheadline': 'Standar Nilai TOEIC Masuk Sektor Perbankan & Lembaga Keuangan',
        'bullets': [
            'Bank Mandiri, BRI, BNI: Target Skor TOEIC 650+',
            'Bank Indonesia & OJK: Target Skor TOEIC 750+',
            'Multinational Financial Office: Target TOEIC 800+',
            'Sertifikat Resmi Diakui Seluruh Institusi Finansial'
        ],
        'cta': 'Raih sertifikat resmi berlisensi ETS untuk lolos seleksi bank di osee.co.id!'
    },
    {
        'workspace': 'osee.co.id',
        'date_wib': 'Friday, 23 October 2026 10:00 WIB',
        'iso_utc': '2026-10-23T03:00:00.000Z',
        'custom_keyword': 'Kenapa HRD BUMN & Multinasional Mengutamakan TOEIC',
        'headline': 'KENAPA HRD PILIH TOEIC?',
        'subheadline': 'Alasan Utama Perusahaan Multinasional Wajibkan Sertifikasi TOEIC',
        'bullets': [
            'Mengukur Kemahiran Komunikasi Kerja Nyata di Kantor',
            'Standar Internasional Resmi Berlaku di 160 Negara',
            'Syarat Mutlak Penugasan Proyek & Dinas Luar Negeri',
            'Meningkatkan Peluang Lolos Administrasi Hingga 90%'
        ],
        'cta': 'Pastikan portofolio kariermu terverifikasi sertifikat resmi di osee.co.id!'
    },
    {
        'workspace': 'osee.co.id',
        'date_wib': 'Saturday, 24 October 2026 10:00 WIB',
        'iso_utc': '2026-10-24T03:00:00.000Z',
        'custom_keyword': 'Trik Manajemen Waktu Sesi Reading Comprehension TOEIC',
        'headline': 'TRIK READING TOEIC!',
        'subheadline': 'Kuasai 100 Soal Reading Tanpa Kehabisan Waktu di Akhir Tes',
        'bullets': [
            'Baca Pertanyaan Terlebih Dahulu Sebelum Teks Panjang',
            'Gunakan Teknik Skimming Cepat di Dokumen Ganda',
            'Batasi Maksimal 60 Detik untuk Setiap Soal Reading',
            'Fokus Eliminasi Opsi Menjebak di Incomplete Sentences'
        ],
        'cta': 'Uji kesiapan tesmu dengan tes prediksi & tes resmi di osee.co.id!'
    },
    {
        'workspace': 'osee.co.id',
        'date_wib': 'Sunday, 25 October 2026 10:00 WIB',
        'iso_utc': '2026-10-25T03:00:00.000Z',
        'custom_keyword': 'Kenaikan Gaji dan Promosi Jabatan dengan Skor TOEIC 750+',
        'headline': 'TOEIC UNTUK PROMOSI KARIR!',
        'subheadline': 'Buka Peluang Kenaikan Gaji & Posisi Strategis di Perusahaan',
        'bullets': [
            'Kenaikan Grade Gaji & Tunjangan Performance Perusahaan',
            'Prioritas Penugasan Proyek Strategis Internasional',
            'Peluang Naik Posisi Manajerial & Management Trainee',
            'Bukti Otentik Kemampuan Negosiasi Bahasa Inggris Bisnis'
        ],
        'cta': 'Daftarkan diri sekarang dan tingkatkan jenjang kariermu bersama osee.co.id!'
    },

    # ==================== ONE STOP ENGLISH EDUCATION (15:00 WIB) ====================
    {
        'workspace': 'one-stop-english-education',
        'date_wib': 'Wednesday, 21 October 2026 15:00 WIB',
        'iso_utc': '2026-10-21T08:00:00.000Z',
        'custom_keyword': 'Passing Grade Skor TOEFL ITP Beasiswa S2 S3 2026',
        'headline': 'SYARAT TOEFL BEASISWA 2026!',
        'subheadline': 'Standar Minimal Skor TOEFL ITP untuk Lolos Seleksi Administrasi',
        'bullets': [
            'S2 Magister Dalam Negeri: Minimal Skor TOEFL ITP 500-550',
            'S3 Doktoral: Target Skor TOEFL ITP 530-580 (CEFR C1)',
            'Wajib Format ETS Official Score Report Resmi',
            'Barcode Validasi Legalitas Terdaftar di Sistem Resmi'
        ],
        'cta': 'Amankan sertifikat TOEFL ITP resmi berlisensi ETS di One Stop English Education!'
    },
    {
        'workspace': 'one-stop-english-education',
        'date_wib': 'Thursday, 22 October 2026 15:00 WIB',
        'iso_utc': '2026-10-22T08:00:00.000Z',
        'custom_keyword': 'Perbedaan TOEFL ITP vs TOEFL iBT untuk Beasiswa & Kampus',
        'headline': 'BEDA TOEFL ITP VS iBT!',
        'subheadline': 'Kenali Perbedaan Format & Kegunaan Agar Tidak Salah Ambil Tes',
        'bullets': [
            'TOEFL ITP: 140 Soal (Skor 310-677) Syarat Kampus & Beasiswa DN',
            'TOEFL iBT: 4 Skill (Skor 0-120) Pendaftaran Kampus Global & LN',
            'ITP Pilihan Efisien & Terjangkau untuk LPDP & BUMN',
            'Konsultasi Gratis Pemilihan Jenis Tes Sesuai Targetmu'
        ],
        'cta': 'Konsultasikan kebutuhan tes bahasa Inggrismu di One Stop English Education!'
    },
    {
        'workspace': 'one-stop-english-education',
        'date_wib': 'Friday, 23 October 2026 15:00 WIB',
        'iso_utc': '2026-10-23T08:00:00.000Z',
        'custom_keyword': 'Target Skor TOEFL Beasiswa Top Dunia Fulbright Chevening DAAD',
        'headline': 'BURU BEASISWA DUNIA 2027!',
        'subheadline': 'Daftar Kampus Impian & Target Sertifikat Bahasa yang Dibutuhkan',
        'bullets': [
            'Fulbright USA: Syarat TOEFL ITP 550+ / iBT 80+',
            'Chevening UK: Target Aman Unconditional Offer',
            'DAAD Jerman: TOEFL ITP 550+ untuk Program Riset',
            'Persiapan Matang 6 Bulan Menuju Pembukaan Portal Resmi'
        ],
        'cta': 'Mulai persiapan tes online resmi berlisensi ETS di One Stop English Education!'
    },
    {
        'workspace': 'one-stop-english-education',
        'date_wib': 'Saturday, 24 October 2026 15:00 WIB',
        'iso_utc': '2026-10-24T08:00:00.000Z',
        'custom_keyword': 'Jadwal Pembukaan Portal Beasiswa Luar Negeri Akhir Tahun 2026',
        'headline': 'BEASISWA BUKA AKHIR TAHUN!',
        'subheadline': 'Timeline Pendaftaran Beasiswa Bergengsi S2 & S3 Fully Funded',
        'bullets': [
            'Chevening UK & Fulbright USA Buka Hingga November',
            'DAAD Riset Jerman Buka Periode September - Oktober',
            'Swiss Government Excellence Buka Hingga Desember',
            'Sertifikat TOEFL Resmi ETS Diakui Komite Beasiswa'
        ],
        'cta': 'Amankan sertifikat TOEFL resmi sebelum pendaftaran ditutup di One Stop English Education!'
    },
    {
        'workspace': 'one-stop-english-education',
        'date_wib': 'Sunday, 25 October 2026 15:00 WIB',
        'iso_utc': '2026-10-25T08:00:00.000Z',
        'custom_keyword': 'Strategi Kilat Manajemen Waktu Ujian TOEFL ITP 115 Menit',
        'headline': 'MANAJEMEN WAKTU TOEFL!',
        'subheadline': 'Taktik Menjawab 140 Soal TOEFL ITP dengan Akurasi Tinggi',
        'bullets': [
            'Listening: 50 Soal (35 Mnt) dengan 12 Detik Jeda Audio',
            'Structure: 40 Soal (25 Mnt) Hanya 37 Detik Per Soal',
            'Reading: 50 Soal (55 Mnt) Alokasi 10 Menit Tiap Passage',
            'Target 550+: Minimal 110 Jawaban Benar dari 140 Soal'
        ],
        'cta': 'Daftar tes online resmi TOEFL ITP dengan hasil cepat di One Stop English Education!'
    },

    # ==================== OSEE DIGITAL (19:00 WIB) ====================
    {
        'workspace': 'osee-digital',
        'date_wib': 'Wednesday, 21 October 2026 19:00 WIB',
        'iso_utc': '2026-10-21T12:00:00.000Z',
        'custom_keyword': 'Sistem ERP Central Kitchen dan POS Multi-Outlet Anti Selisih',
        'headline': 'KONTROL DAPUR PUSAT ANTI SELISIH!',
        'subheadline': 'Otomatisasi Distribusi Bahan Baku dari Dapur Pusat ke Seluruh Cabang',
        'bullets': [
            'Cegah Selisih Pengiriman Bahan Baku ke Cabang',
            'Hilangkan Orderan Manual via Chat yang Rawan Salah',
            'Resi Digital & Barcode Scanner Otomatis Real-Time',
            'Laporan HPP & Sisa Stok Terkalkulasi Otomatis Tanpa Excel'
        ],
        'cta': 'Konsultasikan kebutuhan software custom F&B di oseedigital.id!'
    },
    {
        'workspace': 'osee-digital',
        'date_wib': 'Thursday, 22 October 2026 19:00 WIB',
        'iso_utc': '2026-10-22T12:00:00.000Z',
        'custom_keyword': 'Aplikasi POS Kasir Offline Hybrid Solusi Internet Ritel Lemot',
        'headline': 'POS HYBRID ANTI KONEKSI LEMOT!',
        'subheadline': 'Transaksi Kasir Tetap Lancar 100% Walau Jaringan Offline',
        'bullets': [
            'Fitur Offline-First: Kasir Tetap Buka Tanpa Antrean Macet',
            'Auto-Sync ke Server Cloud Saat Sinyal Pulih',
            'Pencatatan Struk & Pembayaran Non-Tunai Aman Terenkripsi',
            'Cocok untuk Outlet Mall, Booth Event, & Area Sinyal Rendah'
        ],
        'cta': 'Tingkatkan performa kasir tokomu bersama developer oseedigital.id!'
    },
    {
        'workspace': 'osee-digital',
        'date_wib': 'Friday, 23 October 2026 19:00 WIB',
        'iso_utc': '2026-10-23T12:00:00.000Z',
        'custom_keyword': 'Audit Kasir Cloud POS Pencegahan Fraud Selisih Uang Shift',
        'headline': '3 CELAH KEBOCORAN MEJA KASIR!',
        'subheadline': 'Amankan Omset Usaha dengan Sistem Kasir Anti-Fraud Terintegrasi',
        'bullets': [
            'Atasi Selisih Uang Kasir Tiap Pergantian Shift Karyawan',
            'Kunci Otoritas Pembatalan Struk (Void) Tanpa Izin Manajer',
            'Cegah Manipulasi Diskon & Promo Manual di Kasir',
            'Notifikasi Real-time ke HP Owner Tiap Ada Transaksi Khusus'
        ],
        'cta': 'Lindungi omset bisnis ritelmu dengan Cloud POS dari oseedigital.id!'
    },
    {
        'workspace': 'osee-digital',
        'date_wib': 'Saturday, 24 October 2026 19:00 WIB',
        'iso_utc': '2026-10-24T12:00:00.000Z',
        'custom_keyword': 'Custom ERP vs Software SaaS Beli Jadi untuk Bisnis Berkembang',
        'headline': 'FILTER 300 CV DALAM 10 MENIT!',
        'subheadline': 'Otomatisasi Screening HR & Rekrutmen Tanpa Biaya SaaS Selangit',
        'bullets': [
            'Ratusan Chat Lamaran Masuk Otomatis Terkualifikasi di WA',
            'Hemat Waktu HR dari Sortir Berkas Lamaran Manual',
            'Tes Psikotes & Scoring Online Otomatis Masuk Dashboard',
            'Sistem Milik Perusahaan Sendiri Tanpa Biaya Per Akun Pegawai'
        ],
        'cta': 'Bangun sistem rekrutmen & HR custom bisnismu di oseedigital.id!'
    },
    {
        'workspace': 'osee-digital',
        'date_wib': 'Sunday, 25 October 2026 19:00 WIB',
        'iso_utc': '2026-10-25T12:00:00.000Z',
        'custom_keyword': 'Otomatisasi Payroll Absensi GPS dan Slip Gaji WhatsApp 2026',
        'headline': 'HITUNG GAJI 100 STAF 10 MENIT!',
        'subheadline': 'Tinggalkan Rumus Excel Rumit: Otomatisasi Gaji, Lembur, & BPJS',
        'bullets': [
            'Sinkronisasi Presensi GPS Mobile & Verifikasi Wajah',
            'Kalkulasi Otomatis Lembur, BPJS, & PPh 21 Tanpa Salah Hitung',
            '1-Click Multi-Bank Payroll Transfer Otomatis',
            'Kirim Slip Gaji PDF Terenkripsi Langsung ke WhatsApp Karyawan'
        ],
        'cta': 'Coba demo sistem HRIS & Payroll otomatis bersama oseedigital.id!'
    }
]

db = load_generated_db()
print(f"Current DB items before generation: {len(db)}")

created_items = []
used_files_per_ws = {}

for idx, plan in enumerate(five_days_plan):
    ws = plan['workspace']
    if ws not in used_files_per_ws:
        used_files_per_ws[ws] = []

    content_data = {
        'workspace': ws,
        'keyword': plan['custom_keyword'],
        'topic': f"{plan['headline']} - {plan['subheadline']}",
        'headline': plan['headline'],
        'subheadline': plan['subheadline'],
        'bullet_points': plan['bullets'],
        'cta': plan['cta'],
        'wa': '0882-0076-16700' if ws == 'osee.co.id' else ('0859-3487-4469' if ws == 'one-stop-english-education' else '0856-4359-7072'),
        'web': 'osee.co.id' if ws == 'osee.co.id' else ('onestopenglisheducation.com' if ws == 'one-stop-english-education' else 'oseedigital.id'),
        'ig': '@osee.co.id' if ws == 'osee.co.id' else ('@onestopenglisheducation' if ws == 'one-stop-english-education' else '@osee_digital'),
        'hashtags': f"#{ws.replace('.', '').replace('-', '')} #{plan['custom_keyword'].replace(' ', '')[:25]}"
    }

    caption = generate_full_copy(ws, content_data)
    prompt = generate_image_prompt(ws, content_data)
    item_id = f"item_{int(datetime.datetime.now().timestamp() * 1000) + idx * 10}"

    # Resolve topic-matched and gender-alternating visual base
    # Post index for workspace: len(used_files_per_ws[ws])
    ws_idx = len(used_files_per_ws[ws])
    base_path, stamp_footer = resolve_visual_base(
        ws,
        keyword=plan['custom_keyword'],
        topic=f"{plan['headline']} - {plan['subheadline']}",
        index=ws_idx,
        exclude_files=used_files_per_ws[ws]
    )
    used_files_per_ws[ws].append(base_path)

    out_filename = f"{item_id}_{ws.replace('.', '_')}.jpg"
    content_type = 'toeic' if ws == 'osee.co.id' else 'toefl'
    final_img_path = composite_post_image(ws, base_path, content_type=content_type, stamp_footer=stamp_footer, output_filename=out_filename)
    rel_url = f"/outputs/{os.path.basename(final_img_path)}"

    item_record = {
        'id': item_id,
        'workspace': ws,
        'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'keyword': plan['custom_keyword'],
        'content_data': content_data,
        'caption': caption,
        'image_prompt': prompt,
        'image_path': final_img_path,
        'image_url': rel_url,
        'recommended_schedule': {
            'wib_str': plan['date_wib'],
            'iso_utc': plan['iso_utc']
        },
        'status': 'IMAGE_READY'
    }

    db.append(item_record)
    created_items.append({
        'workspace': ws,
        'headline': plan['headline'],
        'date_wib': plan['date_wib'],
        'visual': os.path.basename(base_path),
        'image_url': rel_url,
        'id': item_id
    })
    print(f"[{ws}] {plan['date_wib']} -> {plan['headline']} (Visual: {os.path.basename(base_path)})")

save_generated_db(db)

# Also sync local storage file
local_storage = os.path.join(parent_dir, 'storage', 'generated_items.json')
if os.path.exists(local_storage):
    with open(local_storage, 'w', encoding='utf-8') as f:
        json.dump(db, f, indent=2, ensure_ascii=False)

print(f"\nSuccessfully generated {len(created_items)} contents across 5 days (21-25 Oct 2026)!")
