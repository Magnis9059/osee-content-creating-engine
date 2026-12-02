import os
import re
from PIL import Image, ImageOps
from .config import LOGO_DIR, DOWNLOADS_DIR, get_workspace, BASE_DIR

ASSETS_DIR = os.path.join(BASE_DIR, 'assets')

def crop_transparency(img):
    bbox = img.getbbox()
    return img.crop(bbox) if bbox else img

def convert_to_black(img):
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    r, g, b, a = img.split()
    black = Image.new('L', img.size, 0)
    return Image.merge('RGBA', (black, black, black, a))

def scale_by_height(img, target_h):
    ratio = target_h / img.height
    return img.resize((int(round(img.width * ratio)), target_h), Image.Resampling.LANCZOS)

def proportional_fit(img, target_size=(1080, 1350)):
    # ImageOps.fit crops proportionally to center without ANY squashing or horizontal stretching
    return ImageOps.fit(img, target_size, method=Image.Resampling.LANCZOS)

# ==============================================================================
# VISUAL ASSET CATALOG (Diverse Talents, Demographics, & Topic-Matched Sets)
# ==============================================================================

VISUAL_CATALOG = {
    'osee.co.id': [
        {
            'file': r'D:\KERJAAAKKK\OSEE\oseeco sept\image-1787802460149-1.png',
            'gender': 'female',
            'setting': 'corporate_building',
            'keywords': ['beasiswa', 'aperti', 'checklist', 'cv', 'ats', 'ijazah', 'skck', 'bumn', 'syarat', 'seleksi', 'berkas', 'kuliah', 'kampus']
        },
        {
            'file': r'D:\KERJAAAKKK\OSEE\oseeco sept\image-1787727854994-1.png',
            'gender': 'male',
            'setting': 'scbd_skyline',
            'keywords': ['bank', 'bri', 'mandiri', 'bni', 'perbankan', 'sektor', 'scbd', 'karir', 'multinational', 'fmcg', 'keuangan']
        },
        {
            'file': r'D:\KERJAAAKKK\OSEE\oseeco sept\image-1787728456477-1.png',
            'gender': 'female',
            'setting': 'boardroom_presentation',
            'keywords': ['global', 'bisnis', 'ekspor', 'produk', 'hrd', 'negosiasi', 'internasional', 'presentasi', 'dinas', 'luar negeri']
        },
        {
            'file': r'D:\KERJAAAKKK\OSEE\oseeco sept\image-1787727344571-1.png',
            'gender': 'male',
            'setting': 'corporate_campus',
            'keywords': ['mt', 'management', 'trainee', 'skor', 'target', 'passing', 'grade', 'bumn', 'sertifikat', 'lulusan', 'rekrutmen']
        },
        {
            'file': r'D:\KERJAAAKKK\OSEE\oseeco sept\image-1787727648370-1.png',
            'gender': 'female',
            'setting': 'study_desk_laptop',
            'keywords': ['prediction', 'gugur', 'administrasi', 'validasi', 'laptop', 'score report', 'dokumen']
        },
        {
            'file': r'D:\KERJAAAKKK\OSEE\oseeco sept\image-1787729168708-1.png',
            'gender': 'female',
            'setting': 'study_notes_highlighter',
            'keywords': ['jebakan', 'grammar', 'subject', 'verb', 'trik', 'drill', 'catat', 'bocoran', 'soal']
        },
        {
            'file': r'D:\KERJAAAKKK\OSEE\oseeco sept\image-1787730489491-1.png',
            'gender': 'male',
            'setting': 'study_tablet_desk',
            'keywords': ['reading', 'comprehension', 'skimming', 'trik', 'soal', 'waktu', 'baca', 'dokumen']
        },
        {
            'file': r'D:\KERJAAAKKK\OSEE\oseeco sept\image-1787731369589-1.png',
            'gender': 'male',
            'setting': 'office_applause',
            'keywords': ['promosi', 'gaji', 'karir', 'proyek', 'jabatan', 'tunjangan', 'naik pangkat']
        },
        {
            'file': r'D:\KERJAAAKKK\OSEE\oseeco sept\image-1787729382531-1.png',
            'gender': 'neutral',
            'setting': 'certificate_barcode',
            'keywords': ['valid', 'sertifikat', 'barcode', 'legalitas', 'resmi', 'ets', 'database']
        },
        {
            'file': r'D:\KERJAAAKKK\OSEE\oseeco sept\image-1787802901882-1.png',
            'gender': 'neutral',
            'setting': 'smartphone_registration',
            'keywords': ['daftar', 'registrasi', 'jadwal', 'online', 'wa', 'metode']
        }
    ],

    'one-stop-english-education': [
        {
            'file': r'C:\Users\Lenovo\Downloads\OneStop_September_2026_Content\2_Beda_TOEFL_ITP_vs_iBT.jpg',
            'gender': 'female',
            'setting': 'campus_hall_score_report',
            'keywords': ['resign', 's2', 'beda', 'itp', 'ibt', 'beasiswa', 'kampus', 'dn', 'ln', 'magister', 'karir']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OneStop_September_2026_Content\3_Target_Skor_Beasiswa_2027.jpg',
            'gender': 'male',
            'setting': 'scholarship_acceptance',
            'keywords': ['buru', 'beasiswa', 'dunia', 'luar negeri', 'fulbright', 'chevening', 'daad', 'gks', 'acceptance', 'target']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OneStop_September_2026_Content\10_Beasiswa_Buka_Akhir_Tahun.jpg',
            'gender': 'female',
            'setting': 'library_tablet_research',
            'keywords': ['lpdp', 'beasiswa lpdp', 'minimal', 'skor minimal', 'beasiswa', 'target', 'administrasi', 'akhir tahun', 'chevening', 'fulbright', 'daad', 'swiss', 'jadwal', 'syarat', 's3', 'kemenkeu']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OneStop_September_2026_Content\5_Bedah_Format_TOEFL_ITP.jpg',
            'gender': 'male',
            'setting': 'timed_drill_desk',
            'keywords': ['drill', 'waktu', 'manajemen', 'structure', 'listening', 'reading', '550', 'timer', 'kilat', 'soal']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OneStop_September_2026_Content\1_Syarat_TOEFL_Beasiswa_2026.jpg',
            'gender': 'male',
            'setting': 'library_study_desk',
            'keywords': ['syarat', 'beasiswa', 's2', 's3', 'doktoral', 'barcode', 'cefr', 'ets', 'legalitas']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OneStop_September_2026_Content\14_5_Kosakata_Akademis_TOEFL.jpg',
            'gender': 'female',
            'setting': 'library_flashcards',
            'keywords': ['kosakata', 'akademis', 'vocabulary', 'flashcards', 'words', 'reading', 'kata']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OneStop_September_2026_Content\7_Taktik_Audio_Listening.jpg',
            'gender': 'male',
            'setting': 'headphones_listening',
            'keywords': ['listening', 'audio', 'sound', 'trap', 'part', 'catat', 'headphone']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OneStop_September_2026_Content\13_Roadmap_30_Hari_Tembus_550.jpg',
            'gender': 'male',
            'setting': 'study_planner_desk',
            'keywords': ['roadmap', '30 hari', '550', 'simulasi', 'plan', 'jadwal', 'grammar']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OneStop_September_2026_Content\4_Awas_Gugur_Prediction.jpg',
            'gender': 'neutral',
            'setting': 'comparison_documents',
            'keywords': ['prediction', 'gugur', 'resmi', 'administrasi', 'validasi', 'legal']
        }
    ],

    'osee-digital': [
        {
            'file': r'C:\Users\Lenovo\Downloads\OSEE_Digital_September_2026_Content\2_Kontrol_Dapur_Pusat_Anti_Selisih.jpg',
            'gender': 'male',
            'setting': 'central_kitchen_chef',
            'keywords': ['central', 'kitchen', 'dapur', 'pusat', 'selisih', 'stok', 'erp', 'f&b', 'aplikasi', 'resto', 'kuliner', 'bahan']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OSEE_Digital_September_2026_Content\4_Training_Kasir_Tanpa_Owner.jpg',
            'gender': 'female',
            'setting': 'cafe_pos_tablet',
            'keywords': ['kasir', 'pos', 'offline', 'hybrid', 'training', 'sop', 'outlet', 'toko', 'koneksi', 'internet', 'lemot', 'meja kasir']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OSEE_Digital_September_2026_Content\5_3_Celah_Kebocoran_Di_Meja_Kasir.jpg',
            'gender': 'male',
            'setting': 'retail_cashier_supervisor',
            'keywords': ['prediksi', 'stok', 'pintar', 'meja', 'kasir', 'fraud', 'omset', 'audit', 'toko', 'ritel', 'ai', 'data', 'penjualan']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OSEE_Digital_September_2026_Content\3_Filter_300_CV_Dalam_10_Menit.jpg',
            'gender': 'female',
            'setting': 'modern_corporate_hr_laptop',
            'keywords': ['custom', 'erp', 'beli jadi', 'hr', 'cv', 'recruitment', 'psikotes', 'karyawan', 'pegawai', 'saas', 'skalabilitas', 'sop']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OSEE_Digital_September_2026_Content\1_3_Titik_Kebocoran_Resto_Cabang.jpg',
            'gender': 'male',
            'setting': 'resto_manager_tablet',
            'keywords': ['kebocoran', 'resto', 'cabang', 'pos', 'supply', 'chain', 'f&b', 'gudang', 'porsi']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OSEE_Digital_September_2026_Content\6_Hitung_Gaji_100_Staf_Cukup_10_Menit.jpg',
            'gender': 'male',
            'setting': 'payroll_hris_desktop',
            'keywords': ['payroll', 'gaji', 'staf', 'absensi', 'gps', 'hris', 'enterprise', 'slip']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OSEE_Digital_September_2026_Content\14_Pantau_10_Cabang_1_Dashboard.jpg',
            'gender': 'male',
            'setting': 'executive_dashboard',
            'keywords': ['dashboard', 'executive', 'owner', 'pantau', 'multi cabang', 'real time']
        },
        {
            'file': r'C:\Users\Lenovo\Downloads\OSEE_Digital_September_2026_Content\8_Chatbot_Booking_CRM_Anti_Overbooking.jpg',
            'gender': 'female',
            'setting': 'customer_service_crm',
            'keywords': ['chatbot', 'booking', 'crm', 'reservasi', 'klinik', 'salon', 'whatsapp']
        }
    ]
}

def resolve_visual_base(workspace_key, keyword="", topic="", index=0, exclude_files=None):
    """
    Dynamically resolves a topic-matched base image from the rich brand catalog,
    alternating male and female characters across sequential posts while ensuring
    background sets strictly match the content subject matter and visual uniqueness.
    """
    # Fallback to portable defaults in assets/visuals/defaults
    default_map = {
        'osee.co.id': os.path.join(ASSETS_DIR, 'visuals', 'defaults', 'osee_co_id_default.jpg'),
        'one-stop-english-education': os.path.join(ASSETS_DIR, 'visuals', 'defaults', 'onestop_default.jpg'),
        'osee-digital': os.path.join(ASSETS_DIR, 'visuals', 'defaults', 'osee_digital_default.jpg')
    }

    catalog = VISUAL_CATALOG.get(workspace_key, [])
    if not catalog:
        return default_map.get(workspace_key, default_map['osee-digital']), True

    # Filter catalog items to those whose files actually exist on disk, checking bundled assets
    valid_items = []
    for item in catalog:
        item_copy = dict(item)
        fpath = item_copy['file']
        if os.path.exists(fpath):
            valid_items.append(item_copy)
        else:
            # Check bundled visuals
            bundled_alt = os.path.join(ASSETS_DIR, 'visuals', 'oseeco_sept', os.path.basename(fpath))
            if os.path.exists(bundled_alt):
                item_copy['file'] = bundled_alt
                valid_items.append(item_copy)

    if not valid_items:
        def_file = default_map.get(workspace_key, default_map['osee-digital'])
        return def_file, True

    exclude_set = set(exclude_files or [])

    # Determine desired gender alternation based on index (even -> female, odd -> male)
    # For osee-digital, start with male (even -> male, odd -> female)
    if workspace_key == 'osee-digital':
        target_gender = 'male' if (index % 2 == 0) else 'female'
    else:
        target_gender = 'female' if (index % 2 == 0) else 'male'

    # Search for best topic keyword match
    query_text = f"{keyword} {topic}".lower()
    best_candidate = None
    best_score = -1

    for item in valid_items:
        score = 0
        for kw in item['keywords']:
            if kw.lower() in query_text:
                score += 3
        # Give bonus if gender matches the desired alternation
        if item.get('gender') == target_gender:
            score += 2
        elif item.get('gender') != 'neutral' and item.get('gender') != target_gender:
            score -= 1 # slight penalty if opposite gender when a matching gender candidate exists

        # If already used in current batch, heavily penalize to prefer uniqueness
        if item['file'] in exclude_set:
            score -= 10

        if score > best_score:
            best_score = score
            best_candidate = item

    if not best_candidate or best_score <= 0:
        # Fallback: Pick based on target gender rotation
        gender_pool = [it for it in valid_items if it.get('gender') == target_gender]
        if gender_pool:
            best_candidate = gender_pool[(index // 2) % len(gender_pool)]
        else:
            best_candidate = valid_items[index % len(valid_items)]

    chosen_file = best_candidate['file']
    # Check if the chosen file already has contact line in image
    is_sept_library = ('oseeco sept' in chosen_file.lower()) or ('onestop_september' in chosen_file.lower())
    stamp_footer = not is_sept_library

    return chosen_file, stamp_footer

# ==============================================================================
# COMPOSITE ENGINE (Strict Brand Layout, Typography, & Official Logo Stamping)
# ==============================================================================

def _hex_to_rgb(hex_str, default=(0, 168, 132)):
    try:
        h = hex_str.lstrip('#')
        return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    except Exception:
        return default


def _get_target_size(aspect_ratio='4:5'):
    mapping = {
        '4:5': (1080, 1350),
        '1:1': (1080, 1080),
        '9:16': (1080, 1920),
    }
    return mapping.get(aspect_ratio, (1080, 1350))


def _load_font(size=28):
    from PIL import ImageFont
    font_candidates = [
        os.path.join(ASSETS_DIR, 'fonts', 'segoeuib.ttf'),
        os.path.join(ASSETS_DIR, 'fonts', 'arialbd.ttf'),
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf',
        r'C:\Windows\Fonts\segoeuib.ttf',
        r'C:\Windows\Fonts\arialbd.ttf',
    ]
    for fc in font_candidates:
        if os.path.exists(fc):
            try:
                return ImageFont.truetype(fc, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _place_logo(base_img, logo_img, position='top-left', canvas_size=(1080, 1350), banner_h=0, margin=55):
    if position == 'none' or logo_img is None:
        return
    cw, ch = canvas_size
    lw, lh = logo_img.size
    if position == 'top-right':
        x, y = cw - lw - margin, margin
    elif position == 'bottom-left':
        x, y = margin, ch - banner_h - lh - margin
    elif position == 'bottom-right':
        x, y = cw - lw - margin, ch - banner_h - lh - margin
    else:  # top-left
        x, y = margin, margin
    base_img.paste(logo_img, (max(0, x), max(0, y)), logo_img)


DESIGN_STYLES = ('split_photo', 'deep_gradient', 'clean_editorial', 'bento_grid', 'swiss_grid', 'dark_tech')
CLEAN_PHOTOS_DIR = os.path.join(ASSETS_DIR, 'visuals', 'clean_photos')


def _pick_clean_photo(style_index: int = 0) -> str | None:
    if not os.path.exists(CLEAN_PHOTOS_DIR):
        return None
    files = sorted(
        f for f in os.listdir(CLEAN_PHOTOS_DIR)
        if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
    )
    if not files:
        return None
    females = [f for f in files if 'female' in f.lower()]
    males = [f for f in files if 'male' in f.lower() and 'female' not in f.lower()]
    want_female = (style_index % 2 == 0)
    pool = (females if want_female else males) or files
    chosen = pool[(style_index // 2) % len(pool)]
    return os.path.join(CLEAN_PHOTOS_DIR, chosen)


def _get_brand_palette(vis: dict):
    if vis.get('bg_bottom_blue'):
        return (
            _hex_to_rgb(vis['bg_bottom_blue'], (13, 53, 184)),
            _hex_to_rgb(vis.get('headline_orange', '#FFA000'), (255, 160, 0)),
            (10, 38, 135),
        )
    if vis.get('bg_white'):
        return (
            _hex_to_rgb(vis.get('headline_red', '#E01010'), (224, 16, 16)),
            (17, 24, 39),
            (153, 27, 27),
        )
    return (
        _hex_to_rgb(vis.get('banner_bg', '#00A884'), (0, 168, 132)),
        (17, 24, 39),
        (6, 95, 70),
    )


def _draw_poster_text_overlay(base_img, vis: dict, content_data: dict, target_size=(1080, 1350), banner_h=0, style_index=0, design_style='auto'):
    """
    Render a clean, modern graphic poster from scratch across 5 rotating styles:
    deep_gradient, clean_editorial, bento_grid, swiss_grid, dark_tech.
    Returns (canvas, is_dark_bg).
    """
    from PIL import ImageDraw

    cw, ch = target_size
    headline = (content_data.get('headline') or 'INFO TERBARU').strip()
    subheadline = (content_data.get('subheadline') or '').strip()
    bullets = [b.strip() for b in (content_data.get('bullet_points') or []) if b and b.strip()][:4]
    cta = (content_data.get('cta') or '').strip()

    primary_rgb, accent_rgb, dark_bg = _get_brand_palette(vis)
    style = design_style if design_style in DESIGN_STYLES else DESIGN_STYLES[style_index % len(DESIGN_STYLES)]
    clean_photo_path = _pick_clean_photo(style_index) if style == 'split_photo' else None
    if style == 'split_photo' and not clean_photo_path:
        style = 'deep_gradient'
    is_dark_bg = style in ('deep_gradient', 'dark_tech') or (style == 'split_photo' and bool(vis.get('bg_bottom_blue')))

    margin_x = 68
    max_w = cw - (margin_x * 2)
    logo_pos = vis.get('logo_position', 'top-left')
    y_start = 150 if logo_pos in ('top-left', 'top-right') else 85

    # 1. Background & decorative layer per style
    if style == 'split_photo' and clean_photo_path:
        photo_h = int(ch * 0.46)
        raw_p = Image.open(clean_photo_path).convert('RGB')
        top_crop = ImageOps.fit(raw_p, (cw, photo_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.25)).convert('RGBA')
        card_bg = primary_rgb if vis.get('bg_bottom_blue') else (255, 255, 255)
        canvas = Image.new('RGBA', target_size, (card_bg[0], card_bg[1], card_bg[2], 255))
        canvas.paste(top_crop, (0, 0))

        # Subtle top vignette for crisp white header logo readability
        if is_dark_bg and logo_pos in ('top-left', 'top-right'):
            for y in range(0, 140):
                alpha = int(145 * (1 - y / 140))
                fdraw.line([(0, y), (cw, y)], fill=(0, 0, 0, alpha))

        # Smooth fade from photo into solid brand card
        grad_start, grad_end = int(ch * 0.30), int(ch * 0.46)
        fade = Image.new('RGBA', target_size, (0, 0, 0, 0))
        fdraw = ImageDraw.Draw(fade)
        for y in range(grad_start, grad_end + 1):
            alpha = int(255 * ((y - grad_start) / max(1, grad_end - grad_start)))
            fdraw.line([(0, y), (cw, y)], fill=(card_bg[0], card_bg[1], card_bg[2], alpha))
        canvas = Image.alpha_composite(canvas, fade)
        draw = ImageDraw.Draw(canvas)

        if is_dark_bg:
            hl_rgb, sub_rgb = (255, 255, 255), accent_rgb
            card_fill, card_border = (dark_bg[0], dark_bg[1], dark_bg[2], 225), (255, 255, 255, 65)
            bullet_txt_rgb, num_bg_rgb = (255, 255, 255), accent_rgb
            num_txt_rgb = (17, 24, 39) if accent_rgb == (255, 160, 0) else (255, 255, 255)
        else:
            hl_rgb, sub_rgb = primary_rgb, (51, 65, 85)
            card_fill, card_border = (248, 250, 252, 255), (226, 232, 240, 255)
            bullet_txt_rgb, num_bg_rgb, num_txt_rgb = (15, 23, 42), primary_rgb, (255, 255, 255)
        y_start = int(ch * 0.45)

    elif style == 'dark_tech':
        canvas = Image.new('RGBA', target_size, (15, 23, 42, 255))
        draw = ImageDraw.Draw(canvas)
        for gx in range(0, cw, 90):
            draw.line([(gx, 0), (gx, ch)], fill=(30, 41, 59, 140), width=1)
        for gy in range(0, ch, 90):
            draw.line([(0, gy), (cw, gy)], fill=(30, 41, 59, 140), width=1)
        draw.rectangle([0, 0, cw, 14], fill=primary_rgb)
        hl_rgb, sub_rgb = (255, 255, 255), (148, 163, 184)
        card_fill, card_border = (30, 41, 59, 235), (primary_rgb[0], primary_rgb[1], primary_rgb[2], 140)
        bullet_txt_rgb, num_bg_rgb, num_txt_rgb = (241, 245, 249), primary_rgb, (255, 255, 255)

    elif style == 'swiss_grid':
        canvas = Image.new('RGBA', target_size, (250, 249, 246, 255))
        draw = ImageDraw.Draw(canvas)
        for gx in range(margin_x, cw - margin_x + 1, 158):
            draw.line([(gx, 0), (gx, ch)], fill=(226, 224, 218, 255), width=1)
        draw.rectangle([0, 0, 22, ch], fill=primary_rgb)
        hl_rgb, sub_rgb = (17, 24, 39), (71, 85, 105)
        card_fill, card_border = (255, 255, 255, 255), (203, 213, 225, 255)
        bullet_txt_rgb, num_bg_rgb, num_txt_rgb = (15, 23, 42), primary_rgb, (255, 255, 255)

    elif style == 'bento_grid':
        canvas = Image.new('RGBA', target_size, (241, 245, 249, 255))
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([0, 0, cw, 14], fill=primary_rgb)
        hl_rgb, sub_rgb = (15, 23, 42), (71, 85, 105)
        card_fill, card_border = (255, 255, 255, 255), (226, 232, 240, 255)
        bullet_txt_rgb, num_bg_rgb, num_txt_rgb = (30, 41, 59), primary_rgb, (255, 255, 255)

    elif style == 'clean_editorial':
        canvas = Image.new('RGBA', target_size, (248, 250, 252, 255))
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([0, 0, cw, 18], fill=primary_rgb)
        draw.ellipse([cw - 240, -120, cw + 120, 240], fill=(primary_rgb[0], primary_rgb[1], primary_rgb[2], 22))
        hl_rgb, sub_rgb = primary_rgb, (51, 65, 85)
        card_fill, card_border = (255, 255, 255, 255), (226, 232, 240, 255)
        bullet_txt_rgb, num_bg_rgb, num_txt_rgb = (15, 23, 42), primary_rgb, (255, 255, 255)

    else:  # deep_gradient
        canvas = Image.new('RGBA', target_size, (primary_rgb[0], primary_rgb[1], primary_rgb[2], 255))
        draw = ImageDraw.Draw(canvas)
        for y in range(ch):
            ratio = y / max(1, ch)
            r = int(primary_rgb[0] * (1 - 0.38 * ratio) + dark_bg[0] * (0.38 * ratio))
            g = int(primary_rgb[1] * (1 - 0.38 * ratio) + dark_bg[1] * (0.38 * ratio))
            b = int(primary_rgb[2] * (1 - 0.38 * ratio) + dark_bg[2] * (0.38 * ratio))
            draw.line([(0, y), (cw, y)], fill=(r, g, b, 255))
        draw.ellipse([cw - 280, -100, cw + 140, 320], fill=(255, 255, 255, 18))
        draw.ellipse([-140, ch - 380, 220, ch - 20], fill=(255, 255, 255, 14))
        hl_rgb, sub_rgb = (255, 255, 255), (226, 232, 240)
        card_fill, card_border = (dark_bg[0], dark_bg[1], dark_bg[2], 220), (255, 255, 255, 55)
        bullet_txt_rgb = (255, 255, 255)
        num_bg_rgb = accent_rgb
        num_txt_rgb = (17, 24, 39) if accent_rgb == (255, 160, 0) else (255, 255, 255)

    # 2. Header section (pill + headline + subheadline)
    y_cur = y_start
    kw_label = (content_data.get('keyword') or content_data.get('workspace') or 'INSIGHT').split('-')[0].strip()[:26].upper()
    badge_font = _load_font(22)
    bb = draw.textbbox((0, 0), kw_label, font=badge_font)
    pill_w = (bb[2] - bb[0]) + 36
    draw.rounded_rectangle([margin_x, y_cur, margin_x + pill_w, y_cur + 44], radius=22, fill=num_bg_rgb)
    draw.text((margin_x + 18, y_cur + 9), kw_label, font=badge_font, fill=num_txt_rgb)
    y_cur += 66

    hl_font = _load_font(58)
    for line in _wrap_text(draw, headline.upper(), hl_font, max_w)[:3]:
        draw.text((margin_x, y_cur), line, font=hl_font, fill=hl_rgb)
        y_cur += 70
    y_cur += 12

    if subheadline:
        sub_font = _load_font(30)
        for line in _wrap_text(draw, subheadline, sub_font, max_w)[:2]:
            draw.text((margin_x, y_cur), line, font=sub_font, fill=sub_rgb)
            y_cur += 40
        y_cur += 22

    draw.rounded_rectangle([margin_x, y_cur, margin_x + 110, y_cur + 6], radius=3, fill=primary_rgb if not is_dark_bg else num_bg_rgb)
    y_cur += 30

    # 3. Bullet layout: 2x2 Bento Grid vs Stacked Cards
    bottom_limit = ch - banner_h - 150
    if style == 'bento_grid' and len(bullets) >= 2:
        gap = 20
        col_w = (max_w - gap) // 2
        card_h = min(210, max(150, (bottom_limit - y_cur - gap) // 2))
        b_font = _load_font(24)
        big_num_font = _load_font(36)
        for idx, b in enumerate(bullets[:4]):
            row, col = divmod(idx, 2)
            bx = margin_x + col * (col_w + gap)
            by = y_cur + row * (card_h + gap)
            if by + card_h > bottom_limit + 20:
                break
            draw.rounded_rectangle([bx, by, bx + col_w, by + card_h], radius=20, fill=card_fill, outline=card_border, width=2)
            draw.text((bx + 22, by + 18), f"0{idx+1}", font=big_num_font, fill=primary_rgb)
            ty = by + 72
            for bl in _wrap_text(draw, b, b_font, col_w - 44)[:3]:
                draw.text((bx + 22, ty), bl, font=b_font, fill=bullet_txt_rgb)
                ty += 31
        y_cur += (2 if len(bullets) > 2 else 1) * (card_h + gap)
    else:
        bullet_font = _load_font(27)
        num_font = _load_font(24)
        for idx, b in enumerate(bullets, start=1):
            b_lines = _wrap_text(draw, b, bullet_font, max_w - 96)[:2]
            box_h = max(72, 28 + len(b_lines) * 34)
            if y_cur + box_h > bottom_limit:
                break
            draw.rounded_rectangle(
                [margin_x, y_cur, cw - margin_x, y_cur + box_h],
                radius=18 if style != 'swiss_grid' else 6,
                fill=card_fill,
                outline=card_border,
                width=2,
            )
            cx, cy = margin_x + 22, y_cur + (box_h - 38) // 2
            draw.ellipse([cx, cy, cx + 38, cy + 38], fill=num_bg_rgb)
            draw.text((cx + 12, cy + 5), str(idx), font=num_font, fill=num_txt_rgb)

            ty = y_cur + (box_h - len(b_lines) * 34) // 2 - 2
            for bl in b_lines:
                draw.text((margin_x + 76, ty), bl, font=bullet_font, fill=bullet_txt_rgb)
                ty += 34
            y_cur += box_h + 15

    if cta and y_cur + 64 <= ch - banner_h - 95:
        cta_font = _load_font(24)
        cta_lines = _wrap_text(draw, cta, cta_font, max_w - 40)[:1]
        if cta_lines:
            draw.rounded_rectangle([margin_x, y_cur + 6, cw - margin_x, y_cur + 58], radius=14, fill=num_bg_rgb)
            draw.text((margin_x + 20, y_cur + 18), cta_lines[0], font=cta_font, fill=num_txt_rgb)

    return canvas, is_dark_bg


def composite_post_image(workspace_key, base_image_path, content_type='toefl', stamp_footer=None, output_filename=None, content_data=None, style_index=0):
    ws = get_workspace(workspace_key)
    if not ws:
        raise ValueError(f"Unknown workspace key: {workspace_key}")
    
    if not os.path.exists(base_image_path):
        raise FileNotFoundError(f"Base image not found: {base_image_path}")

    vis = ws['visual']
    target_size = _get_target_size(vis.get('aspect_ratio', '4:5'))
    cw, ch = target_size
    logo_pos = vis.get('logo_position', 'top-left')
    logo_h = int(vis.get('logo_height', 48) or 48)
    show_banner = vis.get('show_banner', True)

    # When content_data is provided, generate a clean graphic poster from scratch (never overlapping old poster text)
    pre_banner_h = vis.get('banner_height', 70) if (not vis.get('has_stamped_logos') and vis.get('has_custom_banner') and show_banner) else 0
    if content_data:
        design_style = vis.get('design_style', 'auto')
        base_img, is_dark_bg = _draw_poster_text_overlay(
            None, vis, content_data, target_size=target_size, banner_h=pre_banner_h,
            style_index=style_index, design_style=design_style,
        )
        use_light = not is_dark_bg
    else:
        base_raw = Image.open(base_image_path).convert('RGB')
        base_img = proportional_fit(base_raw, target_size).convert('RGBA')
        use_light = bool(vis.get('bg_white'))

    # For osee-digital & custom workspaces, render the crisp brand horizontal bottom banner ONLY if enabled & not already present
    if not vis.get('has_stamped_logos'):
        sample_y = min(ch - 70, 1280)
        sample_bottom = base_img.getpixel((cw // 2, sample_y))
        already_has_banner = (sample_bottom[1] > 120 and sample_bottom[0] < 60)
        banner_h = vis.get('banner_height', 70) if (vis.get('has_custom_banner') and show_banner) else 0

        if vis.get('has_custom_banner') and show_banner and not already_has_banner:
            from PIL import ImageDraw
            banner_rgb = _hex_to_rgb(vis.get('banner_bg', '#00A884'))
            banner = Image.new('RGB', (cw, banner_h), banner_rgb)
            draw = ImageDraw.Draw(banner)
            font = _load_font(25)
            text = vis.get('footer_text', 'Konsultasi Automasi: WA 0856-4359-7072 | oseedigital.id | @osee_digital')
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            tx = (cw - tw) // 2
            ty = (banner_h - th) // 2 - bbox[1]
            draw.text((tx, ty), text, font=font, fill=(255, 255, 255))
            base_img.paste(banner, (0, ch - banner_h))

        custom_logo = vis.get('custom_logo_path')
        if custom_logo and os.path.exists(custom_logo) and logo_pos != 'none':
            try:
                c_logo = scale_by_height(crop_transparency(Image.open(custom_logo).convert('RGBA')), logo_h)
                _place_logo(base_img, c_logo, position=logo_pos, canvas_size=target_size, banner_h=banner_h)
            except Exception as e:
                print(f"[image_pipeline] Warning stamping custom logo: {e}")

        if not output_filename:
            output_filename = f"{workspace_key.replace('.', '_')}_final.jpg"
        out_path = os.path.join(DOWNLOADS_DIR, output_filename)
        base_img.convert('RGB').save(out_path, quality=95)
        return out_path

    # Process Header Logos for locked official OSEE brands (respect logo_position='none' if user disables)
    if logo_pos != 'none':
        hdr_conf = vis['header']
        main_logo_file = vis.get('custom_logo_path') if (vis.get('custom_logo_path') and os.path.exists(vis.get('custom_logo_path'))) else os.path.join(LOGO_DIR, hdr_conf['main'])
        main_logo_img = crop_transparency(Image.open(main_logo_file).convert('RGBA'))
        if content_data and use_light and vis.get('bg_bottom_blue'):
            main_logo_img = convert_to_black(main_logo_img)
        main_logo = scale_by_height(main_logo_img, hdr_conf['height_main'])

        sec_logo_name = hdr_conf['secondary'].get(content_type.lower(), hdr_conf['secondary'].get('toefl'))
        sec_logo_file = os.path.join(LOGO_DIR, sec_logo_name)
        sec_logo_img = crop_transparency(Image.open(sec_logo_file).convert('RGBA'))

        if (workspace_key == 'one-stop-english-education' and content_type.lower() == 'toeic') or (content_data and use_light and vis.get('bg_bottom_blue')):
            sec_logo_img = convert_to_black(sec_logo_img)

        sec_logo = scale_by_height(sec_logo_img, hdr_conf['height_sec'])

        if logo_pos == 'top-right':
            hx = cw - main_logo.width - sec_logo.width - hdr_conf['spacing'] - 60
            hy = hdr_conf['y']
        elif logo_pos == 'bottom-left':
            hx, hy = hdr_conf['x'], ch - main_logo.height - 110
        elif logo_pos == 'bottom-right':
            hx = cw - main_logo.width - sec_logo.width - hdr_conf['spacing'] - 60
            hy = ch - main_logo.height - 110
        else:
            hx, hy = hdr_conf['x'], hdr_conf['y']

        base_img.paste(main_logo, (hx, hy), main_logo)
        sec_x = hx + main_logo.width + hdr_conf['spacing']
        sec_y = hy + (main_logo.height - sec_logo.height) // 2
        base_img.paste(sec_logo, (sec_x, sec_y), sec_logo)

    # Auto-detect if footer should be stamped (prevent double contact info if base already has it)
    if stamp_footer is None:
        is_sept_library = ('oseeco sept' in base_image_path.lower()) or ('onestop_september' in base_image_path.lower())
        stamp_footer = not is_sept_library

    if stamp_footer:
        # Process Footer Logos (Bottom-Left side-by-side)
        ftr_conf = vis['footer']
        ftr_left_file = os.path.join(LOGO_DIR, ftr_conf['left'])
        ftr_right_file = os.path.join(LOGO_DIR, ftr_conf['right'])

        ftr_left_img = crop_transparency(Image.open(ftr_left_file))
        ftr_right_img = crop_transparency(Image.open(ftr_right_file))

        if ftr_conf.get('convert_black') or (content_data and use_light):
            ftr_left_img = convert_to_black(ftr_left_img)
            ftr_right_img = convert_to_black(ftr_right_img)

        ftr_left = scale_by_height(ftr_left_img, ftr_conf['height'])
        ftr_right = scale_by_height(ftr_right_img, ftr_conf['height'])

        fx, fy = ftr_conf['x'], min(ftr_conf['y'], ch - ftr_left.height - 35)
        base_img.paste(ftr_left, (fx, fy), ftr_left)
        ftr_rx = fx + ftr_left.width + max(28, ftr_conf['spacing'])
        ftr_ry = fy + (ftr_left.height - ftr_right.height) // 2
        base_img.paste(ftr_right, (ftr_rx, ftr_ry), ftr_right)

    if not output_filename:
        output_filename = f"{workspace_key.replace('.', '_')}_{content_type}_final.jpg"
    
    out_path = os.path.join(DOWNLOADS_DIR, output_filename)
    base_img.convert('RGB').save(out_path, quality=95)
    return out_path


def _wrap_text(draw, text, font, max_width):
    words = (text or "").split()
    lines, cur = [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def composite_carousel_images(workspace_key, base_image_path, content_data, output_prefix, content_type='toefl', stamp_footer=None, style_index=0):
    """Render multi-slide carousel images: Slide 1 cover + Slide 2..N bullet/CTA slides."""
    from PIL import ImageDraw

    ws = get_workspace(workspace_key)
    if not ws:
        raise ValueError(f"Unknown workspace key: {workspace_key}")

    vis = ws.get('visual') or {}
    slide_count = max(2, min(6, int(vis.get('slide_count', 4) or 4)))
    target_size = _get_target_size(vis.get('aspect_ratio', '4:5'))
    cw, ch = target_size
    accent_hex = vis.get('banner_bg') or vis.get('bg_bottom_blue') or vis.get('headline_red') or '#00A884'
    accent_rgb = _hex_to_rgb(accent_hex)
    logo_pos = vis.get('logo_position', 'top-left')
    logo_h = int(vis.get('logo_height', 44) or 44)
    show_banner = vis.get('show_banner', True)

    # Slide 1: Cover
    slide1_name = f"{output_prefix}_slide1.jpg"
    slide_paths = [
        composite_post_image(
            workspace_key,
            base_image_path,
            content_type=content_type,
            stamp_footer=stamp_footer,
            output_filename=slide1_name,
            content_data=content_data,
            style_index=style_index,
        )
    ]

    bullets = content_data.get('bullet_points') or []
    cta = content_data.get('cta') or ''
    slides_content = []
    for idx, b in enumerate(bullets[: max(1, slide_count - 2)], start=1):
        slides_content.append((f"POIN {idx}", b))
    slides_content.append(("LANGKAH SELANJUTNYA", cta or content_data.get('headline', '')))
    slides_content = slides_content[: slide_count - 1]

    # Resolve optional logo for slides
    logo_img = None
    if logo_pos != 'none':
        custom_logo = vis.get('custom_logo_path')
        hdr_main = (vis.get('header') or {}).get('main')
        logo_candidate = custom_logo if (custom_logo and os.path.exists(custom_logo)) else (os.path.join(LOGO_DIR, hdr_main) if hdr_main else None)
        if logo_candidate and os.path.exists(logo_candidate):
            try:
                logo_img = scale_by_height(crop_transparency(Image.open(logo_candidate).convert('RGBA')), logo_h)
            except Exception:
                logo_img = None

    title_font = _load_font(44)
    body_font = _load_font(54)
    badge_font = _load_font(28)
    footer_font = _load_font(24)

    for idx, (label, body_txt) in enumerate(slides_content, start=2):
        canvas = Image.new('RGBA', target_size, (255, 255, 255, 255))
        draw = ImageDraw.Draw(canvas)

        # Top accent bar
        draw.rectangle([0, 0, cw, 20], fill=accent_rgb)

        # Slide badge
        draw.rounded_rectangle([70, 150, 420, 210], radius=14, fill=accent_rgb)
        draw.text((95, 164), f"{label} • {idx}/{len(slides_content)+1}", font=badge_font, fill=(255, 255, 255))

        # Headline context
        hl_lines = _wrap_text(draw, content_data.get('headline', ''), title_font, cw - 140)
        y_cursor = 260
        for line in hl_lines[:2]:
            draw.text((70, y_cursor), line, font=title_font, fill=accent_rgb)
            y_cursor += 58

        # Main slide body
        y_cursor += 40
        body_lines = _wrap_text(draw, body_txt, body_font, cw - 140)
        for line in body_lines[:7]:
            draw.text((70, y_cursor), line, font=body_font, fill=(17, 24, 39))
            y_cursor += 72

        banner_h = 70 if show_banner else 0
        if show_banner:
            draw.rectangle([0, ch - banner_h, cw, ch], fill=accent_rgb)
            ft = vis.get('footer_text') or f"{ws.get('name', '')} | {(ws.get('contact') or {}).get('web', '')}"
            fb = draw.textbbox((0, 0), ft, font=footer_font)
            draw.text(((cw - (fb[2] - fb[0])) // 2, ch - banner_h + 20), ft, font=footer_font, fill=(255, 255, 255))

        if logo_img:
            _place_logo(canvas, logo_img, position=logo_pos, canvas_size=target_size, banner_h=banner_h)

        out_slide = os.path.join(DOWNLOADS_DIR, f"{output_prefix}_slide{idx}.jpg")
        canvas.convert('RGB').save(out_slide, quality=95)
        slide_paths.append(out_slide)

    return slide_paths
