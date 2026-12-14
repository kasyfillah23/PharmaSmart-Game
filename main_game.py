import math
import os
import pygame
import sys
import gui_screens
from models import (
    Apotek,
    POOL_KARAKTER,
    antrean_pasien,
    panggil_antrean,
    tambah_antrean,
    buat_pasien_acak,
    inisialisasi_data_game,
)

WIDTH, HEIGHT = 960, 640
FPS = 60

WHITE = (255, 255, 255)
BLACK = (20, 25, 35)
FLOOR_COLOR = (238, 243, 249)
GRID_COLOR = (224, 232, 242)
COUNTER_WALL = (215, 224, 235)
COUNTER_TRIM = (148, 163, 184)
APOTHEK_COAT = (255, 255, 255)
APOTHEK_SKIN = (245, 200, 165)
BLUE_ACCENT = (37, 99, 235)
GREEN_ACCENT = (16, 185, 129)
AMBER_ACCENT = (245, 158, 11)
RED_ACCENT = (239, 68, 68)
TEXT_MUTED = (100, 116, 139)


class GamePharmaSmart:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("PharmaSmart — Simulasi Apoteker 2D")
        self.clock = pygame.time.Clock()

        self.font_title = pygame.font.SysFont("arial", 22, bold=True)
        self.font_ui = pygame.font.SysFont("arial", 16, bold=True)
        self.font_small = pygame.font.SysFont("arial", 13, bold=True)
        self.font_tiny = pygame.font.SysFont("arial", 12)

        # --- BGM LOOP ---
        self.musik_aktif = False
        self.is_muted = False
        for audio_name in ("bgm_apotek.ogg", "bgm_apotek.mp3"):
            bgm_path = os.path.join("assets", audio_name)
            if os.path.exists(bgm_path):
                try:
                    pygame.mixer.music.load(bgm_path)
                    pygame.mixer.music.set_volume(0.25)
                    pygame.mixer.music.play(-1)
                    self.musik_aktif = True
                    break
                except pygame.error:
                    pass

        # Objek OOP Utama
        self.apotek = Apotek(koin_awal=0, reputasi_awal=3)
        self.daftar_obat = inisialisasi_data_game()
        self.sprites = self.load_all_sprites()
        self.furniture = self.load_furniture_sprites()
        self.apoteker_sprite, self.char_sprites = self.load_character_sprites()

        self.state = "TOP_DOWN"
        self.gui_step = 1
        self.pasien_aktif = None
        self.hasil_transaksi = None

        # Timer spawn pasien otomatis (setiap 7 detik)
        self.last_spawn_time = pygame.time.get_ticks()
        self.spawn_interval = 7000

        self.toast_text = "Dekati Meja Kasir lalu tekan [E] untuk menerima pasien pertama! ([M] Mute Musik)"
        self.toast_timer = pygame.time.get_ticks() + 6000

        # --- TATA LETAK BERSIH 4 FURNITUR UTAMA ---
        self.sekat_kiri = pygame.Rect(40, 292, 345, 24)
        self.sekat_kanan = pygame.Rect(575, 292, 345, 24)
        self.meja_kasir = pygame.Rect(385, 265, 190, 68)
        self.zona_kasir = pygame.Rect(395, 333, 170, 56)

        self.rak_gondola = pygame.Rect(105, 445, 130, 120)
        self.zona_gondola = self.rak_gondola.inflate(55, 45)

        self.rak_bin = pygame.Rect(725, 445, 130, 120)
        self.zona_bin = self.rak_bin.inflate(55, 45)

        self.tower_retur = pygame.Rect(435, 495, 90, 90)
        self.zona_retur = self.tower_retur.inflate(50, 40)

        self.obstacles = [
            self.sekat_kiri,
            self.sekat_kanan,
            self.meja_kasir,
            self.rak_gondola,
            self.rak_bin,
            self.tower_retur,
        ]

        # Hitbox karakter Apoteker
        self.player = pygame.Rect(462, 415, 36, 36)
        self.player_speed = 4.5

    def load_all_sprites(self):
        loaded = {}
        for ob in self.daftar_obat:
            key = ob.get_icon_key()
            path = os.path.join("assets", key)
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                loaded[key] = pygame.transform.scale(img, (34, 34))
            else:
                surf = pygame.Surface((34, 34), pygame.SRCALPHA)
                col = ob.get_warna()
                cls_name = ob.__class__.__name__
                if cls_name == "ObatSirup":
                    pygame.draw.rect(surf, (200, 210, 225), (11, 3, 12, 6), border_radius=2)
                    pygame.draw.rect(surf, col, (7, 9, 20, 22), border_radius=5)
                    pygame.draw.rect(surf, WHITE, (10, 15, 14, 8))
                elif cls_name == "ObatKapsul":
                    pygame.draw.rect(surf, col, (5, 10, 24, 14), border_radius=7)
                    pygame.draw.rect(surf, WHITE, (17, 10, 12, 14), border_radius=7)
                else:
                    pygame.draw.circle(surf, col, (17, 17), 13)
                    pygame.draw.line(surf, WHITE, (9, 17), (25, 17), 2)
                loaded[key] = surf
        return loaded

    def load_furniture_sprites(self):
        files = {
            "counter": ("pharmacist_dispensing_counter.png", (150, 130)),
            "gondola": ("otc_medicine_gondola.png", (130, 130)),
            "bin_shelf": ("prescription_bin_shelving.png", (130, 130)),
            "vitamin": ("vitamin_tower_display.png", (95, 95)),
        }
        loaded = {}
        for key, (filename, size) in files.items():
            path = os.path.join("assets", filename)
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                loaded[key] = pygame.transform.scale(img, size)
        return loaded

    def load_character_sprites(self):
        """Memuat sprite Apoteker.png dan seluruh 12 sprite pasien dari folder assets/."""
        apoteker_img = None
        apotek_path = os.path.join("assets", "Apoteker.png")
        if os.path.exists(apotek_path):
            raw = pygame.image.load(apotek_path).convert_alpha()
            apoteker_img = pygame.transform.scale(raw, (44, 58))

        pasien_imgs = {}
        for nama, _ in POOL_KARAKTER:
            p_path = os.path.join("assets", f"{nama}.png")
            if os.path.exists(p_path):
                raw_p = pygame.image.load(p_path).convert_alpha()
                pasien_imgs[nama] = pygame.transform.scale(raw_p, (40, 52))

        return apoteker_img, pasien_imgs

    def draw_star_icon(self, cx, cy, r_outer, filled: bool):
        points = []
        r_inner = r_outer * 0.45
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            r = r_outer if i % 2 == 0 else r_inner
            points.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
        color = AMBER_ACCENT if filled else (71, 85, 105)
        pygame.draw.polygon(self.screen, color, points)

    def set_toast(self, pesan: str, durasi_ms: int = 3000):
        self.toast_text = pesan
        self.toast_timer = pygame.time.get_ticks() + durasi_ms

    def cek_zona_aktif(self):
        if self.player.colliderect(self.zona_kasir):
            return "KASIR"
        if self.player.colliderect(self.zona_gondola) or self.player.colliderect(self.zona_bin):
            return "RAK_OBAT"
        if self.player.colliderect(self.zona_retur):
            return "RETUR"
        return None

    def handle_movement(self):
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx = -self.player_speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx = self.player_speed
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy = -self.player_speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy = self.player_speed

        self.player.x = max(20, min(WIDTH - 20 - self.player.width, self.player.x + dx))
        for obs in self.obstacles:
            if self.player.colliderect(obs):
                if dx > 0:
                    self.player.right = obs.left
                elif dx < 0:
                    self.player.left = obs.right

        self.player.y = max(68, min(HEIGHT - 20 - self.player.height, self.player.y + dy))
        for obs in self.obstacles:
            if self.player.colliderect(obs):
                if dy > 0:
                    self.player.bottom = obs.top
                elif dy < 0:
                    self.player.top = obs.bottom

    def draw_order_ticket_hud(self):
        ticket = pygame.Rect(20, 74, 265, 185)
        pygame.draw.rect(self.screen, WHITE, ticket, border_radius=14)

        target_p = self.pasien_aktif if self.pasien_aktif else (antrean_pasien[0] if antrean_pasien else None)
        header_col = GREEN_ACCENT if self.pasien_aktif else BLUE_ACCENT
        header_lbl = "SEDANG DILAYANI (RESEP)" if self.pasien_aktif else "ANTRIAN TERDEPAN"

        pygame.draw.rect(self.screen, header_col, ticket, 2, border_radius=14)
        pygame.draw.rect(self.screen, header_col, (ticket.x, ticket.y, ticket.width, 30), border_top_left_radius=12, border_top_right_radius=12)
        hdr = self.font_tiny.render(header_lbl, True, WHITE)
        self.screen.blit(hdr, (ticket.x + 14, ticket.y + 7))

        if target_p:
            nama_txt = self.font_ui.render(f"{target_p.get_nama()} ({target_p.get_kategori_umur()}, {target_p.get_umur()}th)", True, BLACK)
            keluhan_txt = self.font_tiny.render(f"Keluhan: {target_p.get_keluhan()}", True, TEXT_MUTED)
            dosis_txt = self.font_tiny.render(target_p.ambil_dosis(), True, BLUE_ACCENT)

            self.screen.blit(nama_txt, (ticket.x + 14, ticket.y + 38))
            self.screen.blit(keluhan_txt, (ticket.x + 14, ticket.y + 58))
            self.screen.blit(dosis_txt, (ticket.x + 14, ticket.y + 76))

            pygame.draw.line(self.screen, GRID_COLOR, (ticket.x + 12, ticket.y + 96), (ticket.right - 12, ticket.y + 96), 2)

            if self.pasien_aktif:
                y_r = ticket.y + 104
                for nama_ob, jml in target_p.get_resep().items():
                    item_txt = self.font_small.render(f"• {nama_ob}  x{jml}", True, BLACK)
                    self.screen.blit(item_txt, (ticket.x + 16, y_r))
                    y_r += 22
            else:
                hint = self.font_tiny.render("Temui di Kasir [E] untuk buka resep", True, AMBER_ACCENT)
                self.screen.blit(hint, (ticket.x + 16, ticket.y + 118))
        else:
            kosong = self.font_small.render("Menunggu pasien datang...", True, TEXT_MUTED)
            self.screen.blit(kosong, (ticket.centerx - kosong.get_width() // 2, ticket.centery + 10))

    def draw_environment(self):
        self.screen.fill(FLOOR_COLOR)
        for x in range(0, WIDTH, 48):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 60), (x, HEIGHT))
        for y in range(60, HEIGHT, 48):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (WIDTH, y))

        # Top HUD Bar
        pygame.draw.rect(self.screen, BLACK, (0, 0, WIDTH, 60))
        judul = self.font_title.render("PHARMASMART", True, WHITE)
        self.screen.blit(judul, (24, 17))

        rep_lbl = self.font_ui.render("Reputasi:", True, AMBER_ACCENT)
        self.screen.blit(rep_lbl, (345, 20))
        for i in range(self.apotek.get_max_reputasi()):
            self.draw_star_icon(435 + i * 24, 29, 10, i < self.apotek.get_reputasi())

        hud_right = self.font_ui.render(
            f"|   Antrean: {len(antrean_pasien)}/4   |   Dilayani: {self.apotek.get_pasien_dilayani()}   |   Koin: {self.apotek.get_koin()}",
            True,
            AMBER_ACCENT,
        )
        self.screen.blit(hud_right, (515, 20))

        zona = self.cek_zona_aktif()

        # 1. Pembatas Ruang & Meja Dispensing Counter
        for sekat in (self.sekat_kiri, self.sekat_kanan):
            pygame.draw.rect(self.screen, COUNTER_WALL, sekat, border_radius=6)
            pygame.draw.rect(self.screen, COUNTER_TRIM, sekat, 2, border_radius=6)

        kasir_bg = (187, 247, 208) if zona == "KASIR" else (219, 234, 254)
        pygame.draw.rect(self.screen, kasir_bg, self.zona_kasir, border_radius=10)
        pygame.draw.rect(self.screen, BLUE_ACCENT, self.zona_kasir, 2, border_radius=10)
        lbl_k = self.font_tiny.render("Meja Kasir [E]", True, BLUE_ACCENT)
        self.screen.blit(lbl_k, (self.zona_kasir.centerx - lbl_k.get_width() // 2, self.zona_kasir.bottom - 20))

        if "counter" in self.furniture:
            cnt = self.furniture["counter"]
            self.screen.blit(cnt, (self.meja_kasir.centerx - cnt.get_width() // 2, self.meja_kasir.y - 38))
        else:
            pygame.draw.rect(self.screen, (95, 65, 45), self.meja_kasir, border_radius=10)

        # 2. Rak Obat Kiri
        dekat_gondola = self.player.colliderect(self.zona_gondola)
        pygame.draw.rect(self.screen, (220, 252, 231) if dekat_gondola else (226, 232, 240), self.zona_gondola, border_radius=16)
        pygame.draw.rect(self.screen, GREEN_ACCENT if dekat_gondola else COUNTER_TRIM, self.zona_gondola, 2, border_radius=16)
        if "gondola" in self.furniture:
            g_img = self.furniture["gondola"]
            self.screen.blit(g_img, (self.rak_gondola.centerx - g_img.get_width() // 2, self.rak_gondola.y - 10))
        else:
            pygame.draw.rect(self.screen, BLUE_ACCENT, self.rak_gondola, border_radius=10)
        lbl_g = self.font_small.render("RAK OBAT [E]", True, BLACK)
        self.screen.blit(lbl_g, (self.rak_gondola.centerx - lbl_g.get_width() // 2, self.rak_gondola.bottom + 4))

        # 3. Rak Obat Kanan
        dekat_bin = self.player.colliderect(self.zona_bin)
        pygame.draw.rect(self.screen, (220, 252, 231) if dekat_bin else (226, 232, 240), self.zona_bin, border_radius=16)
        pygame.draw.rect(self.screen, GREEN_ACCENT if dekat_bin else COUNTER_TRIM, self.zona_bin, 2, border_radius=16)
        if "bin_shelf" in self.furniture:
            b_img = self.furniture["bin_shelf"]
            self.screen.blit(b_img, (self.rak_bin.centerx - b_img.get_width() // 2, self.rak_bin.y - 10))
        else:
            pygame.draw.rect(self.screen, BLUE_ACCENT, self.rak_bin, border_radius=10)
        lbl_b = self.font_small.render("RAK OBAT [E]", True, BLACK)
        self.screen.blit(lbl_b, (self.rak_bin.centerx - lbl_b.get_width() // 2, self.rak_bin.bottom + 4))

        # 4. Tower Display / Tempat Retur Obat
        dekat_retur = self.player.colliderect(self.zona_retur)
        pygame.draw.rect(self.screen, (254, 226, 226) if dekat_retur else (226, 232, 240), self.zona_retur, border_radius=16)
        pygame.draw.rect(self.screen, RED_ACCENT if dekat_retur else COUNTER_TRIM, self.zona_retur, 2, border_radius=16)
        if "vitamin" in self.furniture:
            v_img = self.furniture["vitamin"]
            self.screen.blit(v_img, (self.tower_retur.centerx - v_img.get_width() // 2, self.tower_retur.y - 6))
        else:
            pygame.draw.rect(self.screen, RED_ACCENT, self.tower_retur, border_radius=10)
        lbl_v = self.font_tiny.render("RETUR / BUANG [E]", True, RED_ACCENT)
        self.screen.blit(lbl_v, (self.tower_retur.centerx - lbl_v.get_width() // 2, self.tower_retur.bottom + 2))

        self.draw_order_ticket_hud()

    def draw_single_patient(self, p, px, py, label_prefix):
        kat = p.get_kategori_umur()
        sprite = self.char_sprites.get(p.get_nama())

        if sprite:
            self.screen.blit(sprite, (px - sprite.get_width() // 2, py - sprite.get_height() // 2))
        else:
            warna_baju = RED_ACCENT if kat == "Anak" else (AMBER_ACCENT if kat == "Lansia" else BLUE_ACCENT)
            pygame.draw.circle(self.screen, warna_baju, (px, py), 18)
            pygame.draw.circle(self.screen, APOTHEK_SKIN, (px, py - 5), 10)

        # Bar Kesabaran di kiri karakter
        rasio = p.get_rasio_kesabaran()
        bar_w, bar_h = 64, 9
        bar_x = px - 94
        bar_y = py - 4
        pygame.draw.rect(self.screen, (203, 213, 225), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
        bar_col = GREEN_ACCENT if rasio > 0.5 else (AMBER_ACCENT if rasio > 0.25 else RED_ACCENT)
        pygame.draw.rect(self.screen, bar_col, (bar_x, bar_y, int(bar_w * rasio), bar_h), border_radius=4)

        # Label Nama & Kategori di kanan karakter
        tag = self.font_small.render(f"{label_prefix} {p.get_nama()} ({kat})", True, BLACK)
        self.screen.blit(tag, (px + 26, py - 8))

    def draw_patients_and_player(self):
        start_x = 480
        if self.pasien_aktif:
            self.draw_single_patient(self.pasien_aktif, start_x, 224, "[Dilayani]")
            queue_start_y = 166
        else:
            queue_start_y = 224

        for idx, p in enumerate(antrean_pasien):
            py = queue_start_y - (idx * 54)
            if py > 72:
                self.draw_single_patient(p, start_x, py, f"#{idx+1}")

        # Karakter Apoteker (menggunakan Apoteker.png jika tersedia)
        if self.apoteker_sprite:
            ax = self.player.centerx - self.apoteker_sprite.get_width() // 2
            ay = self.player.bottom - self.apoteker_sprite.get_height()
            self.screen.blit(self.apoteker_sprite, (ax, ay))
            head_top = ay
        else:
            pygame.draw.rect(self.screen, APOTHEK_COAT, self.player, border_radius=10)
            pygame.draw.rect(self.screen, GREEN_ACCENT, self.player, 3, border_radius=10)
            pygame.draw.circle(self.screen, APOTHEK_SKIN, (self.player.centerx, self.player.centery - 4), 10)
            head_top = self.player.top

        # Obat di Nampan Melayang di Atas Kepala Apoteker
        nampan = self.apotek.get_nampan()
        if nampan:
            total_w = len(nampan) * 30
            start_nx = self.player.centerx - total_w // 2
            ny = head_top - 36
            pygame.draw.rect(self.screen, WHITE, (start_nx - 4, ny - 2, total_w + 8, 32), border_radius=8)
            pygame.draw.rect(self.screen, BLUE_ACCENT, (start_nx - 4, ny - 2, total_w + 8, 32), 2, border_radius=8)
            for i, ob in enumerate(nampan):
                mini_icon = pygame.transform.scale(self.sprites[ob.get_icon_key()], (26, 26))
                self.screen.blit(mini_icon, (start_nx + i * 30 + 2, ny + 1))

        # Prompt Aksi Dinamis
        zona = self.cek_zona_aktif()
        prompt = ""
        if zona == "KASIR":
            if self.pasien_aktif and nampan:
                prompt = "[E] Serahkan Obat ke Pasien & Cetak Struk"
            elif self.pasien_aktif:
                prompt = "[E] Lihat Ulang Kartu Resep Pasien"
            elif antrean_pasien:
                prompt = "[E] Terima Pasien Terdepan & Baca Resep"
        elif zona == "RAK_OBAT":
            prompt = "[E] Buka Etalase Rak Obat (GUI)   |   [R] Restock (+3 Stok)"
        elif zona == "RETUR" and nampan:
            prompt = "[E] Kembalikan / Kosongkan Obat di Nampan"

        if prompt:
            p_surf = self.font_small.render(prompt, True, GREEN_ACCENT)
            p_rect = pygame.Rect(WIDTH // 2 - p_surf.get_width() // 2 - 16, 72, p_surf.get_width() + 32, 32)
            pygame.draw.rect(self.screen, BLACK, p_rect, border_radius=8)
            self.screen.blit(p_surf, (p_rect.x + 16, p_rect.y + 8))

        # Toast Notifikasi Bawah
        if pygame.time.get_ticks() < self.toast_timer:
            t_surf = self.font_small.render(self.toast_text, True, WHITE)
            t_rect = pygame.Rect(WIDTH // 2 - t_surf.get_width() // 2 - 16, HEIGHT - 32, t_surf.get_width() + 32, 26)
            pygame.draw.rect(self.screen, (30, 41, 59), t_rect, border_radius=8)
            self.screen.blit(t_surf, (t_rect.x + 16, t_rect.y + 5))

    def draw_game_over(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 23, 42, 215))
        self.screen.blit(overlay, (0, 0))

        box = pygame.Rect(WIDTH // 2 - 240, HEIGHT // 2 - 130, 480, 260)
        pygame.draw.rect(self.screen, WHITE, box, border_radius=18)
        pygame.draw.rect(self.screen, RED_ACCENT, box, 3, border_radius=18)

        t1 = self.font_title.render("SHIFT SELESAI — REPUTASI HABIS", True, RED_ACCENT)
        t2 = self.font_ui.render(f"Total Pasien Dilayani : {self.apotek.get_pasien_dilayani()}", True, BLACK)
        t3 = self.font_ui.render(f"Total Koin Terkumpul  : {self.apotek.get_koin()} Koin", True, BLACK)
        t4 = self.font_ui.render("Tekan [R] untuk Mulai Shift Baru", True, BLUE_ACCENT)

        self.screen.blit(t1, (box.centerx - t1.get_width() // 2, box.y + 35))
        self.screen.blit(t2, (box.centerx - t2.get_width() // 2, box.y + 95))
        self.screen.blit(t3, (box.centerx - t3.get_width() // 2, box.y + 130))
        self.screen.blit(t4, (box.centerx - t4.get_width() // 2, box.y + 190))

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            now = pygame.time.get_ticks()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                # Tombol [M] untuk Mute / Unmute BGM kapan saja
                if event.type == pygame.KEYDOWN and event.key == pygame.K_m and self.musik_aktif:
                    self.is_muted = not self.is_muted
                    if self.is_muted:
                        pygame.mixer.music.pause()
                        self.set_toast("Musik latar di-mute [M]", 1800)
                    else:
                        pygame.mixer.music.unpause()
                        self.set_toast("Musik latar dinyalakan [M]", 1800)
                    continue

                if self.state == "GUI_MODE":
                    if gui_screens.handle_gui_event(event, self):
                        self.state = "TOP_DOWN"
                    continue

                if event.type == pygame.KEYDOWN:
                    if self.apotek.is_game_over():
                        if event.key == pygame.K_r:
                            self.apotek.reset()
                            self.daftar_obat = inisialisasi_data_game()
                            self.pasien_aktif = None
                    else:
                        zona = self.cek_zona_aktif()

                        if event.key == pygame.K_e:
                            if zona == "KASIR":
                                if self.pasien_aktif is None:
                                    if antrean_pasien:
                                        self.pasien_aktif = panggil_antrean()
                                        self.gui_step = 1
                                        self.state = "GUI_MODE"
                                    else:
                                        self.set_toast("Belum ada pasien yang mengantre.")
                                else:
                                    nampan = self.apotek.get_nampan()
                                    if len(nampan) == 0:
                                        self.gui_step = 1
                                        self.state = "GUI_MODE"
                                    else:
                                        tepat, pesan = self.pasien_aktif.evaluasi_resep(nampan)
                                        cepat = self.pasien_aktif.get_rasio_kesabaran() > 0.5
                                        koin_dapat = self.apotek.proses_pelayanan(tepat, cepat)
                                        self.hasil_transaksi = {
                                            "pasien": self.pasien_aktif,
                                            "items": list(nampan),
                                            "tepat": tepat,
                                            "pesan": pesan,
                                            "koin": koin_dapat,
                                            "cepat": cepat,
                                        }
                                        self.gui_step = 3
                                        self.state = "GUI_MODE"

                            elif zona == "RAK_OBAT":
                                if self.pasien_aktif is None:
                                    self.set_toast("Terima pasien di Meja Kasir [E] terlebih dahulu untuk baca resep!", 3000)
                                else:
                                    self.gui_step = 2
                                    self.state = "GUI_MODE"

                            elif zona == "RETUR":
                                if self.apotek.reset_nampan(kembalikan_stok=True):
                                    self.set_toast("Obat di nampan dikembalikan ke rak!", 2200)
                                else:
                                    self.set_toast("Nampan sudah kosong.", 1800)

                        elif event.key == pygame.K_r and zona == "RAK_OBAT":
                            for ob in self.daftar_obat:
                                ob.tambah_stok(3)
                            self.set_toast("Seluruh stok obat di rak berhasil di-restock (+3)!", 2500)

            if not self.apotek.is_game_over():
                if self.state == "TOP_DOWN":
                    self.handle_movement()

                if self.pasien_aktif and self.gui_step != 3:
                    self.pasien_aktif.kurangi_kesabaran(dt)
                    if self.pasien_aktif.is_kabur():
                        nama_kabur = self.pasien_aktif.get_nama()
                        self.pasien_aktif = None
                        self.apotek.reset_nampan(kembalikan_stok=True)
                        self.apotek.pasien_kabur()
                        self.state = "TOP_DOWN"
                        self.set_toast(f"WAKTU HABIS! {nama_kabur} pulang karena terlalu lama menunggu! (-1 Reputasi)", 3800)

                kabur_list = []
                for p in antrean_pasien:
                    p.kurangi_kesabaran(dt)
                    if p.is_kabur():
                        kabur_list.append(p)

                for p_kabur in kabur_list:
                    antrean_pasien.remove(p_kabur)
                    self.apotek.pasien_kabur()
                    self.set_toast(f"PERINGATAN! {p_kabur.get_nama()} di antrean pulang marah! (-1 Reputasi)", 3500)

                if now - self.last_spawn_time >= self.spawn_interval:
                    self.last_spawn_time = now
                    if len(antrean_pasien) < 4:
                        baru = buat_pasien_acak()
                        tambah_antrean(baru)
                        if self.state == "TOP_DOWN":
                            self.set_toast(f"Pasien baru datang: {baru.get_nama()} ({baru.get_kategori_umur()})", 2500)

            if self.state == "TOP_DOWN":
                self.draw_environment()
                self.draw_patients_and_player()
                if self.apotek.is_game_over():
                    self.draw_game_over()
            elif self.state == "GUI_MODE":
                gui_screens.draw_gui(self.screen, self)

            pygame.display.flip()


if __name__ == "__main__":
    game = GamePharmaSmart()
    game.run()