% =====================================================================
% FILE: prolog_kb.pl
% KNOWLEDGE BASE EAS - MATEMATIKA DISKRIT / FIRST-ORDER LOGIC
% Kasus: Kucing terjebak di plafon rumah di Kompleks Asdi Karya.
% File ini menjadi satu-satunya tempat penyimpanan Facts dan Rules Prolog.
% Aplikasi Python hanya memuat KB dan menjalankan Query.
% =====================================================================

% ---------------------------------------------------------------------
% BAGIAN 1 - DEKLARASI PREDIKAT DINAMIS
% ---------------------------------------------------------------------
% Predikat berkondisi dapat berubah ketika pengguna memilih skenario.
% Predikat berstatus juga dapat berubah sesuai pilihan akses evakuasi.
% Fakta skenario pembanding disimpan di bagian akhir file ini.
:- dynamic berkondisi/2.
:- dynamic berstatus/2.

% ---------------------------------------------------------------------
% BAGIAN 2 - FACTS: JENIS ENTITAS DAN LOKASI
% ---------------------------------------------------------------------
% [ASUMSI] Kucing pada kasus berita dianggap bukan kucing peliharaan.
adalah(kucing_1, kucing_non_peliharaan).
% [HIPOTETIS] Kucing kedua digunakan sebagai entitas pembanding.
adalah(kucing_2, kucing_peliharaan).
% [BERITA] Rumah pada kasus berada di Kompleks Asdi Karya.
terletak_di(rumah_a, kompleks_asdi_karya).
% [HIPOTETIS] Rumah B dan C menjadi pembanding dalam model lingkungan.
terletak_di(rumah_b, kompleks_asdi_karya).
terletak_di(rumah_c, kompleks_asdi_karya).
% [ASUMSI] Kepadatan kompleks dikategorikan tinggi untuk model.
berkepadatan(kompleks_asdi_karya, tinggi).
% [ASUMSI] Hubungan kedekatan rumah digunakan untuk model lingkungan.
berdekatan_dengan(rumah_a, rumah_b).
berdekatan_dengan(rumah_b, rumah_c).
% [BERITA] Plafon merupakan bagian dari rumah A.
bagian_dari(plafon_a, rumah_a).
% [ASUMSI] Atap merupakan komponen bangunan rumah A.
bagian_dari(atap_a, rumah_a).

% ---------------------------------------------------------------------
% BAGIAN 3 - FACTS: KONDISI BANGUNAN DAN JALUR MASUK
% ---------------------------------------------------------------------
% [BERITA] Kondisi plafon digambarkan sempit dan tertutup.
bersifat(plafon_a, sempit).
bersifat(plafon_a, tertutup).
% [ASUMSI] Karakteristik tinggi dan tersembunyi digunakan dalam model.
bersifat(plafon_a, tinggi).
bersifat(plafon_a, tersembunyi).
% [ASUMSI] Atap memiliki celah yang dapat menjadi jalur masuk.
memiliki(atap_a, celah_terbuka).
% [ASUMSI] Plafon terhubung dengan atap.
terhubung_dengan(plafon_a, atap_a).
% [ASUMSI] Atap terhubung dengan area luar.
terhubung_dengan(atap_a, area_luar).

% ---------------------------------------------------------------------
% BAGIAN 4 - FACTS: KUCING DAN PENGHUNI
% ---------------------------------------------------------------------
% [BERITA] Penghuni A merupakan penghuni rumah A.
menghuni(penghuni_a, rumah_a).
% [ASUMSI] Kucing 1 berkeliaran di area Kompleks Asdi Karya.
berkeliaran_di(kucing_1, kompleks_asdi_karya).
% [HIPOTETIS] Kucing 2 digunakan sebagai pembanding.
berkeliaran_di(kucing_2, kompleks_asdi_karya).
% [MODUL 7] Predikat ini merupakan abstraksi tambahan tingkat lingkungan.
% Predikat ini bukan hasil rename dari predikat Modul 6.
kucing_liar_di_sekitar(kompleks_asdi_karya, ada).
% [ASUMSI] Kucing tertarik pada tempat tinggi dan tersembunyi.
tertarik_pada(kucing_1, tinggi).
tertarik_pada(kucing_1, tersembunyi).
% [BERITA] Kucing 1 ditemukan berada di plafon A.
berada_di(kucing_1, plafon_a).
% [ASUMSI] Kucing 1 tidak dapat menemukan jalan keluar.
tidak_dapat_menemukan(kucing_1, jalan_keluar).
% [ASUMSI] Penghuni belum menyadari risiko hewan masuk plafon.
tidak_menyadari(penghuni_a, risiko_hewan_masuk_plafon).
% [ASUMSI] Tidak dilakukan pemeriksaan pada plafon A.
tidak_memeriksa(penghuni_a, plafon_a).

% ---------------------------------------------------------------------
% BAGIAN 5 - FACTS: KRONOLOGI PENANGANAN
% ---------------------------------------------------------------------
% [BERITA] Penghuni mendengar suara aneh dari bagian rumah.
mendengar(penghuni_a, suara_aneh).
% [BERITA] Penghuni meminta bantuan kepada Damkar Banjar.
meminta_bantuan(penghuni_a, damkar_banjar).
% [BERITA] Damkar menerima laporan dari penghuni.
menerima_laporan_dari(damkar_banjar, penghuni_a).
% [BERITA] Petugas tiba di rumah A.
tiba_di(damkar_banjar, rumah_a).
% [BERITA] Petugas menemukan kucing 1.
menemukan(damkar_banjar, kucing_1).
% [BERITA] Petugas memastikan lokasi aman setelah penanganan.
memastikan(damkar_banjar, lokasi_aman).

% ---------------------------------------------------------------------
% BAGIAN 6 - FACTS: KONDISI AWAL DAN TINDAKAN
% ---------------------------------------------------------------------
% [BERITA] Kondisi awal mengikuti skenario kejadian yang dilaporkan.
berkondisi(kucing_1, tidak_bernyawa).
% [ASUMSI MODEL] Jika kondisi tidak bernyawa, tindakan adalah evakuasi.
tindakan_untuk_kondisi(tidak_bernyawa, evakuasi_bangkai).
% [REKOMENDASI MODEL] Jika masih hidup, lakukan evakuasi dan pemeriksaan.
tindakan_untuk_kondisi(hidup, evakuasi_dan_pemeriksaan_dokter_hewan).
% [ASUMSI MODEL] Akses utama dan alternatif pada kondisi awal tersedia.
berstatus(akses_utama, tersedia).
berstatus(akses_alternatif, tersedia).

% ---------------------------------------------------------------------
% BAGIAN 7 - RULES INFERENSI (MINIMAL 8 RULES)
% ---------------------------------------------------------------------
% Rule 1: Rumah rawan jika berada di area padat dan berdekatan dengan rumah lain.
rumah_rawan(Rumah) :-
    terletak_di(Rumah, Area),
    berkepadatan(Area, tinggi),
    berdekatan_dengan(Rumah, RumahLain).

% Rule 2: Jalur masuk ada jika plafon terhubung ke komponen bercelah dan area luar.
jalur_masuk(Plafon, Komponen) :-
    terhubung_dengan(Plafon, Komponen),
    memiliki(Komponen, celah_terbuka),
    terhubung_dengan(Komponen, area_luar).

% Rule 3: Kucing tertarik ke plafon jika sifat tempat sesuai dengan ketertarikannya.
tertarik_ke(Kucing, Plafon) :-
    tertarik_pada(Kucing, Sifat),
    bersifat(Plafon, Sifat).

% Rule 4: Plafon tidak memiliki jalur keluar mudah jika sempit dan tertutup.
tanpa_jalur_keluar_mudah(Plafon) :-
    bersifat(Plafon, sempit),
    bersifat(Plafon, tertutup).

% Rule 5: Kucing dapat masuk jika berkeliaran di area, rumah rawan, ada jalur,
% dan karakteristik plafon sesuai dengan ketertarikan kucing.
dapat_masuk(Kucing, Plafon) :-
    berkeliaran_di(Kucing, Area),
    kucing_liar_di_sekitar(Area, ada),
    terletak_di(Rumah, Area),
    rumah_rawan(Rumah),
    bagian_dari(Plafon, Rumah),
    jalur_masuk(Plafon, _),
    tertarik_ke(Kucing, Plafon).

% Rule 6: Kucing terjebak jika sudah masuk, berada di dalam,
% tidak memiliki jalur keluar mudah, dan tidak menemukan jalan keluar.
terjebak(Kucing, Plafon) :-
    dapat_masuk(Kucing, Plafon),
    berada_di(Kucing, Plafon),
    tanpa_jalur_keluar_mudah(Plafon),
    tidak_dapat_menemukan(Kucing, jalan_keluar).

% Rule 7: Kejadian terlambat disadari jika kucing terjebak,
% penghuni terkait belum menyadari risiko dan tidak memeriksa plafon.
terlambat_disadari(Kucing, Plafon) :-
    terjebak(Kucing, Plafon),
    bagian_dari(Plafon, Rumah),
    menghuni(Penghuni, Rumah),
    tidak_menyadari(Penghuni, risiko_hewan_masuk_plafon),
    tidak_memeriksa(Penghuni, Plafon).

% Rule 8: Akses utama dipilih jika tersedia; jika tidak, gunakan akses alternatif.
akses_dipakai(Akses) :-
    ( berstatus(akses_utama, tersedia), Akses = akses_utama
    ; berstatus(akses_utama, tidak_tersedia),
      berstatus(akses_alternatif, tersedia), Akses = akses_alternatif
    ).

% Rule 9: Tindakan penanganan ditentukan berdasarkan kondisi kucing.
penanganan(Kucing, Tindakan) :-
    menemukan(_, Kucing),
    berkondisi(Kucing, Kondisi),
    tindakan_untuk_kondisi(Kondisi, Tindakan).

% Rule 10: Kasus selesai jika laporan ditindaklanjuti, penanganan dilakukan,
% akses tersedia, dan petugas memastikan lokasi aman.
kasus_selesai(Rumah) :-
    mendengar(Penghuni, suara_aneh),
    meminta_bantuan(Penghuni, Damkar),
    menerima_laporan_dari(Damkar, Penghuni),
    tiba_di(Damkar, Rumah),
    menghuni(Penghuni, Rumah),
    menemukan(Damkar, Kucing),
    penanganan(Kucing, _),
    akses_dipakai(_),
    memastikan(Damkar, lokasi_aman).

% ---------------------------------------------------------------------
% BAGIAN 8 - DATA SKENARIO (PARALLEL WORLD)
% ---------------------------------------------------------------------
% Fakta skenario disimpan di KB, bukan ditulis sebagai fakta statis di Python.
% World 1: kondisi sesuai kejadian pada berita.
scenario_kondisi(world_1, kucing_1, tidak_bernyawa).
scenario_akses(world_1, akses_utama, tersedia).
scenario_akses(world_1, akses_alternatif, tersedia).
% World 2: skenario penyelamatan ketika kucing masih hidup.
scenario_kondisi(world_2, kucing_1, hidup).
scenario_akses(world_2, akses_utama, tersedia).
scenario_akses(world_2, akses_alternatif, tersedia).
% World 3: kucing masih hidup dan akses utama tidak dapat digunakan.
scenario_kondisi(world_3, kucing_1, hidup).
scenario_akses(world_3, akses_utama, tidak_tersedia).
scenario_akses(world_3, akses_alternatif, tersedia).

% ---------------------------------------------------------------------
% AKHIR KNOWLEDGE BASE
% ---------------------------------------------------------------------
