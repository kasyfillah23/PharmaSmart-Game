import pygame

BG_COLOR = (248, 250, 252)
CARD_BG = (255, 255, 255)
PRIMARY = (37, 99, 235)
SUCCESS = (16, 185, 129)
DANGER = (239, 68, 68)
AMBER = (245, 158, 11)
TEXT_MAIN = (30, 41, 59)
TEXT_MUTED = (100, 116, 139)
BORDER = (226, 232, 240)

tombol_siapkan_rect = pygame.Rect(0, 0, 0, 0)
tombol_bawa_rect = pygame.Rect(0, 0, 0, 0)
tombol_reset_cart_rect = pygame.Rect(0, 0, 0, 0)
tombol_restock_all_rect = pygame.Rect(0, 0, 0, 0)
tombol_selesai_rect = pygame.Rect(0, 0, 0, 0)
rect_obat_list = []


def draw_text(screen, text, font, color, x, y, center_x=False):
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if center_x:
        rect.centerx = x
    else:
        rect.x = x
    rect.y = y
    screen.blit(surf, rect)


def draw_button(screen, rect, text, font, bg_color, text_color):
    pygame.draw.rect(screen, bg_color, rect, border_radius=12)
    surf = font.render(text, True, text_color)
    screen.blit(surf, (rect.centerx - surf.get_width() // 2, rect.centery - surf.get_height() // 2))


def draw_header(screen, title_text, font_title, font_ui):
    pygame.draw.rect(screen, PRIMARY, (0, 0, screen.get_width(), 65))
    draw_text(screen, "PharmaSmart — Meja Pelayanan Apoteker", font_title, CARD_BG, 30, 19)

    pygame.draw.rect(screen, CARD_BG, (0, 65, screen.get_width(), 45))
    pygame.draw.line(screen, BORDER, (0, 110), (screen.get_width(), 110), 2)
    draw_text(screen, title_text, font_ui, TEXT_MAIN, screen.get_width() // 2, 78, center_x=True)


# --- GUI 1: DATA PASIEN & RESEP ---
def draw_gui_resep(screen, game_state, pasien):
    global tombol_siapkan_rect
    draw_header(screen, "GUI 1 — Data Pasien dan Resep Dokter", game_state.font_title, game_state.font_ui)

    card_kiri = pygame.Rect(50, 140, 435, 255)
    pygame.draw.rect(screen, CARD_BG, card_kiri, border_radius=15)
    pygame.draw.rect(screen, BORDER, card_kiri, 2, border_radius=15)

    draw_text(screen, "INFORMASI PASIEN", game_state.font_ui, PRIMARY, card_kiri.x + 20, card_kiri.y + 18)

    # Potret Pixel Art Pasien di kanan kartu informasi
    portrait = game_state.char_sprites.get(pasien.get_nama())
    if portrait:
        p_box = pygame.Rect(card_kiri.right - 92, card_kiri.y + 46, 72, 92)
        pygame.draw.rect(screen, BG_COLOR, p_box, border_radius=10)
        pygame.draw.rect(screen, BORDER, p_box, 1, border_radius=10)
        p_big = pygame.transform.scale(portrait, (56, 74))
        screen.blit(p_big, (p_box.centerx - 28, p_box.centery - 37))

    lines = [
        ("Nama", f": {pasien.get_nama()}"),
        ("Kategori", f": {pasien.get_kategori_umur()} ({pasien.get_umur()} th)"),
        ("Keluhan", f": {pasien.get_keluhan()}"),
    ]
    y_off = card_kiri.y + 58
    for label, val in lines:
        draw_text(screen, label, game_state.font_small, TEXT_MUTED, card_kiri.x + 20, y_off)
        draw_text(screen, val, game_state.font_small, TEXT_MAIN, card_kiri.x + 95, y_off)
        y_off += 34

    # Kotak Polymorphism Dosis
    dosis_box = pygame.Rect(card_kiri.x + 20, card_kiri.y + 178, card_kiri.width - 40, 54)
    pygame.draw.rect(screen, (239, 246, 255), dosis_box, border_radius=10)
    draw_text(screen, "Aturan Takaran (Polymorphism):", game_state.font_tiny, PRIMARY, dosis_box.x + 12, dosis_box.y + 6)
    draw_text(screen, pasien.ambil_dosis(), game_state.font_small, TEXT_MAIN, dosis_box.x + 12, dosis_box.y + 26)

    # Kartu Kanan (Resep Dokter)
    card_kanan = pygame.Rect(510, 140, 400, 255)
    pygame.draw.rect(screen, CARD_BG, card_kanan, border_radius=15)
    pygame.draw.rect(screen, BORDER, card_kanan, 2, border_radius=15)

    draw_text(screen, "DAFTAR RESEP DOKTER", game_state.font_ui, PRIMARY, card_kanan.x + 20, card_kanan.y + 18)

    y_off = card_kanan.y + 65
    for nama_obat, jumlah in pasien.get_resep().items():
        draw_text(screen, f"• {nama_obat}", game_state.font_ui, TEXT_MAIN, card_kanan.x + 25, y_off)
        draw_text(screen, f"{jumlah} Item", game_state.font_ui, SUCCESS, card_kanan.right - 95, y_off)
        y_off += 40

    tombol_siapkan_rect = pygame.Rect(50, 425, 860, 56)
    draw_button(screen, tombol_siapkan_rect, "MENUJU RAK OBAT UNTUK MERACIK  ➔", game_state.font_ui, PRIMARY, CARD_BG)


# --- GUI 2: ETALASE RAK OBAT & KERANJANG ---
def draw_gui_rak_obat(screen, game_state, pasien, daftar_obat, nampan):
    global tombol_bawa_rect, tombol_reset_cart_rect, tombol_restock_all_rect, rect_obat_list
    rect_obat_list = []
    draw_header(screen, f"GUI 2 — Pilih Obat Sesuai Resep ({pasien.get_nama()}: {pasien.get_resep()})", game_state.font_title, game_state.font_small)

    start_x, start_y = 45, 130
    lebar, tinggi = 175, 175
    spacing_x, spacing_y = 18, 18
    max_kolom = 3

    for i, obat in enumerate(daftar_obat):
        kolom = i % max_kolom
        baris = i // max_kolom
        ox = start_x + (kolom * (lebar + spacing_x))
        oy = start_y + (baris * (tinggi + spacing_y))

        rect_obat = pygame.Rect(ox, oy, lebar, tinggi)
        rect_obat_list.append(rect_obat)

        pygame.draw.rect(screen, CARD_BG, rect_obat, border_radius=12)
        pygame.draw.rect(screen, BORDER, rect_obat, 2, border_radius=12)

        jenis_cls = obat.__class__.__name__.replace("Obat", "")
        badge_col = PRIMARY if jenis_cls == "Tablet" else (AMBER if jenis_cls == "Sirup" else SUCCESS)
        pygame.draw.rect(screen, badge_col, (ox + 12, oy + 10, 62, 20), border_radius=6)
        draw_text(screen, jenis_cls, game_state.font_tiny, CARD_BG, ox + 43, oy + 12, center_x=True)

        icon_big = pygame.transform.scale(game_state.sprites[obat.get_icon_key()], (48, 48))
        screen.blit(icon_big, (rect_obat.centerx - 24, oy + 36))

        draw_text(screen, obat.get_nama_obat(), game_state.font_ui, TEXT_MAIN, rect_obat.centerx, oy + 92, center_x=True)
        draw_text(screen, f"Rp{obat.get_harga():,}", game_state.font_tiny, TEXT_MUTED, rect_obat.centerx, oy + 116, center_x=True)

        warna_stok = SUCCESS if obat.get_stok() > 0 else DANGER
        draw_text(screen, f"Stok: {obat.get_stok()}", game_state.font_small, warna_stok, rect_obat.centerx, oy + 140, center_x=True)

    tombol_restock_all_rect = pygame.Rect(45, 505, 561, 44)
    draw_button(screen, tombol_restock_all_rect, "RESTOCK SEMUA RAK OBAT (+3 STOK)", game_state.font_small, AMBER, CARD_BG)

    cart_rect = pygame.Rect(630, 130, 285, 295)
    pygame.draw.rect(screen, CARD_BG, cart_rect, border_radius=15)
    pygame.draw.rect(screen, PRIMARY, cart_rect, 2, border_radius=15)

    draw_text(screen, "NAMPAN RACIKAN", game_state.font_ui, PRIMARY, cart_rect.centerx, cart_rect.y + 14, center_x=True)
    pygame.draw.line(screen, BORDER, (cart_rect.x, cart_rect.y + 44), (cart_rect.right, cart_rect.y + 44), 2)

    hitung = {}
    for item in nampan:
        nama = item.get_nama_obat()
        hitung[nama] = hitung.get(nama, 0) + 1

    if not hitung:
        draw_text(screen, "Klik kartu obat di kiri", game_state.font_small, TEXT_MUTED, cart_rect.centerx, cart_rect.centery, center_x=True)
    else:
        y_off = cart_rect.y + 58
        for idx, (nama, jml) in enumerate(hitung.items()):
            draw_text(screen, f"{idx+1}. {nama}", game_state.font_ui, TEXT_MAIN, cart_rect.x + 18, y_off)
            draw_text(screen, f"x{jml}", game_state.font_ui, PRIMARY, cart_rect.right - 45, y_off)
            y_off += 34

    tombol_reset_cart_rect = pygame.Rect(630, 440, 285, 44)
    draw_button(screen, tombol_reset_cart_rect, "RESET NAMPAN", game_state.font_small, DANGER, CARD_BG)

    tombol_bawa_rect = pygame.Rect(630, 496, 285, 54)
    draw_button(screen, tombol_bawa_rect, "BAWA KE KASIR  ➔", game_state.font_ui, SUCCESS, CARD_BG)


# --- GUI 3: NOTA PEMBELIAN & EVALUASI RESEP ---
def draw_gui_nota(screen, game_state, hasil_transaksi):
    global tombol_selesai_rect
    draw_header(screen, "GUI 3 — Nota Pembelian & Evaluasi Pelayanan", game_state.font_title, game_state.font_ui)

    pasien = hasil_transaksi["pasien"]
    items = hasil_transaksi["items"]
    tepat = hasil_transaksi["tepat"]
    pesan_eval = hasil_transaksi["pesan"]
    koin_dapat = hasil_transaksi["koin"]
    bonus_cepat = hasil_transaksi["cepat"]

    banner_col = SUCCESS if tepat else DANGER
    eval_rect = pygame.Rect(140, 122, 680, 44)
    pygame.draw.rect(screen, banner_col, eval_rect, border_radius=12)
    teks_banner = (
        f"{pesan_eval}  (+{koin_dapat} Koin{' + Rush Tip!' if (tepat and bonus_cepat) else ''})"
        if tepat
        else f"{pesan_eval}  (-1 Reputasi)"
    )
    draw_text(screen, teks_banner, game_state.font_ui, CARD_BG, eval_rect.centerx, eval_rect.y + 11, center_x=True)

    nota_rect = pygame.Rect(140, 178, 680, 345)
    pygame.draw.rect(screen, CARD_BG, nota_rect, border_radius=14)
    pygame.draw.rect(screen, BORDER, nota_rect, 2, border_radius=14)

    # Potret Pasien di pojok kanan atas struk
    portrait = game_state.char_sprites.get(pasien.get_nama())
    if portrait:
        p_mini = pygame.transform.scale(portrait, (46, 60))
        screen.blit(p_mini, (nota_rect.right - 74, nota_rect.y + 14))

    draw_text(screen, f"Pasien: {pasien.get_nama()} ({pasien.get_kategori_umur()}, {pasien.get_umur()} th)", game_state.font_ui, TEXT_MAIN, nota_rect.x + 25, nota_rect.y + 16)
    draw_text(screen, f"Dosis: {pasien.ambil_dosis()}", game_state.font_small, PRIMARY, nota_rect.x + 25, nota_rect.y + 42)
    draw_text(screen, f"Resep Seharusnya: {pasien.get_resep()}", game_state.font_tiny, TEXT_MUTED, nota_rect.x + 25, nota_rect.y + 64)
    pygame.draw.line(screen, BORDER, (nota_rect.x + 20, nota_rect.y + 88), (nota_rect.right - 20, nota_rect.y + 88), 2)

    hitung = {}
    total_harga = 0
    for item in items:
        nama = item.get_nama_obat()
        total_harga += item.get_harga()
        if nama not in hitung:
            hitung[nama] = {"count": 1, "obj": item}
        else:
            hitung[nama]["count"] += 1

    y_off = nota_rect.y + 100
    for idx, (nama, data) in enumerate(hitung.items(), start=1):
        sub = data["count"] * data["obj"].get_harga()
        draw_text(screen, f"{idx}. {nama} x{data['count']}  (Rp{sub:,})", game_state.font_ui, TEXT_MAIN, nota_rect.x + 25, y_off)
        y_off += 23
        draw_text(screen, f"↳ {data['obj'].cara_minum()}", game_state.font_small, TEXT_MUTED, nota_rect.x + 42, y_off)
        y_off += 35

    pygame.draw.line(screen, BORDER, (nota_rect.x + 20, nota_rect.bottom - 48), (nota_rect.right - 20, nota_rect.bottom - 48), 2)
    draw_text(screen, f"Total Tagihan: Rp{total_harga:,}", game_state.font_ui, SUCCESS, nota_rect.right - 250, nota_rect.bottom - 36)

    tombol_selesai_rect = pygame.Rect(140, 540, 680, 52)
    draw_button(screen, tombol_selesai_rect, "CETAK STRUK & SELESAI  [Klik atau SPASI]", game_state.font_ui, PRIMARY, CARD_BG)


def draw_gui(screen, game_state):
    screen.fill(BG_COLOR)
    if game_state.gui_step == 1:
        draw_gui_resep(screen, game_state, game_state.pasien_aktif)
    elif game_state.gui_step == 2:
        draw_gui_rak_obat(screen, game_state, game_state.pasien_aktif, game_state.daftar_obat, game_state.apotek.get_nampan())
    elif game_state.gui_step == 3:
        draw_gui_nota(screen, game_state, game_state.hasil_transaksi)


def handle_gui_event(event, game_state):
    if game_state.gui_step == 1:
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and tombol_siapkan_rect.collidepoint(pygame.mouse.get_pos())) or (
            event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN)
        ):
            game_state.set_toast("Berjalan ke Rak Obat (Kiri/Kanan Bawah) dan tekan [E] untuk meracik!", 3500)
            return True

    elif game_state.gui_step == 2:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pygame.mouse.get_pos()
            for i, rect in enumerate(rect_obat_list):
                if rect.collidepoint(mouse_pos):
                    obat = game_state.daftar_obat[i]
                    game_state.apotek.tambah_ke_nampan(obat)
                    break

            if tombol_reset_cart_rect.collidepoint(mouse_pos):
                game_state.apotek.reset_nampan(kembalikan_stok=True)

            elif tombol_restock_all_rect.collidepoint(mouse_pos):
                for ob in game_state.daftar_obat:
                    ob.tambah_stok(3)

            elif tombol_bawa_rect.collidepoint(mouse_pos) and len(game_state.apotek.get_nampan()) > 0:
                game_state.set_toast("Bawa obat ke Meja Kasir (Dispensing Counter) dan tekan [E]!", 3500)
                return True

    elif game_state.gui_step == 3:
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and tombol_selesai_rect.collidepoint(pygame.mouse.get_pos())) or (
            event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN)
        ):
            game_state.apotek.reset_nampan(kembalikan_stok=False)
            game_state.pasien_aktif = None
            game_state.hasil_transaksi = None
            return True

    return False