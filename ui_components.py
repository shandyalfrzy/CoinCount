import base64
from pathlib import Path

ASSETS_DIR = Path(__file__).parent / "assets"

ICON_COIN = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="12" cy="12" r="9"/><path d="M12 7v10"/><path d="M9.5 9.5a2.5 2.5 0 0 1 5 0c0 2-5 1.5-5 4a2.5 2.5 0 0 0 5 0"/>'
    '</svg>'
)

ICON_ARROW_RIGHT = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>'
    '</svg>'
)

ICON_CHEVRON_LEFT = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<polyline points="15 18 9 12 15 6"/>'
    '</svg>'
)

ICON_CHEVRON_RIGHT = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<polyline points="9 18 15 12 9 6"/>'
    '</svg>'
)

ICON_UPLOAD = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>'
    '<polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>'
    '</svg>'
)

ICON_SCAN = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/>'
    '<path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/>'
    '<circle cx="12" cy="12" r="3.5"/>'
    '</svg>'
)

ICON_CHECK = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="12" cy="12" r="9"/><polyline points="8.5 12.5 11 15 16 9.5"/>'
    '</svg>'
)

ICON_SPARK = (
    '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'
    '</svg>'
)


def image_to_data_uri(filename: str) -> str:
    path = ASSETS_DIR / filename
    if not path.exists():
        return ""
    ext = path.suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/{mime};base64,{b64}"


def load_styles() -> str:
    css_path = Path(__file__).parent / "styles.css"
    return f"<style>{css_path.read_text(encoding='utf-8')}</style>"


def render_navbar() -> str:
    return (
        '<div class="cc-nav-wrap">'
        '<nav class="cc-nav">'
        f'<a class="cc-brand" href="#home"><span class="cc-brand-icon">{ICON_COIN}</span><span>CoinCount</span></a>'
        '<div class="cc-nav-links">'
        '<a href="#home">Beranda</a>'
        '<a href="#count-now">Hitung Koin</a>'
        '<a href="#supported-coins">Jenis Koin</a>'
        '<a href="#how-it-works">Cara Kerja</a>'
        '<a href="#about">Tentang</a>'
        '</div>'
        '<a class="cc-nav-cta" href="#count-now">Mulai Hitung</a>'
        '</nav>'
        '</div>'
    )


def render_hero(assets: dict) -> str:
    hero_bg = f"background-image: url('{assets['hero']}');" if assets.get("hero") else ""
    thumbs = "".join(
        f'<img src="{assets[k]}" alt="Koin Rupiah"/>'
        for k in ("coin_100", "coin_500", "coin_1000")
        if assets.get(k)
    )
    return (
        f'<section id="home" class="cc-hero" style="{hero_bg}">'
        '<div class="cc-hero-overlay"></div>'
        '<div class="cc-hero-chip cc-hero-chip-top">'
        '<span class="cc-hero-chip-dot"></span>'
        '<span>Rp100 · Rp200 · Rp500 · Rp1.000</span>'
        '</div>'
        '<div class="cc-hero-inner">'
        '<div class="cc-hero-steps">'
        '<span class="cc-hero-step-dot active">1</span>'
        '<span class="cc-hero-step-dot">2</span>'
        '<span class="cc-hero-step-dot">3</span>'
        '</div>'
        '<div class="cc-hero-copy">'
        '<p class="cc-eyebrow">Penghitung Koin Rupiah Berbasis AI</p>'
        '<h1 class="cc-hero-title">Hitung Koinmu.<br/>Ketahui Nilaimu.</h1>'
        '<p class="cc-hero-desc">'
        'Cara lebih cepat menghitung koin Rupiah. '
        'Cukup unggah atau foto koin dari atas, total uang langsung terhitung otomatis.'
        '</p>'
        '<div class="cc-hero-actions">'
        '<a class="cc-btn-primary" href="#count-now">Mulai Hitung Sekarang</a>'
        f'<a class="cc-btn-circle" href="#how-it-works" aria-label="Lihat cara kerja">{ICON_ARROW_RIGHT}</a>'
        '</div>'
        '</div>'
        '</div>'
        '<div class="cc-hero-notch">'
        f'<a class="cc-notch-top" href="#supported-coins"><span>Lihat Pecahan</span>{ICON_ARROW_RIGHT}</a>'
        '<div class="cc-notch-bottom">'
        f'<div class="cc-avatar-stack">{thumbs}</div>'
        '<div class="cc-notch-meta">'
        '<strong>4 Pecahan Koin</strong>'
        '<span>Total nilai otomatis</span>'
        '</div>'
        '</div>'
        '</div>'
        '</section>'
    )


def render_detect_header() -> str:
    return (
        '<div id="count-now" class="cc-detect-anchor">'
        '<div class="cc-upload-intro">'
        '<div class="cc-upload-intro-left">'
        f'<span class="cc-upload-badge">{ICON_UPLOAD}</span>'
        '<div>'
        '<h2>Unggah Foto Koin di Sini</h2>'
        '<p>Ambil foto lurus dari atas, usahakan koin tidak bertumpuk dan cahaya cukup terang.</p>'
        '</div>'
        '</div>'
        '<div class="cc-upload-hints">'
        '<span class="cc-hint-chip">JPG / PNG / WEBP</span>'
        '<span class="cc-hint-chip">Deteksi Otomatis</span>'
        '</div>'
        '</div>'
        '</div>'
    )


def render_strip() -> str:
    return (
        '<div class="cc-strip">'
        f'<div class="cc-strip-pill"><span class="cc-strip-badge">{ICON_SPARK}</span>'
        '<span>Didukung Computer Vision 2-Tahap</span></div>'
        '<div class="cc-strip-logos">'
        '<span>YOLO11n</span>'
        '<span>YOLO11s-cls</span>'
        '<span>TTA 4-Arah</span>'
        '<span>Streamlit</span>'
        '</div>'
        '</div>'
    )


def render_supported_coins(assets: dict) -> str:
    items = [
        ("coin_100", "Rp100", "Seri aluminium perak", "Perak", False),
        ("coin_200", "Rp200", "Seri aluminium ringan", "Perak", True),
        ("coin_500", "Rp500", "Kuningan & Bunga Melati", "2 Seri", False),
        ("coin_1000", "Rp1.000", "Seri baja lapis nikel", "Nikel", True),
    ]
    cards = []
    for key, title, desc, badge, is_accent in items:
        pill_cls = "cc-coin-pill accent" if is_accent else "cc-coin-pill"
        img_html = f'<img src="{assets[key]}" alt="Koin {title}"/>' if assets.get(key) else ""
        cards.append(
            '<div class="cc-coin-card">'
            f'<div class="cc-coin-img-wrap">{img_html}</div>'
            '<div class="cc-coin-meta">'
            f'<div><h3 class="cc-coin-name">{title}</h3><p class="cc-coin-desc">{desc}</p></div>'
            f'<span class="{pill_cls}">{badge}</span>'
            '</div>'
            '</div>'
        )
    return (
        '<section id="supported-coins" class="cc-section">'
        '<div class="cc-section-head">'
        '<div>'
        '<h2 class="cc-section-title">Kenali Setiap Koin</h2>'
        '<p class="cc-section-sub">Mendukung 4 pecahan koin Rupiah yang paling umum digunakan sehari-hari.</p>'
        '</div>'
        '<div class="cc-carousel-btns">'
        f'<span class="cc-round-btn">{ICON_CHEVRON_LEFT}</span>'
        f'<span class="cc-round-btn dark">{ICON_CHEVRON_RIGHT}</span>'
        '</div>'
        '</div>'
        f'<div class="cc-coins-grid">{"".join(cards)}</div>'
        '</section>'
    )


def render_how_it_works(assets: dict) -> str:
    corner = f'<img class="cc-step-corner-img" src="{assets["coin_1000"]}" alt="Pemindaian koin"/>' if assets.get("coin_1000") else ""
    return (
        '<section id="how-it-works" class="cc-section">'
        '<div class="cc-section-head-center">'
        '<h2 class="cc-section-title">Menghitung Jadi Mudah!</h2>'
        '<p class="cc-section-sub">Tiga langkah sederhana untuk mengetahui jumlah dan total nilai koinmu.</p>'
        '</div>'
        '<div class="cc-steps-grid">'
        '<div class="cc-step-card">'
        f'<span class="cc-step-icon">{ICON_UPLOAD}</span>'
        '<div>'
        '<h3 class="cc-step-title">1. Unggah Foto</h3>'
        '<p class="cc-step-desc">Pilih foto dari galeri atau jepret langsung dari kamera mengarah lurus ke koin.</p>'
        '</div>'
        '</div>'
        '<div class="cc-step-card featured">'
        f'{corner}'
        f'<span class="cc-step-icon">{ICON_SCAN}</span>'
        '<div>'
        '<h3 class="cc-step-title">2. Deteksi AI</h3>'
        '<p class="cc-step-desc">Model AI menemukan lokasi tiap keping koin dan mengenali nominalnya secara otomatis.</p>'
        f'<a class="cc-step-link" href="#count-now">Coba Sekarang {ICON_ARROW_RIGHT}</a>'
        '</div>'
        '</div>'
        '<div class="cc-step-card">'
        f'<span class="cc-step-icon">{ICON_CHECK}</span>'
        '<div>'
        '<h3 class="cc-step-title">3. Lihat Hasil</h3>'
        '<p class="cc-step-desc">Dapatkan foto berlabel, rincian tiap pecahan, jumlah keping, dan total Rupiah.</p>'
        '</div>'
        '</div>'
        '</div>'
        '</section>'
    )


def render_results_panel(total_coins: int, total_value: int, counts: dict, nominal_values: dict, format_rupiah) -> str:
    dot_colors = {
        "1000": "#C0392B",
        "500": "#E6B800",
        "200": "#27AE60",
        "100": "#2980B9",
    }
    if total_coins == 0:
        return (
            '<div class="cc-result-card">'
            '<div class="cc-result-kpis">'
            '<div class="cc-kpi"><p class="cc-kpi-label">Total Koin</p><p class="cc-kpi-value">0</p></div>'
            '<div class="cc-kpi highlight"><p class="cc-kpi-label">Total Nilai</p><p class="cc-kpi-value">Rp0</p></div>'
            '</div>'
            '<div class="cc-empty-result">'
            'Belum ada koin yang terdeteksi. Coba foto ulang lurus dari atas dengan cahaya cukup terang dan koin tidak bertumpuk.'
            '</div>'
            '</div>'
        )

    rows = []
    for nom in ("1000", "500", "200", "100"):
        qty = counts.get(nom, 0)
        if qty > 0:
            subtotal = format_rupiah(qty * nominal_values[nom])
            rows.append(
                '<div class="cc-breakdown-row">'
                f'<div class="cc-row-left"><span class="cc-row-dot" style="background:{dot_colors[nom]};"></span>'
                f'<span>{format_rupiah(nominal_values[nom])}</span></div>'
                f'<span class="cc-row-mid">{qty} keping</span>'
                f'<span class="cc-row-right">{subtotal}</span>'
                '</div>'
            )

    return (
        '<div class="cc-result-card">'
        '<div class="cc-result-kpis">'
        f'<div class="cc-kpi"><p class="cc-kpi-label">Total Koin</p><p class="cc-kpi-value">{total_coins}</p></div>'
        f'<div class="cc-kpi highlight"><p class="cc-kpi-label">Total Nilai</p><p class="cc-kpi-value">{format_rupiah(total_value)}</p></div>'
        '</div>'
        '<p class="cc-breakdown-title">Rincian Pecahan</p>'
        f'{"".join(rows)}'
        '</div>'
    )


def render_promo(assets: dict) -> str:
    promo_img = f'<img src="{assets["promo"]}" alt="Menghitung koin Rupiah"/>' if assets.get("promo") else ""
    return (
        '<section id="about" class="cc-promo">'
        '<div class="cc-promo-media">'
        f'{promo_img}'
        '<div class="cc-promo-badge-bar">'
        '<strong>Berbasis AI</strong>'
        '<span>Dirancang untuk menghitung uang koin Rupiah praktis langsung dari foto ponsel.</span>'
        '</div>'
        '</div>'
        '<div>'
        '<div class="cc-promo-display">'
        '<div class="cc-promo-line">'
        '<span class="cc-promo-word">SETIAP</span>'
        '<span class="cc-promo-note">Hitung uang receh jadi lebih cepat, rapi, dan praktis bersama CoinCount.</span>'
        '</div>'
        '<div class="cc-promo-line">'
        '<span class="cc-promo-word">KOIN BERARTI.</span>'
        '</div>'
        '<div class="cc-promo-line">'
        '<span class="cc-promo-note">Cukup satu foto untuk mendapatkan rincian jumlah keping dan total nilai Rupiah.</span>'
        '<span class="cc-promo-word" style="color:var(--cc-primary);">PRAKTIS.</span>'
        '</div>'
        '</div>'
        f'<a class="cc-promo-cta-bar" href="#count-now"><span>Coba CoinCount Sekarang</span>{ICON_ARROW_RIGHT}</a>'
        '</div>'
        '</section>'
    )


def render_footer() -> str:
    return (
        '<footer class="cc-footer">'
        '<div class="cc-footer-brand">'
        f'<a class="cc-brand" href="#home"><span class="cc-brand-icon">{ICON_COIN}</span><span>CoinCount</span></a>'
        '<p>Aplikasi pendeteksi dan penghitung koin Rupiah otomatis berbasis computer vision.</p>'
        '</div>'
        '<div class="cc-footer-links">'
        '<a href="#home">Beranda</a>'
        '<a href="#count-now">Hitung Koin</a>'
        '<a href="#supported-coins">Jenis Koin</a>'
        '<a href="#how-it-works">Cara Kerja</a>'
        '<a href="#about">Tentang</a>'
        '</div>'
        '<div class="cc-footer-copy">'
        '<span>© 2026 CoinCount. Hak cipta dilindungi.</span>'
        '<span>Mendukung koin Rp100, Rp200, Rp500, dan Rp1.000</span>'
        '</div>'
        '</footer>'
    )
