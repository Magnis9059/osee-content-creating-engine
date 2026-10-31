import os
import sys
import json
import time
from datetime import datetime

# Set working directory to project root
BASE_DIR = r"C:\Users\Lenovo\.gemini\antigravity\scratch\osee-content-studio-app"
os.chdir(BASE_DIR)
sys.path.insert(0, BASE_DIR)

from engine.image_pipeline import composite_post_image, resolve_visual_base, VISUAL_CATALOG
import app

# 1. 17 Strategic Content Concepts for osee.co.id (November 2026)
OSEE_CO_TOPICS = [
    {
        "keyword": "Pendaftaran Resmi TOEIC Online November 2026",
        "topic": "JADWAL TES TOEIC NOVEMBER 2026! - Amankan Sertifikat Resmi ETS untuk Syarat Karir BUMN & Global",
        "headline": "JADWAL TES TOEIC NOVEMBER 2026!",
        "subheadline": "Amankan Sertifikat Resmi ETS untuk Syarat Karir BUMN & Global",
        "bullet_points": [
            "Tes 100% Online dari Rumah (Remote Proctoring Resmi ETS)",
            "Score Report Resmi Berlisensi Diakui Nasional & Multinasional",
            "Pilihan Sesi Jumat Pagi & Siang Setiap Pekan",
            "Hasil Cepat & Terverifikasi Barcode Validitas Global"
        ],
        "cta": "Daftar tes TOEIC resmi periode November 2026 sekarang di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #TOEICOfficial #TesTOEICOnline #KarirBUMN2026"
    },
    {
        "keyword": "Syarat Skor TOEIC Rekrutmen BUMN & Perbankan",
        "topic": "STANDAR SKOR TOEIC BUMN 2026! - Lolos Screening Dokumen Bank Mandiri, Telkom, & Pertamina",
        "headline": "STANDAR SKOR TOEIC BUMN 2026!",
        "subheadline": "Lolos Screening Dokumen Bank Mandiri, Telkom, & Pertamina",
        "bullet_points": [
            "Minimal Skor 600-750 untuk Posisi Management Trainee (MT)",
            "Validitas Sertifikat Resmi ETS Tanpa Khawatir Tereliminasi Administrasi",
            "Uji Kemampuan Workplace English Relevan Kebutuhan Korporasi",
            "Jalur Cepat Verifikasi Dokumen Tanpa Perlu Tes Ulang"
        ],
        "cta": "Cek skor TOEIC targetmu dan amankan jadwal ujian di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #RekrutmenBUMN #BUMN2026 #SkorTOEIC"
    },
    {
        "keyword": "Perbedaan TOEIC vs TOEFL Rekrutmen Kerja",
        "topic": "TOEIC VS TOEFL UNTUK KERJA! - Kenapa HRD Multinasional Lebih Prioritaskan Skor TOEIC?",
        "headline": "TOEIC VS TOEFL UNTUK KERJA!",
        "subheadline": "Kenapa HRD Multinasional Lebih Prioritaskan Skor TOEIC?",
        "bullet_points": [
            "Fokus Tes Komunikasi Bisnis & Lingkungan Kerja Nyata",
            "Format Soal Praktikal: Email Kantor, Rapat, & Negosiasi",
            "Diterima di Lebih dari 160 Negara & 14.000 Organisasi Dunia",
            "Biaya Tes Lebih Terjangkau dengan Manfaat Karir Maksimal"
        ],
        "cta": "Konsultasikan kebutuhan sertifikasi bahasa Inggrismu di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #TOEICvsTOEFL #WorkplaceEnglish #TipsKarir"
    },
    {
        "keyword": "Tips Listening Part 1 TOEIC Photographs",
        "topic": "TRIK JAWAB PART 1 TOEIC! - Raih Skor Maksimal 100% pada Sesi Foto Listening",
        "headline": "TRIK JAWAB PART 1 TOEIC!",
        "subheadline": "Raih Skor Maksimal 100% pada Sesi Foto Listening",
        "bullet_points": [
            "Analisis Subjek, Tindakan (Action Verb), & Lokasi dalam 3 Detik",
            "Waspadai Distractor: Kata dengan Bunyi Mirip (Similar Sounds)",
            "Perhatikan Tenses: Continuous vs Passive Voice pada Objek Gambar",
            "Eliminasi Jawaban yang Terlalu Spesifik atau Mengasumsikan Hal Tak Terlihat"
        ],
        "cta": "Ikuti panduan & simulasi tes TOEIC terbaik hanya di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #TipsTOEIC #BelajarTOEIC #ListeningTest"
    },
    {
        "keyword": "TOEIC untuk Promosi Jabatan & Kenaikan Karir",
        "topic": "SYARAT NAIK JABATAN MANAGER! - Mengapa Perusahaan Wajibkan Sertifikasi Bahasa Inggris Resmi",
        "headline": "SYARAT NAIK JABATAN MANAGER!",
        "subheadline": "Mengapa Perusahaan Wajibkan Sertifikasi Bahasa Inggris Resmi",
        "bullet_points": [
            "Kriteria Mutlak untuk Ekspansi Pasar Regional & Global",
            "Bukti Profesionalisme dalam Memimpin Komunikasi Lintas Negara",
            "Peluang Penugasan Luar Negeri (Expatriate Assignment)",
            "Nilai Tambah saat Negosiasi Kompensasi & Promosi Tahunan"
        ],
        "cta": "Upgrade kualifikasi profesionalmu bersama tes resmi osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #PromosiKarir #CorporateTraining #TOEICManager"
    },
    {
        "keyword": "Jadwal TOEFL ITP November 2026 Online",
        "topic": "JADWAL TOEFL ITP NOVEMBER 2026! - Sesi Fleksibel 09.30, 13.30 & 16.30 WIB Resmi ETS",
        "headline": "JADWAL TOEFL ITP NOVEMBER!",
        "subheadline": "Sesi Fleksibel 09.30, 13.30 & 16.30 WIB Resmi ETS",
        "bullet_points": [
            "Pilihan Jadwal Tes Intensif Hampir Setiap Hari Kerja & Akhir Pekan",
            "Sistem Remote Proctoring Aman dengan Sertifikat Resmi Berbarcode",
            "Unofficial Score Report Langsung Muncul Selesai Ujian",
            "Cocok untuk Keperluan Sidang Kuliah, BPI, & Beasiswa Dalam Negeri"
        ],
        "cta": "Amankan kursi ujian TOEFL ITP November 2026 di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #TOEFLITPOfficial #JadwalTOEFL #UjianOnline"
    },
    {
        "keyword": "Manajemen Waktu Reading Section TOEIC",
        "topic": "JANGAN KEHABISAN WAKTU READING! - Alokasi Menit Ideal untuk 100 Soal Part 5, 6, & 7",
        "headline": "JANGAN KEHABISAN WAKTU READING!",
        "subheadline": "Alokasi Menit Ideal untuk 100 Soal Part 5, 6, & 7",
        "bullet_points": [
            "Part 5 Incomplete Sentences: Maksimal 30 Detik per Soal",
            "Part 6 Text Completion: Selesaikan 16 Soal dalam 8 Menit",
            "Part 7 Reading Passages: Sisakan Minimal 55 Menit Penuh",
            "Terapkan Teknik Skimming & Scanning Kata Kunci pada Pertanyaan Dulu"
        ],
        "cta": "Pelajari strategi tes dan jadwalkan ujian resmi di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #ReadingTOEIC #TimeManagement #StrategiTOEIC"
    },
    {
        "keyword": "Karier FMCG & Multinasional 2026",
        "topic": "LOLOS REKRUTMEN FMCG GLOBAL! - Standar Bahasa Inggris Kerja di Unilever, P&G, & Nestle",
        "headline": "LOLOS REKRUTMEN FMCG GLOBAL!",
        "subheadline": "Standar Bahasa Inggris Kerja di Unilever, P&G, & Nestle",
        "bullet_points": [
            "Kemampuan Menghadapi English Focus Group Discussion (FGD)",
            "Sertifikat TOEIC Resmi Membuktikan Kesiapan Kolaborasi Global",
            "Penilaian Tingkat Fluency pada Komunikasi Rantai Pasok & Marketing",
            "Dukungan Penuh Administrasi Rekrutmen dengan Sertifikat Berlisensi"
        ],
        "cta": "Buktikan kesiapan karir internasionalmu lewat tes osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #KarirFMCG #KerjaMultinasional #WorkplaceEnglish"
    },
    {
        "keyword": "Kosakata Bisnis Sering Keluar di TOEIC",
        "topic": "10 VOCABULARY BISNIS WAJIB! - Kata Formal yang Selalu Muncul di Soal Ujian TOEIC",
        "headline": "10 VOCABULARY BISNIS WAJIB!",
        "subheadline": "Kata Formal yang Selalu Muncul di Soal Ujian TOEIC",
        "bullet_points": [
            "Implement, Feasible, Contingency, Restructure, & Acquisition",
            "Pahami Konteks Surat Bisnis, Memo Internal, & Kontrak Perjanjian",
            "Perhatikan Perubahan Bentuk Kata: Noun, Verb, Adjective, & Adverb",
            "Hindari Arti Harfiah: Pahami Makna Idiomatik dalam Dunia Kerja"
        ],
        "cta": "Tingkatkan penguasaan kosa kata bisnismu di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #VocabTOEIC #EnglishVocab #PersiapanUjian"
    },
    {
        "keyword": "Validitas Sertifikat Resmi ETS Online",
        "topic": "HATI-HATI SERTIFIKAT PALSU! - Cara Cek Keaslian Sertifikat Bahasa Inggris Berlisensi ETS",
        "headline": "HATI-HATI SERTIFIKAT PALSU!",
        "subheadline": "Cara Cek Keaslian Sertifikat Bahasa Inggris Berlisensi ETS",
        "bullet_points": [
            "Memiliki QR Code Resmi yang Terhubung Langsung ke Sistem Validasi ETS",
            "Tercantum Nomor Registrasi Unik & Watermark Pengaman Khusus",
            "Diakui Penuh oleh Kementerian, Instansi BUMN, & Lembaga Internasional",
            "Osee.co.id Menjamin 100% Sertifikasi Resmi Asli Berlisensi"
        ],
        "cta": "Ambil tes bergaransi keaslian resmi hanya di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #SertifikatResmi #ETSAuthorized #KeaslianDokumen"
    },
    {
        "keyword": "Persiapan Teknis Ujian Online Remote Proctoring",
        "topic": "CHECKLIST TES ONLINE DARI RUMAH! - Pastikan Laptop & Jaringan Siap 100% Tanpa Kendala",
        "headline": "CHECKLIST TES ONLINE!",
        "subheadline": "Pastikan Laptop & Jaringan Siap 100% Tanpa Kendala",
        "bullet_points": [
            "Koneksi Internet Stabil Minimal 10 Mbps (Disarankan Menggunakan LAN/Wi-Fi Pribadi)",
            "Webcam & Mikrofon Eksternal/Internal Berfungsi Jernih untuk Pengawasan",
            "Ruangan Tenang, Tertutup, & Bebas dari Gangguan Orang Lain",
            "Siapkan Kartu Identitas Asli (KTP/Paspor) Sesuai Data Registrasi"
        ],
        "cta": "Panduan teknis lengkap & pendaftaran tes di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #RemoteProctoring #TipsTesOnline #ChecklistUjian"
    },
    {
        "keyword": "Syarat Bahasa Inggris Program MT Management Trainee",
        "topic": "LOLOS TAHAP SCREENING MT 2026! - Kunci Sukses Menembus Program Unggulan Perusahaan",
        "headline": "LOLOS TAHAP SCREENING MT!",
        "subheadline": "Kunci Sukses Menembus Program Unggulan Perusahaan",
        "bullet_points": [
            "Management Trainee Mewajibkan Komunikasi Aktif Bahasa Inggris",
            "Sertifikat TOEIC Menjadi Nilai Plus Penentu Kelulusan Administrasi",
            "Kemampuan Mempresentasikan Ide Bisnis dengan Percaya Diri",
            "Jadikan Profil LinkedIn & CV-mu Unggul Bersama Sertifikasi Resmi"
        ],
        "cta": "Persiapkan sertifikasi bahasa Inggrismu bersama osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #ManagementTrainee #MT2026 #KarirMasaDepan"
    },
    {
        "keyword": "Strategi Part 3 & 4 Listening TOEIC Conversations",
        "topic": "BEDAH SOAL PERCAKAPAN TOEIC! - Trik Menjawab Soal Sebelum Audio Selesai Diputar",
        "headline": "BEDAH SOAL PERCAKAPAN TOEIC!",
        "subheadline": "Trik Menjawab Soal Sebelum Audio Selesai Diputar",
        "bullet_points": [
            "Baca 3 Pertanyaan & Pilihan Jawaban Terlebih Dahulu (Previewing)",
            "Identifikasi Siapa Pembicara: Rekan Kerja, Customer, atau Vendor",
            "Catat Detail Spesifik: Angka, Jadwal, Permintaan Bantuan, & Lokasi",
            "Segera Jawab Saat Narator Membacakan Soal agar Siap untuk Dialog Berikutnya"
        ],
        "cta": "Trik lengkap & jadwal tes resmi tersedia di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #ListeningStrategy #TipsUjian #TOEICOfficial"
    },
    {
        "keyword": "Sertifikasi Bahasa Inggris BUMN Migas & Konstruksi",
        "topic": "STANDAR BAHASA INDUSTRI TEKNIK! - Relevansi Skor TOEIC di Sektor EPC, Migas & Konstruksi",
        "headline": "STANDAR BAHASA INDUSTRI TEKNIK!",
        "subheadline": "Relevansi Skor TOEIC di Sektor EPC, Migas & Konstruksi",
        "bullet_points": [
            "Standar Keselamatan Kerja & Prosedur Operasional Berstandar Internasional",
            "Komunikasi Efektif dengan Kontraktor & Konsultan Lintas Negara",
            "Membaca Manual Teknis, Gambar Kerja, & Kontrak Pengadaan Asing",
            "Sertifikat TOEIC Menjamin Kompetensi Lapangan yang Relevan"
        ],
        "cta": "Daftar ujian sertifikasi teknik & profesional di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #TeknikMigas #IndustriKonstruksi #TOEICTeknik"
    },
    {
        "keyword": "Perbedaan Skor TOEIC Listening vs Reading",
        "topic": "SEIMBANGKAN SKOR TOEIC-MU! - Tips Menghindari Kesenjangan Nilai Listening & Reading",
        "headline": "SEIMBANGKAN SKOR TOEIC-MU!",
        "subheadline": "Tips Menghindari Kesenjangan Nilai Listening & Reading",
        "bullet_points": [
            "Banyak Peserta Memiliki Skor Listening Tinggi namun Reading Tertinggal",
            "Perkuat Pemahaman Tata Bahasa Struktur Kalimat Formal (Part 5)",
            "Latih Daya Konsentrasi Membaca Artikel Panjang Tanpa Jeda (Part 7)",
            "Targetkan Skor Seimbang 400+ pada Masing-Masing Sesi untuk Hasil Optimal"
        ],
        "cta": "Konsultasi simulasi tes resmi di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #SkorSeimbang #TargetTOEIC #BelajarBahasa"
    },
    {
        "keyword": "Sertifikat Cepat Resmi untuk Deadline Kerja",
        "topic": "DEADLINE BERKAS SUDAH DEKAT? - Dapatkan Hasil Ujian Cepat Resmi Diakui Instansi",
        "headline": "DEADLINE BERKAS SUDAH DEKAT?",
        "subheadline": "Dapatkan Hasil Ujian Cepat Resmi Diakui Instansi",
        "bullet_points": [
            "Unofficial Score Report Langsung Tampil Begitu Anda Menekan Tombol Submit",
            "Proses Penerbitan Sertifikat Fisik & Digital Cepat dan Terpercaya",
            "Layanan Customer Support Siap Membantu Kebutuhan Mendesak Rekrutmen",
            "Jangan Sampai Terlambat Upload Persyaratan Administrasi Karirmu"
        ],
        "cta": "Amankan sesi tes tercepat sekarang juga di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #SolusiDeadline #SertifikatCepat #TesResmi"
    },
    {
        "keyword": "Rencana Karir Tahun 2027 Persiapan Bahasa",
        "topic": "SIAPKAN ROADMAP KARIR 2027! - Mulai Langkah Pertama dengan Validasi Kemampuan Bahasa",
        "headline": "SIAPKAN ROADMAP KARIR 2027!",
        "subheadline": "Mulai Langkah Pertama dengan Validasi Kemampuan Bahasa",
        "bullet_points": [
            "Persaingan Pasar Tenaga Kerja Global Semakin Menuntut Bukti Terukur",
            "Sertifikat Berlisensi Berlaku Selama 2 Tahun Penuh Sejak Tanggal Tes",
            "Peluang Lebih Terbuka Lebar untuk Beasiswa, Kerja Remote, & Korporat",
            "Investasi Terbaik untuk Nilai Jual Profesional Jangka Panjang"
        ],
        "cta": "Wujudkan resolusi karirmu bersama tes resmi di osee.co.id!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@osee.co.id",
        "hashtags": "#oseecoid #RoadmapKarir #InvestasiLeherKeAtas #KarierGlobal"
    }
]

# 2. 18 Strategic Content Concepts for one-stop-english-education (November 2026)
ONESTOP_TOPICS = [
    {
        "keyword": "Syarat TOEFL Beasiswa LPDP Tahap 1 2027",
        "topic": "SYARAT TOEFL LPDP 2027! - Cek Skor Minimal Jalur Reguler, Afirmasi, & PTUD",
        "headline": "SYARAT TOEFL LPDP 2027!",
        "subheadline": "Cek Skor Minimal Jalur Reguler, Afirmasi, & PTUD",
        "bullet_points": [
            "Magister Dalam Negeri: Minimal Skor TOEFL ITP 500 / iBT 61",
            "Magister Luar Negeri: Minimal Skor TOEFL iBT 80 / IELTS 6.5",
            "Jalur Afirmasi & Daerah 3T: Kelonggaran Skor TOEFL ITP 450",
            "Siapkan Sertifikat Resmi ETS Jauh Hari Sebelum Pembukaan Portal Pendaftaran"
        ],
        "cta": "Persiapkan target skor beasiswamu bersama One Stop English Education!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #LPDP2027 #BeasiswaLPDP #SyaratTOEFL"
    },
    {
        "keyword": "Perbedaan TOEFL ITP vs TOEFL iBT Kuliah Luar Negeri",
        "topic": "BEDA TOEFL ITP VS iBT! - Panduan Tepat Memilih Jenis Tes Sesuai Kampus Impian",
        "headline": "BEDA TOEFL ITP VS iBT!",
        "subheadline": "Panduan Tepat Memilih Jenis Tes Sesuai Kampus Impian",
        "bullet_points": [
            "TOEFL ITP: Listening, Structure, & Reading (Pilihan Utama Kampus Dalam Negeri)",
            "TOEFL iBT: Meliputi Speaking & Writing Terintegrasi (Standar Global Luar Negeri)",
            "Biaya & Format: ITP Berbasis Kertas/Digital 2 Jam; iBT Berbasis Internet Global",
            "Pastikan Persyaratan Kampus Tujuan Sebelum Memutuskan Jenis Ujian"
        ],
        "cta": "Konsultasikan pilihan tes beasiswamu bersama mentor berpengalaman!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #TOEFLITP #TOEFLiBT #KuliahLuarNegeri"
    },
    {
        "keyword": "Target Skor Beasiswa Luar Negeri 2027",
        "topic": "TARGET SKOR BEASISWA DUNIA! - AAS, Chevening, MEXT, & Fulbright Scholarship",
        "headline": "TARGET SKOR BEASISWA DUNIA!",
        "subheadline": "AAS, Chevening, MEXT, & Fulbright Scholarship",
        "bullet_points": [
            "Australia Awards Scholarship (AAS): Skor IELTS 6.5 / TOEFL iBT 84",
            "Chevening UK: Standar Kemampuan Bahasa Inggris Kuat untuk Studi Magister 1 Tahun",
            "MEXT Jepang: Pilihan Jalur Riset dengan Dukungan TOEFL ITP / iBT",
            "Fulbright USA: Wajib Sertifikasi Internasional Resmi untuk Seleksi Ketat"
        ],
        "cta": "Mulai persiapan dokumen & les privat intensif bersama kami!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #BeasiswaDunia #AAS2027 #Chevening"
    },
    {
        "keyword": "Beasiswa Buka Akhir Tahun 2026",
        "topic": "BEASISWA BUKA AKHIR TAHUN! - Daftar Program Intake 2027 yang Wajib Kamu Catat",
        "headline": "BEASISWA BUKA AKHIR TAHUN!",
        "subheadline": "Daftar Program Intake 2027 yang Wajib Kamu Catat",
        "bullet_points": [
            "Beasiswa Pemerintah Hungaria (Stipendium Hungaricum) Deadline Awal Tahun",
            "Turkiye Burslari Scholarship untuk Jenjang S1, S2, & S3 Gratis Penuh",
            "Beasiswa Pemerintah Perancis (France Excellence) untuk Program Master",
            "Kunci Utama Lolos Tahap Pertama: Kesiapan Sertifikat Bahasa Inggris Resmi"
        ],
        "cta": "Amankan sertifikat tes resmimu sekarang sebelum kuota beasiswa ditutup!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #InfoBeasiswa #BeasiswaS2 #ScholarshipHunting"
    },
    {
        "keyword": "Bedah Format Soal TOEFL ITP Structure",
        "topic": "TAKTIK STRUCTURE TOEFL ITP! - Selesaikan 40 Soal Tata Bahasa Tanpa Salah Pola",
        "headline": "TAKTIK STRUCTURE TOEFL ITP!",
        "subheadline": "Selesaikan 40 Soal Tata Bahasa Tanpa Salah Pola",
        "bullet_points": [
            "Identifikasi Subjek & Kata Kerja Utama (Subject-Verb Agreement) Pertama Kali",
            "Kuasai Kalimat Majemuk: Connector, Adverb Clause, & Adjective Clause",
            "Waspadai Inversion: Pembalikan Subjek & Kata Kerja Setelah Kata Negatif",
            "Sesi Written Expression: Cari Kesalahan Paralelisme & Bentuk Kata Sifat"
        ],
        "cta": "Kuasai rumus cepat Structure bersama One Stop English Education!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #StructureTOEFL #TrikTOEFL #GrammarMastery"
    },
    {
        "keyword": "Jadwal Resmi Tes TOEFL ITP Periode November",
        "topic": "JADWAL TOEFL ITP NOVEMBER! - Tes Resmi Bersertifikat ETS dari Rumah",
        "headline": "JADWAL TOEFL ITP NOVEMBER!",
        "subheadline": "Tes Resmi Bersertifikat ETS dari Rumah",
        "bullet_points": [
            "Pelaksanaan Tes Online Remote Proctoring Bebas Ribet",
            "Tersedia Sesi Pagi 09.30 WIB, Siang 13.30 WIB, dan Sore 16.30 WIB",
            "Unofficial Student Score Report Otomatis Keluar Setelah Ujian",
            "Official Score Report Berlisensi Resmi ETS Dikirimkan Tepat Waktu"
        ],
        "cta": "Pilih jadwal tes TOEFL ITP November pilihanmu di website kami!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #JadwalTOEFL #TesBahasaInggris #SertifikasiResmi"
    },
    {
        "keyword": "Kesalahan Fatal Belajar TOEFL Pemula",
        "topic": "5 KESALAHAN FATAL TOEFL! - Kenapa Belajar Berbulan-bulan Tapi Skor Tetap Mentok?",
        "headline": "5 KESALAHAN FATAL TOEFL!",
        "subheadline": "Kenapa Belajar Berbulan-bulan Tapi Skor Tetap Mentok?",
        "bullet_points": [
            "Terlalu Banyak Menghafal Teori Grammar Tanpa Latihan Soal Berwaktu",
            "Mengabaikan Evaluasi Kesalahan Soal yang Sudah Pernah Dikerjakan",
            "Tidak Terbiasa Mendengarkan Aksen Bahasa Inggris Standar Amerika Utara",
            "Belajar Tanpa Roadmap & Tanpa Mengetahui Titik Kelemahan Utama"
        ],
        "cta": "Dapatkan diagnostic test & bimbingan terarah di One Stop English Education!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #TipsTOEFL #EvaluasiSkor #BelajarEfektif"
    },
    {
        "keyword": "Syarat Bahasa Inggris Sidang Skripsi & Tesis",
        "topic": "SYARAT SIDANG AKHIR KAMPUS! - Lulus Tepat Waktu Tanpa Terganjal TOEFL",
        "headline": "SYARAT SIDANG AKHIR KAMPUS!",
        "subheadline": "Lulus Tepat Waktu Tanpa Terganjal TOEFL",
        "bullet_points": [
            "Mayoritas PTN & PTS Mewajibkan Skor TOEFL ITP Minimal 450 - 500",
            "Jangan Menunggu Semester Akhir untuk Mengambil Ujian Sertifikasi",
            "Sertifikat Resmi ETS Memastikan Validitas di Bagian Akademik Fakultas",
            "Hasil Tes Cepat untuk Memenuhi Tenggat Waktu Yudisium & Wisuda"
        ],
        "cta": "Amankan syarat wisudamu sekarang bersama One Stop English Education!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #SyaratSidang #Wisuda2026 #SkripsiLancar"
    },
    {
        "keyword": "Strategi Listening Part A TOEFL ITP",
        "topic": "TRIK JAWAB LISTENING PART A! - Fokus pada Pembicara Kedua untuk Menemukan Jawaban",
        "headline": "TRIK LISTENING PART A!",
        "subheadline": "Fokus pada Pembicara Kedua untuk Menemukan Jawaban",
        "bullet_points": [
            "Kunci Jawaban Utama 90% Berada pada Kalimat Pembicara Kedua",
            "Cari Pilihan Jawaban yang Merupakan Sinonim (Restatement)",
            "Hindari Pilihan Jawaban yang Mengulang Kata dengan Pelafalan Mirip",
            "Pahami Makna Ungkapan Idiom & Frasa Konversasi Bahasa Inggris Formal"
        ],
        "cta": "Kuasai teknik listening bersama modul lengkap One Stop English Education!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #ListeningTOEFL #TrikListening #SkorTinggi"
    },
    {
        "keyword": "Persiapan Essay & Motivation Letter Beasiswa",
        "topic": "KUNCI ESSAY BEASISWA DILIRIK! - Struktur Penulisan Akademis Berstandar Internasional",
        "headline": "KUNCI ESSAY BEASISWA DILIRIK!",
        "subheadline": "Struktur Penulisan Akademis Berstandar Internasional",
        "bullet_points": [
            "Terapkan Metode STAR (Situation, Task, Action, Result) pada Cerita Pengalaman",
            "Hubungkan Rencana Riset dengan Kontribusi Konkret bagi Pembangunan Indonesia",
            "Gunakan Tata Bahasa Formal Akademik Bebas Slang & Istilah Informal",
            "Sertakan Bukti Penguasaan Bahasa Inggris Kuat dari Sertifikasi Resmi"
        ],
        "cta": "Review essay & persiapkan skor bahasa Inggrismu bersama kami!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #EssayBeasiswa #MotivationLetter #BeasiswaLuarNegeri"
    },
    {
        "keyword": "Manajemen Waktu Reading TOEFL ITP",
        "topic": "TAKLUKKAN 5 BACAAN PANJANG! - Manajemen Waktu 55 Menit Sesi Reading TOEFL",
        "headline": "TAKLUKKAN READING TOEFL!",
        "subheadline": "Manajemen Waktu 55 Menit Sesi Reading TOEFL",
        "bullet_points": [
            "Alokasikan Rata-rata 11 Menit untuk Masing-Masing Passage & Pertanyaannya",
            "Jangan Membaca Seluruh Teks Kata demi Kata: Baca Pertanyaan Terlebih Dahulu",
            "Trik Soal Main Idea: Cek Kalimat Pertama & Terakhir Paragraf Utama",
            "Soal Vocabulary in Context: Cari Clue Kalimat Sebelum & Sesudah Kata Target"
        ],
        "cta": "Latihan soal intensif & jadwalkan tes resmi di One Stop English Education!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #ReadingComprehension #TipsReading #TOEFLPreparation"
    },
    {
        "keyword": "Beasiswa S2 BPI Balai Pembiayaan Pendidikan",
        "topic": "PELUANG BEASISWA BPI 2027! - Pilihan Kuliah Magister & Doktoral Kemendikbudristek",
        "headline": "PELUANG BEASISWA BPI 2027!",
        "subheadline": "Pilihan Kuliah Magister & Doktoral Kemendikbudristek",
        "bullet_points": [
            "Tersedia untuk Dosen, Tenaga Kependidikan, Pelaku Budaya, & Calon Guru",
            "Mendukung Studi Dalam Negeri Maupun Perguruan Tinggi Terbaik Dunia",
            "Sertifikat TOEFL ITP Resmi ETS Diakui Sepenuhnya untuk Pendaftaran",
            "Bebas Biaya Kuliah Penuh Ditambah Tunjangan Hidup Bulanan"
        ],
        "cta": "Siapkan syarat bahasa Inggrismu lebih awal bersama kami!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #BeasiswaBPI #BeasiswaGuru #KuliahGratis"
    },
    {
        "keyword": "Strategi Belajar TOEFL Otodidak vs Kursus",
        "topic": "OTODIDAK VS IKUT KELAS? - Mana yang Lebih Cepat Mencapai Target Skor 550+?",
        "headline": "OTODIDAK VS IKUT KELAS?",
        "subheadline": "Mana yang Lebih Cepat Mencapai Target Skor 550+?",
        "bullet_points": [
            "Otodidak: Fleksibel Namun Sering Tersesat Tanpa Feedback dari Pengajar",
            "Bimbingan Kelas: Mendapat Koreksi Langsung, Trik Pola Soal, & Simulasi Riil",
            "Hemat Waktu: Mencapai Target Skor dalam 4-6 Pekan Dibanding Berbulan-bulan",
            "Akses Modul Soal Terupdate Sesuai Standar Ujian ETS Terbaru"
        ],
        "cta": "Konsultasikan kelas persiapan terbaikmu bersama tim edukasi kami!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #KursusTOEFL #BelajarBahasaInggris #TipsBelajar"
    },
    {
        "keyword": "Kosakata Akademis Academic Word List",
        "topic": "20 KATA ACADEMIC WORD LIST! - Kosakata Tingkat Lanjut yang Sering Muncul di Ujian",
        "headline": "20 KATA ACADEMIC WORD LIST!",
        "subheadline": "Kosakata Tingkat Lanjut yang Sering Muncul di Ujian",
        "bullet_points": [
            "Synthesize, Correlate, Empirical, Paradigmatic, & Phenomenon",
            "Membantu Memahami Teks Ilmiah pada Sesi Reading dengan Mudah",
            "Meningkatkan Kualitas Diksi pada Writing Essay & Interview Beasiswa",
            "Membedakan Nuansa Makna Antara Kata Formal Akademik dan Sehari-hari"
        ],
        "cta": "Perkaya kosa kata akademismu bersama One Stop English Education!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #AcademicWords #EnglishVocab #PersiapanStudi"
    },
    {
        "keyword": "Syarat Sertifikat Bahasa Beasiswa Chevening UK",
        "topic": "BEDAH SYARAT CHEVENING UK! - Peluang Kuliah Gratis di Universitas Top Inggris",
        "headline": "BEDAH SYARAT CHEVENING UK!",
        "subheadline": "Peluang Kuliah Gratis di Universitas Top Inggris",
        "bullet_points": [
            "Program Magister 1 Tahun Penuh Dibiayai Pemerintah Kerajaan Inggris",
            "Fokus pada Kualitas Kepemimpinan (Leadership) & Jejaring Global",
            "Sertifikasi Kemampuan Bahasa Inggris Kuat untuk Memenuhi Syarat LoA Unconditional",
            "Peluang Membangun Karir Internasional di Jantung Kota London & Sekitarnya"
        ],
        "cta": "Wujudkan mimpi kuliah di UK bersama bimbingan bahasa resmi kami!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #CheveningUK #KuliahDiInggris #StudyAbroad"
    },
    {
        "keyword": "Simulasi Tes TOEFL Online Diagnostic Score",
        "topic": "UKUR KEMAMPUAN BAHASAMU! - Pentingnya Diagnostic Test Sebelum Membayar Ujian Resmi",
        "headline": "UKUR KEMAMPUAN BAHASAMU!",
        "subheadline": "Pentingnya Diagnostic Test Sebelum Membayar Ujian Resmi",
        "bullet_points": [
            "Ketahui Prediksi Skor Riil Tanpa Perlu Spekulasi atau Menebak-nebak",
            "Temukan Section Mana yang Memerlukan Peningkatan Terbanyak",
            "Simulasi Waktu Nyata untuk Membiasakan Diri Menghadapi Tekanan Ujian",
            "Hemat Biaya dengan Memastikan Kesiapan Mental Sebelum Tes Berbayar"
        ],
        "cta": "Daftar tes simulasi & evaluasi skor bersama mentor kami!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #DiagnosticTest #SimulasiTOEFL #UjiKemampuan"
    },
    {
        "keyword": "Panduan Pendaftaran Tes Resmi ETS Online",
        "topic": "LANGKAH MUDAH DAFTAR TOEFL! - Panduan Lengkap Reservasi Jadwal Ujian Resmi ETS",
        "headline": "LANGKAH MUDAH DAFTAR TOEFL!",
        "subheadline": "Panduan Lengkap Reservasi Jadwal Ujian Resmi ETS",
        "bullet_points": [
            "Pilih Tanggal & Sesi Waktu Ujian yang Sesuai dengan Kesiapan Jadwalmu",
            "Lengkapi Data Identitas Sesuai KTP/Paspor untuk Sertifikat Resmi",
            "Sistem Pembayaran Instan & Aman dengan Konfirmasi Otomatis",
            "Dapatkan Panduan Instalasi Software Pengawas Remote Proctoring Langsung"
        ],
        "cta": "Reservasi kursi ujian resmimu sekarang di One Stop English Education!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #DaftarTOEFL #UjianResmi #ETSOnline"
    },
    {
        "keyword": "Resolusi Akademik Tahun 2027",
        "topic": "WANGI MASA DEPAN 2027! - Awali Resolusi Studi Lanjut dengan Mengunci Skor TOEFL",
        "headline": "WANGI MASA DEPAN 2027!",
        "subheadline": "Awali Resolusi Studi Lanjut dengan Mengunci Skor TOEFL",
        "bullet_points": [
            "Sertifikat TOEFL Memiliki Masa Berlaku 2 Tahun Penuh Sejak Tanggal Tes",
            "Ambil Tes di Akhir Tahun 2026 untuk Membuka Semua Peluang Intake 2027",
            "Bebas Panik saat Pembukaan Portal Beasiswa di Awal Tahun Mendatang",
            "Fokus Penuh pada Penyusunan Proposal Riset & Pengumpulan Berkas Lainnya"
        ],
        "cta": "Mulai persiapanmu hari ini bersama One Stop English Education!",
        "wa": "0882-0076-16700",
        "web": "osee.co.id",
        "ig": "@onestop.englisheducation",
        "hashtags": "#OneStopEnglish #Resolusi2027 #StudyPlan #BeasiswaImpian"
    }
]

# 3. 17 Strategic Content Concepts for osee-digital (November 2026)
OSEE_DIGITAL_TOPICS = [
    {
        "keyword": "Sistem ERP F&B Manajemen Multi Outlet 2026",
        "topic": "KONTROL 10 OUTLET TANPA PUSING! - ERP Terintegrasi untuk Monitoring Omset & Stok Real-Time",
        "headline": "KONTROL 10 OUTLET TANPA PUSING!",
        "subheadline": "ERP Terintegrasi untuk Monitoring Omset & Stok Real-Time",
        "bullet_points": [
            "Dashboard Terpusat: Pantau Penjualan Seluruh Cabang dari HP Kapan Saja",
            "Otomatisasi Mutasi Bahan Baku Antar Cabang & Gudang Pusat",
            "Laporan Laba Rugi Otomatis per Outlet Tanpa Rekap Excel Manual",
            "Cegah Selisih Kasir & Kebocoran Bahan dengan Sistem Audit Berlapis"
        ],
        "cta": "Konsultasikan arsitektur sistem ERP F&B bisnismu di oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #ERPFnB #ManajemenResto #SistemMultiOutlet"
    },
    {
        "keyword": "Aplikasi Kasir POS Hybrid Offline Online",
        "topic": "POS HYBRID ANTI KONEKSI LEMOT! - Transaksi Kasir Tetap Ngebut Meski Internet Down",
        "headline": "POS HYBRID ANTI LEMOT!",
        "subheadline": "Transaksi Kasir Tetap Ngebut Meski Internet Down",
        "bullet_points": [
            "Teknologi Offline-First: Kasir Tetap Beroperasi Normal Saat Sinyal Hilang",
            "Otomatis Sinkronisasi Data ke Server Cloud Begitu Koneksi Kembali Stabil",
            "Cetak Struk Kilat & Support Integrasi QRIS Statis Maupun Dinamis",
            "Antarmuka Ramah Pengguna: Training Kasir Baru Cukup 15 Menit"
        ],
        "cta": "Upgrade mesin kasir tokomu bersama teknologi handal oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #POSHybrid #AplikasiKasir #SistemKasirResto"
    },
    {
        "keyword": "Celah Kebocoran Kasir Void Nota Diskon",
        "topic": "3 CELAH KEBOCORAN KASIR! - Cara Menghentikan Manipulasi Nota & Diskon Liar",
        "headline": "3 CELAH KEBOCORAN KASIR!",
        "subheadline": "Cara Menghentikan Manipulasi Nota & Diskon Liar",
        "bullet_points": [
            "Modus Void Transaksi Setelah Pelanggan Bayar Tunai",
            "Penerapan Diskon Manual Tanpa Otorisasi Manajer Toko",
            "Sistem Notifikasi Real-Time ke WhatsApp Owner Setiap Ada Void Nota",
            "Kunci Keamanan dengan Otorisasi PIN & Log Audit Terenkripsi"
        ],
        "cta": "Kunci kebocoran omset tokomu dengan sistem POS aman oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #CegahKebocoran #AuditKasir #KeamananResto"
    },
    {
        "keyword": "Otomatisasi Payroll Absensi GPS dan BPJS",
        "topic": "HITUNG GAJI 100 STAF 10 MENIT! - Tinggalkan Excel Rumit: Absensi GPS & Slip Gaji Otomatis",
        "headline": "HITUNG GAJI 100 STAF 10 MENIT!",
        "subheadline": "Tinggalkan Excel Rumit: Absensi GPS & Slip Gaji Otomatis",
        "bullet_points": [
            "Presensi Karyawan via Smartphone dengan Geofencing & Verifikasi Wajah",
            "Kalkulasi Otomatis Lembur, BPJS, Potongan Keterlambatan, & PPh 21",
            "Kirim Slip Gaji PDF Terenkripsi Langsung ke WhatsApp Masing-masing Staf",
            "Integrasi Payroll Multi-Bank untuk Transfer Gaji Massal Sekali Klik"
        ],
        "cta": "Demo gratis sistem HRIS & Payroll otomatis bersama oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #HRISPayroll #AbsensiGPS #AutomasiGaji"
    },
    {
        "keyword": "Integrasi WhatsApp CRM Bot Otomatis 24 Jam",
        "topic": "CS BOT WHATSAPP BALAS 3 DETIK! - Layani Order & Tanya Jawab Pelanggan Nonstop",
        "headline": "CS BOT BALAS 3 DETIK!",
        "subheadline": "Layani Order & Tanya Jawab Pelanggan Nonstop",
        "bullet_points": [
            "Terhubung Official WhatsApp Cloud API dengan Centang Hijau Resmi",
            "Otomatis Kirim Katalog Produk, Reservasi Meja, & Cek Status Pengiriman",
            "Multi-Agent Dashboard: 1 Nomor WhatsApp Digunakan Puluhan Customer Service",
            "Kirim Pesan Promosi Massal (Broadcast) Aman Tanpa Risiko Terblokir"
        ],
        "cta": "Tingkatkan closing rate bisnismu dengan WhatsApp Bot oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #WhatsAppBot #CRMAutomasi #WhatsAppAPI"
    },
    {
        "keyword": "Manajemen Dapur Pusat Central Kitchen SOP Resep",
        "topic": "KONTROL DAPUR PUSAT ANTI SELISIH! - Standardisasi Resep & Distribusi Bahan Baku",
        "headline": "KONTROL DAPUR PUSAT!",
        "subheadline": "Standardisasi Resep & Distribusi Bahan Baku",
        "bullet_points": [
            "Manajemen Bill of Materials (BOM) Presisi: Rasa & Porsi Selalu Konsisten",
            "Pemesanan Bahan Baku (Purchase Order) Otomatis Berdasarkan Batas Reorder Point",
            "Lacak Masa Kedaluwarsa Bahan dengan Sistem FIFO (First In First Out)",
            "Pangkas Food Waste & Biaya Operasional Dapur Hingga 25%"
        ],
        "cta": "Bangun efisiensi dapur pusat F&B bisnismu bersama oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #CentralKitchen #ManajemenDapur #FoodCostControl"
    },
    {
        "keyword": "Screening CV Otomatis HRIS Applicant Tracking",
        "topic": "FILTER 300 CV DALAM 10 MENIT! - Sistem Rekrutmen Otomatis untuk Kru Outlet & Staf",
        "headline": "FILTER 300 CV DALAM 10 MENIT!",
        "subheadline": "Sistem Rekrutmen Otomatis untuk Kru Outlet & Staf",
        "bullet_points": [
            "Form Lamaran Online Terintegrasi Langsung Menyeleksi Kriteria Kualifikasi",
            "Penilaian Otomatis Pengalaman Kerja, Lokasi Domisili, & Ekspektasi Gaji",
            "Jadwalkan Wawancara Massal dengan Undangan Otomatis via WhatsApp",
            "Database Pelamar Tersimpan Rapi Siap Dipanggil Kapan Pun Cabang Baru Dibuka"
        ],
        "cta": "Otomatisasi proses rekrutmen perusahaanmu bersama oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #RekrutmenHRIS #ApplicantTracking #OtomasiHR"
    },
    {
        "keyword": "Custom Software Development vs Aplikasi Jadi",
        "topic": "APLIKASI JADI VS BIKIN CUSTOM? - Mengapa Bisnis Skala Menengah Butuh Custom Software",
        "headline": "APLIKASI JADI VS CUSTOM?",
        "subheadline": "Mengapa Bisnis Skala Menengah Butuh Custom Software",
        "bullet_points": [
            "Aplikasi Template Pasaran Terlalu Kaku dan Tidak Sesuai SOP Khusus Perusahaan",
            "Custom Software Memberikan Kepemilikan Penuh Tanpa Biaya Langganan Mahal per User",
            "Arsitektur Fleksibel: Mudah Dikembangkan Mengikuti Pertumbuhan Cabang Bisnis",
            "Keamanan Data Perusahaan Terjaga Eksklusif di Server Pribadi Anda"
        ],
        "cta": "Diskusikan solusi software kustom terbaik bersama tim oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #CustomSoftware #SoftwareEngineer #SistemInformasi"
    },
    {
        "keyword": "Sistem Loyalitas Member Resto Loyalty Program",
        "topic": "PELANGGAN BALIK LAGI TIAP MINGGU! - Bangun Sistem Poin & Promo Khusus Member",
        "headline": "PELANGGAN BALIK LAGI!",
        "subheadline": "Bangun Sistem Poin & Promo Khusus Member",
        "bullet_points": [
            "Pendaftaran Member Praktis Cukup Pakai Nomor WhatsApp di Meja Kasir",
            "Kumpulkan Poin dari Setiap Transaksi untuk Ditukar Menu Favorit",
            "Kirim Notifikasi Promo Ulang Tahun & Diskon Spesial Otomatis ke HP Pelanggan",
            "Tingkatkan Repeat Order & Customer Lifetime Value Toko Secara Terukur"
        ],
        "cta": "Pasang fitur loyalty program di outlet bisnismu lewat oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #LoyaltyProgram #CRMRetail #MemberResto"
    },
    {
        "keyword": "Integrasi Sistem Pembayaran QRIS Dinamis Otomatis",
        "topic": "QRIS DINAMIS ANTI ANTRI! - Pembayaran Kasir Lebih Cepat & Bebas Salah Nominal",
        "headline": "QRIS DINAMIS ANTI ANTRI!",
        "subheadline": "Pembayaran Kasir Lebih Cepat & Bebas Salah Nominal",
        "bullet_points": [
            "Layar Kasir Menampilkan Kode QR Unik Sesuai Total Tagihan Pelanggan",
            "Pelanggan Tidak Perlu Input Nominal Manual: Cegah Kurang Bayar",
            "Konfirmasi Pembayaran Otomatis Muncul di Layar Kasir dalam 1 Detik",
            "Pencocokan Mutasi Bank (Auto Reconciliation) Tanpa Cek Mutasi Manual"
        ],
        "cta": "Integrasikan kasir outlet dengan QRIS otomatis di oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #QRISDinamis #PembayaranDigital #KasirModern"
    },
    {
        "keyword": "Aplikasi Web Custom Company Profile Berstandar SEO",
        "topic": "WEBSITE BIKIN BRANDING NAIK KELAS! - Website Cepat, Elegan, & Ranking 1 Google",
        "headline": "WEBSITE NAIK KELAS!",
        "subheadline": "Website Cepat, Elegan, & Ranking 1 Google",
        "bullet_points": [
            "Desain Modern Responsif Tampil Sempurna di Smartphone & Laptop",
            "Optimasi SEO On-Page Lengkap untuk Menarik Calon Klien dari Pencarian Organik",
            "Kecepatan Loading Di Bawah 1,5 Detik Memaksimalkan Skor Google PageSpeed",
            "Integrasi Tombol WhatsApp & Form Permintaan Penawaran Otomatis"
        ],
        "cta": "Buat website profesional perusahaanmu sekarang di oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #JasaWebsite #WebDesign #SEOWebsite"
    },
    {
        "keyword": "Manajemen Aset & Peralatan Mesin Toko",
        "topic": "CEGAH MESIN RUSAK MENDADAK! - Sistem Maintenance & Pelacakan Aset Cabang",
        "headline": "CEGAH MESIN RUSAK!",
        "subheadline": "Sistem Maintenance & Pelacakan Aset Cabang",
        "bullet_points": [
            "Label QR Code pada Setiap Mesin Kopi, Chiller, & Perlengkapan Outlet",
            "Jadwal Perawatan Berkala Otomatis Muncul Sebagai Pengingat Teknisi",
            "Catat Riwayat Servis & Biaya Perbaikan Aset untuk Evaluasi Depresiasi",
            "Pastikan Operasional Toko Tidak Terhenti Akibat Kerusakan Peralatan Utama"
        ],
        "cta": "Kelola aset operasional bisnismu lebih rapi bersama oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #ManajemenAset #AssetTracking #PreventiveMaintenance"
    },
    {
        "keyword": "Sistem Monitoring Live Stock Real-Time",
        "topic": "BAHAN HABIS SAAT LAGI RAME? - Pantau Stok Kritis Otomatis Tanpa Nunggu Kasir Lapor",
        "headline": "BAHAN HABIS SAAT RAME?",
        "subheadline": "Pantau Stok Kritis Otomatis Tanpa Nunggu Kasir Lapor",
        "bullet_points": [
            "Sistem Memberikan Warning Saat Persediaan Bahan Baku Menyentuh Batas Minimum",
            "Terhubung Langsung ke Pengurangan Stok Otomatis Setiap Menu Terjual di Kasir",
            "Kirim Notifikasi Pembelian Bahan Langsung ke WhatsApp Purchasing Officer",
            "Hindari Pelanggan Kecewa Karena Menu Favorit Habis Mendadak"
        ],
        "cta": "Kendalikan stok operasional bisnismu bersama oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #LiveStock #KontrolBahan #StokRestoran"
    },
    {
        "keyword": "Sistem Manajemen Dokumen Digital Bebas Kertas",
        "topic": "KANTOR BEBAS KERTAS MENUMPUK! - Arsip Digital Terenkripsi Mudah Dicari dalam 5 Detik",
        "headline": "KANTOR BEBAS KERTAS!",
        "subheadline": "Arsip Digital Terenkripsi Mudah Dicari dalam 5 Detik",
        "bullet_points": [
            "Digitalisasi Dokumen Kontrak, Faktur Pajak, & Nota Pembelian dalam 1 Cloud",
            "Pencarian Pintar Berdasarkan Kategori, Tanggal, Nominal, & Nama Mitra",
            "Tanda Tangan Digital Resmi Terverifikasi Hukum untuk Persetujuan Cepat",
            "Hak Akses Terproteksi: Hanya Staf Berwenang yang Dapat Membuka Dokumen Rahasia"
        ],
        "cta": "Modernisasi sistem arsip kantormu bersama oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #PaperlessOffice #ArsipDigital #DocumentManagement"
    },
    {
        "keyword": "Laporan Keuangan Bisnis Konsolidasi Otomatis",
        "topic": "TUTUP BUKU TANPA LEMBUR! - Laporan Keuangan Konsolidasi Seluruh Unit Bisnis",
        "headline": "TUTUP BUKU TANPA LEMBUR!",
        "subheadline": "Laporan Keuangan Konsolidasi Seluruh Unit Bisnis",
        "bullet_points": [
            "Integrasi Otomatis Data Penjualan, Pembelian Bahan, & Biaya Operasional",
            "Laporan Neraca, Laba Rugi, & Arus Kas Tersaji Real-Time Setiap Saat",
            "Konsolidasi Keuangan Multi-Cabang & Multi-PT Cukup Sekali Klik",
            "Owner Dapat Mengambil Keputusan Strategis Berdasarkan Data Akurat"
        ],
        "cta": "Rancang sistem laporan keuangan otomatis bersama oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #LaporanKeuangan #FinancialDashboard #AkuntansiOtomatis"
    },
    {
        "keyword": "Sistem Reservasi Meja Resto Online Terintegrasi",
        "topic": "BOOKING MEJA TANPA ANTRIAN! - Sistem Reservasi Online Terhubung Langsung ke POS Meja",
        "headline": "BOOKING MEJA TANPA ANTRIAN!",
        "subheadline": "Sistem Reservasi Online Terhubung Langsung ke POS Meja",
        "bullet_points": [
            "Pelanggan Memilih Jam, Tanggal, & Nomor Meja Favorit dari Website",
            "Pembayaran Uang Muka (Down Payment) Otomatis via Transfer/E-Wallet",
            "Notifikasi Pengingat Jadwal Dikirimkan ke WhatsApp Pelanggan H-2 Jam",
            "Status Meja Terupdate Otomatis di Layar Kasir: Cegah Double Booking"
        ],
        "cta": "Pasang sistem reservasi meja canggih untuk restoranmu di oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #TableReservation #BookingOnline #RestoranCanggih"
    },
    {
        "keyword": "Transformasi Digital Bisnis Menuju Tahun 2027",
        "topic": "SIAPKAN BISNISMU HADAPI 2027! - Otomasi Operasional untuk Skalabilitas Tanpa Batas",
        "headline": "SIAPKAN BISNISMU HADAPI 2027!",
        "subheadline": "Otomasi Operasional untuk Skalabilitas Tanpa Batas",
        "bullet_points": [
            "Bisnis yang Bertahan adalah Bisnis yang Memiliki Sistem Operasional Terotomasi",
            "Tinggalkan Ketergantungan pada Pengawasan Manual yang Menghabiskan Waktu Owner",
            "Skalakan Pembukaan Cabang Baru Lebih Cepat Berkat SOP Digital Teruji",
            "Fokuskan Energi Anda pada Ekspansi Bisnis & Inovasi Produk Baru"
        ],
        "cta": "Konsultasikan transformasi digital bisnismu sekarang di oseedigital.id!",
        "wa": "0856-4359-7072",
        "web": "oseedigital.id",
        "ig": "@osee_digital",
        "hashtags": "#oseedigital #TransformasiDigital #AutomasiBisnis #ScaleUpBisnis"
    }
]

def run_monthly_batch():
    print("=== STARTING FULL MONTHLY BATCH GENERATION (NOVEMBER 2026) ===")
    
    # Load database
    db = app.load_generated_db()
    existing_ids = {it.get('id') for it in db}
    print(f"Current DB items before generation: {len(db)}")
    
    workspaces_data = [
        ('osee.co.id', OSEE_CO_TOPICS),
        ('one-stop-english-education', ONESTOP_TOPICS),
        ('osee-digital', OSEE_DIGITAL_TOPICS)
    ]
    
    new_items_count = 0
    total_slots = 0
    
    for ws_key, topics in workspaces_data:
        slots = app.generate_monthly_slots(ws_key, 2026, 11)
        total_slots += len(slots)
        print(f"\nProcessing {ws_key}: {len(slots)} schedule slots in November 2026...")
        
        used_visuals = set()
        
        for idx, slot in enumerate(slots):
            topic_info = topics[idx % len(topics)]
            
            # Resolve visual base with strict gender alternation & topic matching
            visual_path, stamp_footer = resolve_visual_base(
                ws_key,
                keyword=topic_info['keyword'],
                topic=topic_info['topic'],
                index=idx,
                exclude_files=used_visuals
            )
            used_visuals.add(visual_path)
            if len(used_visuals) >= len(VISUAL_CATALOG.get(ws_key, [])):
                used_visuals = set() # Reset when catalog fully exhausted
                
            item_id = f"item_{int(time.time() * 1000)}_{idx}_{ws_key[:4]}"
            time.sleep(0.01) # ensure unique timestamp
            
            # Composite image
            output_filename = f"{item_id}_{ws_key}.jpg"
            output_path = os.path.join(BASE_DIR, "outputs", output_filename)
            
            # Build content dict
            content_data = {
                "workspace": ws_key,
                "keyword": topic_info['keyword'],
                "topic": topic_info['topic'],
                "headline": topic_info['headline'],
                "subheadline": topic_info['subheadline'],
                "bullet_points": topic_info['bullet_points'],
                "cta": topic_info['cta'],
                "wa": topic_info['wa'],
                "web": topic_info['web'],
                "ig": topic_info['ig'],
                "hashtags": topic_info['hashtags']
            }
            
            # Determine secondary badge content type
            content_type = 'toeic' if 'toeic' in topic_info['keyword'].lower() else ('toefl_ibt' if 'ibt' in topic_info['keyword'].lower() else 'toefl')
            
            # Composite using engine
            final_img_path = composite_post_image(
                ws_key, 
                visual_path, 
                content_type=content_type, 
                stamp_footer=stamp_footer, 
                output_filename=output_filename
            )
            
            # Build caption
            bullets_formatted = "\n\n".join([f"{i+1}️⃣ {bp}" for i, bp in enumerate(topic_info['bullet_points'])])
            caption = (
                f"{topic_info['headline']} — {topic_info['subheadline']} ⚡️\n\n"
                f"{topic_info['topic']}\n\n"
                f"{bullets_formatted}\n\n"
                f"💡 {topic_info['cta']}\n\n"
                f"📲 Info & Registrasi:\n"
                f"👉 WhatsApp: wa.me/62{topic_info['wa'].replace('-', '').replace(' ', '').lstrip('0')}\n"
                f"👉 Website: {topic_info['web']}\n"
                f"👉 Instagram: {topic_info['ig']}\n\n"
                f"{topic_info['hashtags']}"
            )
            
            item_entry = {
                "id": item_id,
                "workspace": ws_key,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "keyword": topic_info['keyword'],
                "content_data": content_data,
                "caption": caption,
                "image_prompt": f"Professional design for {ws_key} - {topic_info['headline']}",
                "image_path": output_path,
                "image_url": f"/outputs/{output_filename}",
                "recommended_schedule": {
                    "wib_str": slot['wib_str'],
                    "iso_utc": slot['iso_utc']
                },
                "status": "IMAGE_READY"
            }
            
            db.append(item_entry)
            new_items_count += 1
            print(f"[{ws_key}] #{idx+1} {slot['wib_str']} -> {topic_info['headline']} ({os.path.basename(visual_path)})")
            
    # Save back to database
    app.save_generated_db(db)
    print(f"\nSuccessfully generated {new_items_count} monthly items for November 2026! Total DB items: {len(db)}")

if __name__ == "__main__":
    run_monthly_batch()
