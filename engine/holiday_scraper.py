import re
import datetime
import requests

_HOLIDAYS_CACHE = {}
GOOGLE_ID_HOLIDAY_ICS = "https://calendar.google.com/calendar/ical/id.indonesian%23holiday%40group.v.calendar.google.com/public/basic.ics"


def _fetch_google_calendar_holidays(year: int, month: int) -> list[dict]:
    """Ambil hari libur resmi & keagamaan Indonesia secara live dari Google Calendar Public ICS."""
    results = []
    try:
        resp = requests.get(GOOGLE_ID_HOLIDAY_ICS, timeout=5)
        if resp.status_code != 200:
            return results
        # Unfold RFC 5545 folded lines
        text = re.sub(r"\r?\n[ \t]", "", resp.text)
        events = re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", text, flags=re.DOTALL)
        for ev in events:
            m_date = re.search(r"DTSTART(?:;VALUE=DATE)?:(\d{4})(\d{2})(\d{2})", ev)
            m_sum = re.search(r"SUMMARY:(.+)", ev)
            m_desc = re.search(r"DESCRIPTION:(.+)", ev)
            if not (m_date and m_sum):
                continue
            y, m, d = int(m_date.group(1)), int(m_date.group(2)), int(m_date.group(3))
            if y == year and (month == 0 or m == month):
                summary = m_sum.group(1).strip()
                desc = (m_desc.group(1).strip().lower() if m_desc else "")
                is_national = "cuti bersama" not in summary.lower() and "observance" not in desc
                results.append({
                    "date": f"{y:04d}-{m:02d}-{d:02d}",
                    "day": d,
                    "month": m,
                    "year": y,
                    "name": summary,
                    "is_national_holiday": is_national,
                    "category": "Hari Libur Nasional" if "libur" in desc or is_national else "Hari Peringatan",
                })
    except Exception as e:
        print(f"[holiday_scraper] Warning fetch Google Calendar ICS: {e}")
    return results


def get_indonesian_holidays(year: int = None, month: int = None):
    now = datetime.datetime.now()
    if year is None:
        year = now.year
    if month is None:
        month = now.month

    cache_key = (year, month)
    if cache_key in _HOLIDAYS_CACHE:
        return _HOLIDAYS_CACHE[cache_key]

    # Source 1: Live Google Calendar Indonesian Holidays ICS
    holidays = _fetch_google_calendar_holidays(year, month)

    # Source 2: Comprehensive Indonesian Cultural & National Observances (Hari Besar Nasional & Internasional)
    # Sangat esensial untuk kalender konten (Social Media Content Calendar)
    NATIONAL_OBSERVANCES = {
        1: [
            {'day': 1, 'name': 'Tahun Baru Masehi', 'type': 'Libur Nasional'},
            {'day': 3, 'name': 'Hari Departemen Agama RI', 'type': 'Hari Nasional'},
            {'day': 10, 'name': 'Hari Gerakan Satu Juta Pohon & Hari Lingkungan Hidup', 'type': 'Hari Lingkungan'},
            {'day': 25, 'name': 'Hari Gizi dan Makanan Nasional', 'type': 'Hari Nasional'}
        ],
        2: [
            {'day': 4, 'name': 'Hari Kanker Sedunia', 'type': 'Hari Internasional'},
            {'day': 9, 'name': 'Hari Pers Nasional (HPN)', 'type': 'Hari Nasional'},
            {'day': 21, 'name': 'Hari Bahasa Ibu Internasional', 'type': 'Hari Edukasi & Bahasa'},
            {'day': 28, 'name': 'Hari Gizi Nasional', 'type': 'Hari Nasional'}
        ],
        3: [
            {'day': 8, 'name': 'Hari Perempuan Internasional (IWD)', 'type': 'Hari Internasional'},
            {'day': 9, 'name': 'Hari Musik Nasional', 'type': 'Hari Budaya'},
            {'day': 15, 'name': 'Hari Hak Konsumen Sedunia', 'type': 'Hari Bisnis'},
            {'day': 21, 'name': 'Hari Puisi Sedunia & Hari Hutan Sedunia', 'type': 'Hari Internasional'},
            {'day': 30, 'name': 'Hari Film Nasional', 'type': 'Hari Budaya'}
        ],
        4: [
            {'day': 7, 'name': 'Hari Kesehatan Sedunia (WHO)', 'type': 'Hari Kesehatan'},
            {'day': 21, 'name': 'Hari Kartini (Emanisipasi & Prestasi Wanita)', 'type': 'Hari Nasional / Edukasi'},
            {'day': 22, 'name': 'Hari Bumi Sedunia (Earth Day)', 'type': 'Hari Internasional'},
            {'day': 23, 'name': 'Hari Buku dan Hak Cipta Sedunia', 'type': 'Hari Edukasi & Literasi'},
            {'day': 28, 'name': 'Hari Puisi Nasional', 'type': 'Hari Literasi'}
        ],
        5: [
            {'day': 1, 'name': 'Hari Buruh Internasional (May Day)', 'type': 'Libur Nasional / Karier'},
            {'day': 2, 'name': 'Hari Pendidikan Nasional (Hardiknas)', 'type': 'Hari Edukasi & Prestasi'},
            {'day': 17, 'name': 'Hari Buku Nasional & Hari Perpustakaan', 'type': 'Hari Edukasi'},
            {'day': 20, 'name': 'Hari Kebangkitan Nasional (Harkitnas)', 'type': 'Hari Nasional'}
        ],
        6: [
            {'day': 1, 'name': 'Hari Lahir Pancasila', 'type': 'Libur Nasional'},
            {'day': 5, 'name': 'Hari Lingkungan Hidup Sedunia', 'type': 'Hari Lingkungan'},
            {'day': 21, 'name': 'Hari Krida Pertanian', 'type': 'Hari Nasional'}
        ],
        7: [
            {'day': 5, 'name': 'Hari Bank Indonesia', 'type': 'Hari Karier & Perbankan'},
            {'day': 12, 'name': 'Hari Koperasi Indonesia (UMKM & Bisnis)', 'type': 'Hari Bisnis / UMKM'},
            {'day': 23, 'name': 'Hari Anak Nasional (HAN)', 'type': 'Hari Nasional'}
        ],
        8: [
            {'day': 8, 'name': 'Hari Ulang Tahun ASEAN', 'type': 'Hari Internasional'},
            {'day': 10, 'name': 'Hari Kebangkitan Teknologi Nasional (Hakteknas)', 'type': 'Hari Teknologi / IT'},
            {'day': 12, 'name': 'Hari Remaja Internasional (International Youth Day)', 'type': 'Hari Edukasi & Pemuda'},
            {'day': 17, 'name': 'Hari Kemerdekaan Republik Indonesia (HUT RI)', 'type': 'Libur Nasional'}
        ],
        9: [
            {'day': 4, 'name': 'Hari Pelanggan Nasional (Harpelnas)', 'type': 'Hari Bisnis / Customer Service'},
            {'day': 8, 'name': 'Hari Aksara Internasional (Literasi)', 'type': 'Hari Edukasi'},
            {'day': 9, 'name': 'Hari Olahraga Nasional (Haornas)', 'type': 'Hari Nasional'},
            {'day': 24, 'name': 'Hari Tani Nasional', 'type': 'Hari Nasional'},
            {'day': 28, 'name': 'Hari Kereta Api & Hari Komunitas Sedunia', 'type': 'Hari Nasional'}
        ],
        10: [
            {'day': 1, 'name': 'Hari Kesaktian Pancasila', 'type': 'Hari Nasional'},
            {'day': 2, 'name': 'Hari Batik Nasional', 'type': 'Hari Budaya'},
            {'day': 5, 'name': 'Hari Tentara Nasional Indonesia (TNI) & Hari Guru Sedunia', 'type': 'Hari Edukasi & Karier'},
            {'day': 15, 'name': 'Hari Hak Asasi Binatang', 'type': 'Hari Internasional'},
            {'day': 24, 'name': 'Hari Dokter Indonesia & Hari PBB', 'type': 'Hari Karier & Internasional'},
            {'day': 27, 'name': 'Hari Listrik Nasional', 'type': 'Hari Karier / BUMN'},
            {'day': 28, 'name': 'Hari Sumpah Pemuda (Pemuda Berkarya & Karier Global)', 'type': 'Hari Pemuda & Prestasi'}
        ],
        11: [
            {'day': 5, 'name': 'Hari Cinta Puspa dan Satwa Nasional', 'type': 'Hari Lingkungan'},
            {'day': 10, 'name': 'Hari Pahlawan Nasional', 'type': 'Hari Nasional / Inspirasi'},
            {'day': 12, 'name': 'Hari Ayah Nasional & Hari Kesehatan Nasional', 'type': 'Hari Nasional'},
            {'day': 25, 'name': 'Hari Guru Nasional (PGRI)', 'type': 'Hari Edukasi & Pengajar'},
            {'day': 29, 'name': 'Hari Korps Pegawai RI (KORPRI / CPNS & ASN)', 'type': 'Hari Karier & Pemerintahan'}
        ],
        12: [
            {'day': 1, 'name': 'Hari AIDS Sedunia', 'type': 'Hari Kesehatan'},
            {'day': 3, 'name': 'Hari Penyandang Disabilitas Internasional', 'type': 'Hari Sosial'},
            {'day': 9, 'name': 'Hari Anti Korupsi Sedunia (Hakordia)', 'type': 'Hari Integritas & Bisnis'},
            {'day': 10, 'name': 'Hari Hak Asasi Manusia (HAM)', 'type': 'Hari Internasional'},
            {'day': 19, 'name': 'Hari Bela Negara', 'type': 'Hari Nasional'},
            {'day': 22, 'name': 'Hari Ibu Nasional', 'type': 'Hari Apresiasi Keluarga'},
            {'day': 25, 'name': 'Hari Raya Natal', 'type': 'Libur Nasional'}
        ]
    }

    # Merge observances
    target_months = [month] if (month and month > 0) else list(range(1, 13))
    existing_dates = {h['date'] for h in holidays}

    for m in target_months:
        for obs in NATIONAL_OBSERVANCES.get(m, []):
            d_str = f"{year}-{m:02d}-{obs['day']:02d}"
            if d_str not in existing_dates:
                holidays.append({
                    'date': d_str,
                    'day': obs['day'],
                    'month': m,
                    'year': year,
                    'name': obs['name'],
                    'is_national_holiday': 'Libur' in obs['type'],
                    'category': obs['type']
                })
                existing_dates.add(d_str)

    # Sort chronologically
    holidays.sort(key=lambda x: x['date'])
    _HOLIDAYS_CACHE[cache_key] = holidays
    return holidays

def map_holidays_to_content_ideas(workspace_key: str, holidays: list):
    """
    Rekomendasikan angle konten otomatis dari hari besar yang cocok dengan niche workspace.
    """
    recommended_angles = []

    def _make_item(h_name, date_str, angle, badge, cta):
        return {
            'holiday': h_name,
            'holiday_name': h_name,
            'date': date_str,
            'angle': angle,
            'suggested_badge': badge,
            'suggested_keyword': f"{h_name} - {angle[:60]}",
            'suggested_headline': f"SPESIAL {h_name.upper()[:28]}",
            'suggested_subheadline': angle,
            'cta': cta,
        }

    for h in holidays:
        name = h['name'].lower()
        date_str = h['date']

        if workspace_key == 'osee.co.id':
            if any(k in name for k in ['pemuda', 'sumpah pemuda', 'hardiknas', 'pahlawan', 'kemerdekaan', 'kebangkitan']):
                recommended_angles.append(_make_item(
                    h['name'], date_str,
                    f"Momentum {h['name']}: Wujudkan Mimpi Karier BUMN & Global Company dengan Sertifikasi Resmi TOEIC!",
                    "Karier Impian 2026",
                    "Ikuti Tes Resmi TOEIC/TOEFL Berlisensi ETS di osee.co.id!"
                ))
            elif any(k in name for k in ['bank', 'korpri', 'listrik', 'buruh']):
                recommended_angles.append(_make_item(
                    h['name'], date_str,
                    f"Spesial {h['name']}: Bocoran Syarat Skor Bahasa Inggris Masuk Perbankan & BUMN Multinasional.",
                    "Rekrutmen BUMN",
                    "Amankan sertifikat resmi TOEIC di osee.co.id!"
                ))
            elif any(k in name for k in ['natal', 'tahun baru', 'idul', 'imlek', 'nyepi', 'waisak', 'hijriah', 'ibu']):
                recommended_angles.append(_make_item(
                    h['name'], date_str,
                    f"Refleksi {h['name']}: Resolusi Upgrade Karier Global & Target Skor TOEIC/TOEFL Resmi.",
                    "Momentum Spesial",
                    "Persiapkan sertifikat resmi ETS di osee.co.id!"
                ))

        elif workspace_key == 'one-stop-english-education':
            if any(k in name for k in ['pendidikan', 'hardiknas', 'buku', 'guru', 'bahasa', 'pemuda', 'pahlawan']):
                recommended_angles.append(_make_item(
                    h['name'], date_str,
                    f"Memperingati {h['name']}: Level Up Skill Akademis & Skor TOEFL iBT/ITP untuk Beasiswa Prestige Top Dunia.",
                    "Scholarship Hunter",
                    "Konsultasi gratis & daftar tes di One Stop English Education!"
                ))
            elif any(k in name for k in ['kartini', 'perempuan', 'ibu', 'natal', 'tahun baru', 'idul', 'hijriah']):
                recommended_angles.append(_make_item(
                    h['name'], date_str,
                    f"Spesial {h['name']}: Peluang Emas & Persiapan Beasiswa S2/S3 Dalam dan Luar Negeri.",
                    "Beasiswa & Akademis",
                    "Persiapkan skor TOEFL resmi di One Stop English Education!"
                ))

        elif workspace_key == 'osee-digital':
            if any(k in name for k in ['teknologi', 'hakteknas', 'koperasi', 'pelanggan', 'buruh', 'korpri']):
                recommended_angles.append(_make_item(
                    h['name'], date_str,
                    f"Refleksi {h['name']}: Tingkatkan Efisiensi Bisnis Operasional dengan Custom ERP & HRIS Modern.",
                    "Transformasi Digital",
                    "Konsultasikan custom software bisnis Anda di oseedigital.id!"
                ))
            elif any(k in name for k in ['konsumen', 'harpelnas', 'natal', 'tahun baru', 'idul', 'imlek']):
                recommended_angles.append(_make_item(
                    h['name'], date_str,
                    f"Sambut {h['name']}: Tingkatkan Kecepatan Respon Pelanggan 24/7 dengan AI WhatsApp Bot Otomatis.",
                    "Customer Excellence",
                    "Otomatisasi layanan pelanggan bersama oseedigital.id!"
                ))
        else:
            # Generic support for custom workspaces
            recommended_angles.append(_make_item(
                h['name'], date_str,
                f"Momentum {h['name']}: Konten spesial relevan untuk audiens {workspace_key}.",
                "Hari Besar",
                f"Pelajari selengkapnya bersama {workspace_key}!"
            ))

    return recommended_angles
