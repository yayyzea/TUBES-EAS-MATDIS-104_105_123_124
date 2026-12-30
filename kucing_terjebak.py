# =====================================================================
# FILE: app_inferensi_kebijakan.py
# APLIKASI STREAMLIT - SISTEM INFERENSI KEBIJAKAN BERBASIS FOL
# Kasus: Kucing terjebak di plafon rumah di Kompleks Asdi Karya.
# Facts dan Rules disimpan terpisah di file prolog_kb.pl.
# Aplikasi ini berfungsi untuk memuat KB, memilih skenario, dan menguji query.
# =====================================================================

# ---------------------------------------------------------------------
# BAGIAN 1 - IMPORT LIBRARY
# ---------------------------------------------------------------------
from pathlib import Path
from textwrap import dedent
import re
import streamlit as st
from pyswip import Prolog

# ---------------------------------------------------------------------
# BAGIAN 2 - KONFIGURASI HALAMAN DAN LOKASI FILE
# ---------------------------------------------------------------------
# Konfigurasi tampilan dilakukan sebelum komponen Streamlit lainnya.
st.set_page_config(
    page_title="Sistem Inferensi Kebijakan FOL",
    page_icon="🐈",
    layout="wide"
)

# Folder aplikasi ditentukan dari lokasi file Python ini.
BASE_DIR = Path(__file__).resolve().parent

# Knowledge Base harus berada satu folder dengan aplikasi.
KB_PATH = BASE_DIR / "prolog_kb.pl"

# ---------------------------------------------------------------------
# BAGIAN 3 - PILIHAN SKENARIO
# ---------------------------------------------------------------------
# Pilihan berikut hanya label antarmuka.
# Fakta skenario sebenarnya tetap disimpan di prolog_kb.pl.
WORLD_OPTIONS = {
    "World 1 - Kondisi pada berita": "world_1",
    "World 2 - Rescue saat kucing masih hidup": "world_2",
    "World 3 - Menggunakan akses alternatif": "world_3",
}

# ---------------------------------------------------------------------
# BAGIAN 4 - DAFTAR 8 QUERY WAJIB & RULES
# ---------------------------------------------------------------------
# Setiap query menguji hasil inferensi yang berasal dari Knowledge Base.
# Query ketujuh menguji rantai tiga langkah:
# dapat_masuk -> terjebak -> terlambat_disadari.
QUERY_LIST = [
    {
        "name": "Q1 - Rumah Rawan",
        "query": "rumah_rawan(Rumah)",
        "description": "Mencari rumah yang berada di area padat dan berdekatan dengan rumah lain.",
    },
    {
        "name": "Q5 - Potensi Masuk",
        "query": "dapat_masuk(Kucing, Plafon)",
        "description": "Menguji apakah kucing dapat masuk ke plafon berdasarkan hubungan fakta dan rules.",
    },
    {
        "name": "Q2 - Jalur Masuk",
        "query": "jalur_masuk(plafon_a, Komponen)",
        "description": "Memeriksa komponen yang membentuk jalur masuk menuju plafon.",
    },
    {
        "name": "Q6 - Kondisi Terjebak",
        "query": "terjebak(Kucing, Plafon)",
        "description": "Menguji apakah kucing memenuhi seluruh kondisi untuk dinyatakan terjebak.",
    },
    {
        "name": "Q3 - Ketertarikan Kucing",
        "query": "tertarik_ke(kucing_1, Plafon)",
        "description": "Mencari plafon yang memiliki sifat sesuai dengan ketertarikan kucing.",
    },
    {
        "name": "Q7 - Terlambat Disadari (Rantai 3 Langkah)",
        "query": "terlambat_disadari(Kucing, Plafon)",
        "description": "Menguji rantai dapat_masuk, terjebak, hingga terlambat_disadari.",
    },
    {
        "name": "Q4 - Jalur Keluar",
        "query": "tanpa_jalur_keluar_mudah(Plafon)",
        "description": "Memeriksa plafon yang sempit dan tertutup sehingga tidak memiliki jalur keluar mudah.",
    },
    {
        "name": "Q8 - Kasus Selesai",
        "query": "kasus_selesai(Rumah)",
        "description": "Menguji apakah laporan ditindaklanjuti, penanganan dilakukan, akses tersedia, dan lokasi dipastikan aman.",
    },
]

RULES_UTAMA = [
    {
        "nama": "Rule 1 - Rumah Rawan",
        "kepala": "rumah_rawan(Rumah)",
        "penjelasan": "Rumah dikategorikan rawan jika berada di area padat dan berdekatan dengan rumah lain."
    },
    {
        "nama": "Rule 2 - Jalur Masuk",
        "kepala": "jalur_masuk(Plafon, Komponen)",
        "penjelasan": "Jalur masuk terbentuk jika plafon terhubung ke komponen bercelah yang terhubung ke area luar."
    },
    {
        "nama": "Rule 3 - Ketertarikan Kucing",
        "kepala": "tertarik_ke(Kucing, Plafon)",
        "penjelasan": "Kucing tertarik ke plafon jika karakteristik plafon sesuai dengan sifat yang menarik kucing."
    },
    {
        "nama": "Rule 4 - Tidak Ada Jalur Keluar Mudah",
        "kepala": "tanpa_jalur_keluar_mudah(Plafon)",
        "penjelasan": "Plafon dianggap sulit menjadi jalur keluar jika kondisinya sempit dan tertutup."
    },
    {
        "nama": "Rule 5 - Potensi Masuk",
        "kepala": "dapat_masuk(Kucing, Plafon)",
        "penjelasan": "Kucing dapat masuk jika berada di area tersebut, rumah rawan, jalur masuk tersedia, dan plafon menarik bagi kucing."
    },
    {
        "nama": "Rule 6 - Kondisi Terjebak",
        "kepala": "terjebak(Kucing, Plafon)",
        "penjelasan": "Kucing dinyatakan terjebak jika sudah masuk, berada di plafon, dan tidak menemukan jalur keluar mudah."
    },
    {
        "nama": "Rule 7 - Terlambat Disadari",
        "kepala": "terlambat_disadari(Kucing, Plafon)",
        "penjelasan": "Kejadian terlambat disadari jika kucing terjebak dan penghuni tidak menyadari risiko serta tidak memeriksa plafon."
    },
    {
        "nama": "Rule 8 - Kasus Selesai",
        "kepala": "kasus_selesai(Rumah)",
        "penjelasan": "Kasus dinyatakan selesai jika laporan ditindaklanjuti, penanganan dilakukan, akses tersedia, dan lokasi dipastikan aman."
    },
]

RULES_PENDUKUNG = [
    {
        "nama": "Rule Pendukung A - Pemilihan Akses",
        "kepala": "akses_dipakai(Akses)",
        "penjelasan": "Memilih akses utama jika tersedia, atau akses alternatif jika akses utama tidak tersedia."
    },
    {
        "nama": "Rule Pendukung B - Penanganan",
        "kepala": "penanganan(Kucing, Tindakan)",
        "penjelasan": "Menentukan tindakan penanganan berdasarkan kondisi kucing."
    },
]

# ---------------------------------------------------------------------
# BAGIAN 5 - DAFTAR PREDIKAT UNTUK QUERY KUSTOM
# ---------------------------------------------------------------------
# Query kustom hanya boleh mengakses predikat yang dikenal di KB.
# Pembatasan ini mencegah pengguna memasukkan perintah Prolog sembarang.
ALLOWED_CUSTOM_PREDICATES = {
    "adalah", "terletak_di", "berkepadatan", "berdekatan_dengan",
    "bagian_dari", "bersifat", "memiliki", "terhubung_dengan",
    "menghuni", "berkeliaran_di", "kucing_liar_di_sekitar",
    "tertarik_pada", "berada_di", "tidak_dapat_menemukan",
    "tidak_menyadari", "tidak_memeriksa", "mendengar",
    "meminta_bantuan", "menerima_laporan_dari", "tiba_di",
    "menemukan", "memastikan", "berkondisi", "berstatus",
    "tindakan_untuk_kondisi", "scenario_kondisi", "scenario_akses",
    "rumah_rawan", "jalur_masuk", "tertarik_ke",
    "tanpa_jalur_keluar_mudah", "dapat_masuk", "terjebak",
    "terlambat_disadari", "akses_dipakai", "penanganan",
    "kasus_selesai"
}

# ---------------------------------------------------------------------
# BAGIAN 6 - INISIALISASI PROLOG DENGAN SESSION STATE
# ---------------------------------------------------------------------
def get_prolog_engine():
    """Memuat Knowledge Base sekali untuk setiap sesi pengguna."""
    # Periksa apakah file KB tersedia di folder aplikasi.
    if not KB_PATH.exists():
        raise FileNotFoundError(
            f"File Knowledge Base tidak ditemukan: {KB_PATH}"
        )

    # Simpan engine Prolog pada session_state agar tidak dibuat ulang.
    if "prolog_engine" not in st.session_state:
        engine = Prolog()
        # Memuat semua Facts dan Rules dari file Prolog eksternal.
        engine.consult(str(KB_PATH))
        st.session_state.prolog_engine = engine
        st.session_state.active_world = None

    # Kembalikan engine yang tersimpan pada sesi pengguna.
    return st.session_state.prolog_engine


# ---------------------------------------------------------------------
# BAGIAN 7 - MENGAKTIFKAN SKENARIO
# ---------------------------------------------------------------------
def activate_scenario(prolog, world_id):
    """Mengganti fakta dinamis sesuai skenario yang dipilih pengguna."""
    # Ambil kondisi kucing untuk skenario yang dipilih dari file KB.
    condition_rows = list(
        prolog.query(
            f"scenario_kondisi({world_id}, kucing_1, Kondisi)"
        )
    )

    # Ambil seluruh status akses untuk skenario yang dipilih dari file KB.
    access_rows = list(
        prolog.query(
            f"scenario_akses({world_id}, Akses, Status)"
        )
    )

    # Hentikan proses jika definisi skenario tidak ditemukan.
    if not condition_rows or not access_rows:
        raise ValueError(f"Definisi skenario {world_id} tidak lengkap di KB.")

    # Hapus kondisi lama agar tidak terjadi fakta kondisi yang bertumpuk.
    prolog.retractall("berkondisi(kucing_1, _)")

    # Masukkan kondisi kucing yang sesuai dengan skenario aktif.
    condition = str(condition_rows[0]["Kondisi"])
    prolog.assertz(f"berkondisi(kucing_1, {condition})")

    # Hapus semua status akses lama sebelum menggantinya.
    prolog.retractall("berstatus(_, _)")

    # Terapkan status akses utama dan alternatif dari definisi KB.
    for row in access_rows:
        access_name = str(row["Akses"])
        access_status = str(row["Status"])
        prolog.assertz(
            f"berstatus({access_name}, {access_status})"
        )

    # Catat skenario yang sedang aktif pada sesi Streamlit.
    st.session_state.active_world = world_id


# ---------------------------------------------------------------------
# BAGIAN 8 - VALIDASI QUERY
# ---------------------------------------------------------------------
def validate_custom_query(query_text):
    """Memvalidasi bentuk query dan nama predikat sebelum dijalankan."""
    # Hilangkan spasi di awal dan akhir input pengguna.
    query = query_text.strip()

    # Query kosong tidak dapat dijalankan.
    if not query:
        return None, "Query masih kosong."

    # Titik di akhir query bersifat opsional dan dibuang jika ada.
    if query.endswith("."):
        query = query[:-1].strip()

    # Batasi karakter agar input bukan perintah atau ekspresi bebas.
    if not re.fullmatch(r"[A-Za-z0-9_(),\s]+", query):
        return None, "Gunakan nama predikat, konstanta, variabel, koma, dan tanda kurung saja."

    # Ambil seluruh nama predikat yang dipanggil dalam query.
    predicate_names = re.findall(
        r"\b([a-z][A-Za-z0-9_]*)\s*\(", query
    )

    # Query harus memuat minimal satu pemanggilan predikat.
    if not predicate_names:
        return None, "Format query tidak dikenali. Contoh: terjebak(K, Plafon)."

    # Pastikan semua predikat berasal dari daftar yang diizinkan.
    unknown = [
        name for name in predicate_names
        if name not in ALLOWED_CUSTOM_PREDICATES
    ]
    if unknown:
        return None, f"Predikat tidak diizinkan atau tidak dikenal: {', '.join(sorted(set(unknown)))}"

    # Kembalikan query bersih yang siap dikirim ke Prolog.
    return query, None


# ---------------------------------------------------------------------
# BAGIAN 9 - MENJALANKAN DAN MEMFORMAT HASIL QUERY
# ---------------------------------------------------------------------
def run_query(prolog, query_text):
    """Menjalankan query lalu mengubah binding Prolog menjadi teks."""
    try:
        # Ambil semua solusi dari Prolog agar multiple solution tetap terlihat.
        results = list(prolog.query(query_text))

        # Hasil kosong berarti goal tidak terbukti dari KB saat ini.
        if not results:
            return False, "Tidak ditemukan bukti yang memenuhi query pada KB aktif."

        # Kumpulkan binding variabel dari semua solusi.
        formatted_rows = []
        for result in results:
            if isinstance(result, dict) and result:
                binding_text = ", ".join(
                    f"{variable} = {value}"
                    for variable, value in result.items()
                )
                # Hilangkan hasil duplikat akibat beberapa jalur pembuktian.
                if binding_text not in formatted_rows:
                    formatted_rows.append(binding_text)

        # Query dengan variabel menampilkan binding hasil unifikasi.
        if formatted_rows:
            return True, "\n".join(formatted_rows)

        # Query tanpa variabel berhasil jika Prolog mengembalikan solusi.
        return True, "Goal terbukti benar berdasarkan Knowledge Base."

    except Exception as error:
        # Tampilkan pesan error tanpa menghentikan seluruh aplikasi.
        return None, f"Terjadi kesalahan saat menjalankan query: {error}"


# ---------------------------------------------------------------------
# BAGIAN 10 - MEMUAT PROLOG DAN MENAMPILKAN STATUS KB
# ---------------------------------------------------------------------
st.title("ᓚᘏᗢ Sistem Inferensi Kebijakan Berbasis First-Order Logic") 
st.caption("Kasus: Analisis Kucing Terjebak di Plafon Rumah - Kompleks Asdi Karya")

try:
    # Ambil engine Prolog dan konsultasikan file KB eksternal.
    prolog = get_prolog_engine()
except Exception as error:
    # Berikan pesan yang dapat ditindaklanjuti jika KB gagal dimuat.
    st.error(f"Gagal memuat Knowledge Base: {error}")
    st.stop()

# Tampilkan lokasi file KB dan status pemuatan.
status_col, path_col = st.columns([1, 2])
with status_col:
    st.success("Status KB: berhasil dimuat")
with path_col:
    st.code(str(KB_PATH), language="text")

# Baca isi file KB untuk ditampilkan sebagai transparansi model.
try:
    kb_content = KB_PATH.read_text(encoding="utf-8")
except OSError as error:
    st.error(f"File KB tidak dapat dibaca: {error}")
    st.stop()

# Menghapus komentar agar tidak ikut dihitung.
kb_tanpa_komentar = re.sub(
    r"%.*$", "", kb_content, flags=re.MULTILINE
)

# Menghitung jumlah predikat unik dalam Knowledge Base.
daftar_predikat = set(
    re.findall(
        r"\b([a-z][A-Za-z0-9_]*)\s*\(",
        kb_tanpa_komentar
    )
)
jumlah_predikat = len(daftar_predikat)

# Memisahkan pernyataan Prolog berdasarkan tanda titik.
daftar_pernyataan = [
    bagian.strip()
    for bagian in kb_tanpa_komentar.split(".")
    if bagian.strip()
]

# Menghitung fakta, tanpa memasukkan deklarasi dan Rules.
jumlah_fakta = sum(
    1 for pernyataan in daftar_pernyataan
    if not pernyataan.startswith(":-")
    and ":-" not in pernyataan
)

# Menghitung seluruh Rule utama dan pendukung.
jumlah_rule = len(RULES_UTAMA) + len(RULES_PENDUKUNG)

# Menampilkan tiga metrik dalam satu baris.
metric_col1, metric_col2, metric_col3 = st.columns(3)

with metric_col1:
    st.metric("Jumlah Predikat", jumlah_predikat)

with metric_col2:
    st.metric("Jumlah Fakta", jumlah_fakta)

with metric_col3:
    st.metric("Jumlah Rule", jumlah_rule)

# Sediakan tampilan file Prolog agar pengguna dapat memeriksa KB.
with st.expander("Lihat isi prolog_kb.pl", expanded=False):
    st.code(kb_content, language="prolog")


# DAFTAR 8 RULES UTAMA

st.subheader("Daftar 8 Rules Utama")

st.caption(
    "Berikut merupakan delapan aturan inferensi utama "
    "yang digunakan dalam Knowledge Base."
)

# Menampilkan Rules dalam dua kolom.
rule_columns = st.columns(2)

for index, rule in enumerate(RULES_UTAMA):
    with rule_columns[index % 2]:
        with st.container(border=True):
            st.markdown(f"**{rule['nama']}**")
            st.code(rule["kepala"], language="prolog")
            st.write(rule["penjelasan"])

# Menampilkan Rules pendukung secara terpisah.
with st.expander("Lihat 2 Rules Pendukung"):
    for rule in RULES_PENDUKUNG:
        st.markdown(f"**{rule['nama']}**")
        st.code(rule["kepala"], language="prolog")
        st.write(rule["penjelasan"])

# ---------------------------------------------------------------------
# BAGIAN 11 - PEMILIHAN PARALLEL WORLD
# ---------------------------------------------------------------------
st.header("1. Pilih Skenario Pengujian")
selected_world_label = st.selectbox(
    "Skenario yang akan diuji:",
    list(WORLD_OPTIONS.keys())
)
selected_world_id = WORLD_OPTIONS[selected_world_label]

# Perbarui fakta dinamis hanya ketika pilihan world berubah.
if st.session_state.get("active_world") != selected_world_id:
    try:
        activate_scenario(prolog, selected_world_id)
    except Exception as error:
        st.error(f"Gagal mengaktifkan skenario: {error}")
        st.stop()

# Tampilkan kondisi dan akses pada skenario aktif.
condition_result = list(
    prolog.query("berkondisi(kucing_1, Kondisi)")
)
access_result = list(
    prolog.query("akses_dipakai(Akses)")
)
handling_result = list(
    prolog.query("penanganan(kucing_1, Tindakan)")
)

condition_value = (
    str(condition_result[0]["Kondisi"])
    if condition_result else "tidak diketahui"
)
access_values = sorted({str(row["Akses"]) for row in access_result})
handling_values = sorted({str(row["Tindakan"]) for row in handling_result})

state_col1, state_col2, state_col3 = st.columns(3)
with state_col1:
    st.info(f"Kondisi kucing: **{condition_value}**")
with state_col2:
    st.info(
        "Akses yang dipakai: **" +
        (", ".join(access_values) if access_values else "tidak ditemukan") +
        "**"
    )
with state_col3:
    st.info(
        "Tindakan: **" +
        (", ".join(handling_values) if handling_values else "belum ditentukan") +
        "**"
    )

# Pada World 2, perubahan kondisi tidak menghapus fakta keterlambatan kesadaran.
if selected_world_id == "world_2":
    st.warning(
        "Catatan: World 2 mengubah kondisi kucing menjadi hidup. "
        "Fakta penghuni tidak menyadari risiko dan tidak memeriksa plafon "
        "tetap sama, sehingga query terlambat_disadari masih dapat bernilai VALID."
    )

# ---------------------------------------------------------------------
# BAGIAN 12 - DELAPAN PENGUJIAN INFERENSI WAJIB
# ---------------------------------------------------------------------
st.header("2. Pengujian 8 Query Inferensi")
st.markdown(
    "Rantai inferensi utama: **dapat_masuk → terjebak → terlambat_disadari**. "
    "Pilih tombol UJI untuk menjalankan masing-masing query."
)

# Susun dua kolom supaya delapan bagian mudah dibaca.
query_columns = st.columns(2)

for index, item in enumerate(QUERY_LIST):
    # Tentukan kolom tampilan secara bergantian.
    target_column = query_columns[index % 2]

    with target_column:
        # Setiap query memiliki expander dan tombol tersendiri.
        with st.expander(item["name"], expanded=(index == 6)):
            st.write(item["description"])
            st.code(item["query"], language="prolog")

            # Tombol mengeksekusi query yang ditentukan di QUERY_LIST.
            if st.button("UJI INFERENSI", key=f"query_button_{index}"):
                is_valid, message = run_query(prolog, item["query"])

                # Tampilkan status sesuai hasil query.
                if is_valid is True:
                    st.success("STATUS: VALID")
                    st.code(message, language="text")
                elif is_valid is False:
                    st.error("STATUS: TIDAK VALID / TIDAK TERBUKTI")
                    st.write(message)
                else:
                    st.error("STATUS: ERROR")
                    st.write(message)

# ---------------------------------------------------------------------
# BAGIAN 13 - QUERY KUSTOM
# ---------------------------------------------------------------------
st.header("3. Uji Query Kustom")
st.write(
    "Masukkan query Prolog menggunakan predikat yang tersedia di KB. "
    "Gunakan huruf kecil untuk konstanta dan huruf kapital untuk variabel."
)

# Text input menerima query dari pengguna.
custom_query_text = st.text_input(
    "Masukkan Query Prolog",
    placeholder="contoh: terjebak(Kucing, Plafon)"
)

# Tombol menjalankan query kustom setelah validasi.
if st.button("JALANKAN QUERY KUSTOM", key="custom_query_button"):
    cleaned_query, validation_error = validate_custom_query(custom_query_text)

    # Tampilkan pesan jika format atau predikat tidak sesuai.
    if validation_error:
        st.warning(validation_error)
    else:
        st.code(cleaned_query, language="prolog")
        is_valid, message = run_query(prolog, cleaned_query)

        # Hasil kustom menggunakan format status yang sama dengan query wajib.
        if is_valid is True:
            st.success("STATUS: VALID")
            st.code(message, language="text")
        elif is_valid is False:
            st.error("STATUS: TIDAK VALID / TIDAK TERBUKTI")
            st.write(message)
        else:
            st.error("STATUS: ERROR")
            st.write(message)

# ---------------------------------------------------------------------
# BAGIAN 14 - RUANG LINGKUP MODEL
# ---------------------------------------------------------------------
st.header("4. Ruang Lingkup Model")
st.write(
    "Model ini berfokus pada analisis kejadian kucing terjebak di plafon "
    "rumah di Kompleks Asdi Karya menggunakan First-Order Logic (FOL). "
    "Pemodelan mencakup hubungan antara kucing, penghuni, kondisi bangunan, "
    "lingkungan, serta proses pelaporan dan penanganan oleh petugas Damkar. "
    "Sistem menggunakan fakta dan aturan dalam Knowledge Base untuk "
    "menjalankan delapan query inferensi, menguji tiga skenario World, "
    "serta menerima query kustom. Hasil inferensi hanya berlaku berdasarkan "
    "fakta dan aturan yang tersedia dalam Knowledge Base aktif."
)

# ---------------------------------------------------------------------
# BAGIAN 15 - GLOSARIUM
# ---------------------------------------------------------------------
# Menyediakan penjelasan istilah Prolog dan inferensi
# yang digunakan atau ditampilkan dalam antarmuka aplikasi.
st.header("5. Glosarium")

with st.expander("Glosarium", expanded=False):

    st.markdown("""
    **A**

    **Akses Alternatif**  
    Jalur evakuasi yang digunakan apabila akses utama tidak tersedia.

    **Akses Utama**  
    Jalur evakuasi yang diprioritaskan selama statusnya tersedia.

    ---

    **B**

    **Binding Variabel**  
    Nilai konkret yang diperoleh dari variabel setelah query berhasil dibuktikan melalui proses unifikasi. Contohnya, `Kucing = kucing_1`.

    ---

    **D**

    **Dynamic Fact (Fakta Dinamis)**  
    Fakta yang dapat ditambahkan atau dihapus ketika program berjalan. Dalam aplikasi ini, fakta dinamis digunakan untuk menyesuaikan kondisi kucing dan status akses berdasarkan skenario World.

    ---
    
    **E**
    
    **Error**  
    Status yang menunjukkan bahwa terjadi kesalahan ketika aplikasi memvalidasi atau menjalankan query, sehingga hasil pembuktian tidak dapat diperoleh.
    
    ---

    **F**

    **Fact (Fakta)**  
    Informasi dasar yang disimpan dalam Knowledge Base dan digunakan sebagai dasar proses inferensi. Contohnya, `berada_di(kucing_1, plafon_a)`.

    ---

    **I**

    **Inferensi**  
    Proses penarikan kesimpulan berdasarkan fakta dan aturan yang terdapat dalam Knowledge Base.

    ---

    **K**

    **Knowledge Base (KB)**  
    Kumpulan fakta dan aturan yang menjadi sumber pengetahuan bagi sistem dalam melakukan inferensi. Pada aplikasi ini, Knowledge Base disimpan dalam file `prolog_kb.pl`.

    **Kondisi Kucing**  
    Keadaan kucing yang digunakan dalam pengujian skenario, yaitu `hidup` dan `tidak_bernyawa`. Kondisi ini memengaruhi penentuan tindakan penanganan.

    ---

    **M**

    **Mesin Inferensi**  
    Komponen yang memproses fakta, aturan, dan query untuk menentukan apakah suatu kesimpulan dapat dibuktikan. Dalam aplikasi ini, proses tersebut dijalankan menggunakan Prolog melalui PySwip.

    ---

    **P**

    **Predikat**  
    Simbol yang menyatakan sifat atau hubungan antarentitas dalam Knowledge Base. Contohnya, `berada_di/2`, `terjebak/2`, dan `menghuni/2`.

    **Prolog**  
    Bahasa pemrograman logika yang digunakan untuk menyimpan fakta, mendefinisikan aturan, dan melakukan pembuktian terhadap query.

    ---

    **Q**

    **Query**  
    Pertanyaan atau tujuan logis yang diajukan kepada Prolog untuk diperiksa apakah dapat dibuktikan berdasarkan Knowledge Base.

    **Query Inferensi Wajib**  
    Delapan query yang telah disediakan dalam aplikasi untuk menguji hasil penalaran, mulai dari identifikasi rumah rawan hingga penyelesaian kasus.

    **Query Kustom**  
    Query yang dimasukkan sendiri oleh pengguna untuk menguji fakta atau aturan lain yang tersedia dalam Knowledge Base. Query harus menggunakan predikat yang diizinkan oleh aplikasi.

    ---

    **R**

    **Rule (Aturan)**  
    Ketentuan logika yang menghubungkan sejumlah kondisi dengan suatu kesimpulan. Kesimpulan dapat diperoleh apabila seluruh kondisi pada aturan terpenuhi.

    **Rule Utama**  
    Delapan aturan inferensi yang ditampilkan pada halaman utama dan digunakan untuk merepresentasikan hubungan utama dalam kasus.

    **Rule Pendukung**  
    Dua aturan tambahan yang membantu proses penalaran, yaitu aturan pemilihan akses evakuasi dan penentuan tindakan penanganan.

    **Rantai Inferensi**  
    Urutan proses penarikan kesimpulan yang saling bergantung. Dalam aplikasi ini, rantai inferensi utama adalah `dapat_masuk → terjebak → terlambat_disadari`.

    ---

    **S**

    **Skenario World**  
    Kondisi simulasi yang digunakan untuk menguji pengaruh perubahan fakta terhadap hasil inferensi. Aplikasi menyediakan tiga skenario pengujian.

    **Status KB**  
    Informasi yang menunjukkan apakah file Knowledge Base berhasil dimuat oleh aplikasi dan siap digunakan untuk menjalankan query.

    **Subgoal**  
    Kondisi antara yang harus dibuktikan ketika Prolog menjalankan suatu aturan. Subgoal dapat membutuhkan pembuktian dari fakta maupun aturan lainnya.

    ---

    **T**

    **Tidak Valid / Tidak Terbukti**  
    Status yang menunjukkan bahwa Prolog tidak menemukan fakta atau rangkaian aturan yang cukup untuk membuktikan query pada Knowledge Base aktif. Status ini tidak otomatis membuktikan bahwa kejadian tersebut mustahil terjadi di dunia nyata.

    **Tindakan Penanganan**  
    Tindakan yang ditentukan berdasarkan kondisi kucing. Kucing yang tidak bernyawa diarahkan pada evakuasi bangkai, sedangkan kucing yang masih hidup diarahkan pada evakuasi dan pemeriksaan dokter hewan.

    ---

    **U**

    **Unifikasi**  
    Proses pencocokan dua term atau ekspresi logika dengan mencari substitusi variabel agar keduanya memiliki bentuk yang sama. Hasilnya dapat berupa binding variabel.

    ---

    **V**

    **Valid**  
    Status yang menunjukkan bahwa query berhasil dibuktikan berdasarkan fakta dan aturan dalam Knowledge Base yang sedang aktif.

    **Variabel**  
    Simbol yang mewakili nilai atau entitas yang belum ditentukan. Dalam query Prolog, variabel ditulis menggunakan huruf kapital, seperti `Kucing`, `Plafon`, dan `Rumah`.
    
    ---

    **W**

    **World 1 – Kondisi pada Berita**  
    Skenario dasar yang menggambarkan kondisi kucing tidak bernyawa dengan akses utama dan akses alternatif tersedia.

    **World 2 – Rescue Saat Kucing Masih Hidup**  
    Skenario yang menggambarkan kondisi kucing masih hidup sehingga tindakan penanganannya berupa evakuasi dan pemeriksaan dokter hewan.

    **World 3 – Menggunakan Akses Alternatif**  
    Skenario yang menggambarkan kondisi kucing masih hidup ketika akses utama tidak tersedia sehingga sistem memilih akses alternatif.

    ---

    **Catatan:** Status VALID menunjukkan keberhasilan pembuktian berdasarkan Knowledge Base, bukan jaminan bahwa kesimpulan tersebut sepenuhnya menggambarkan kondisi nyata.
    
    """)

# ---------------------------------------------------------------------
# BAGIAN 16 - INFORMASI PENUTUP
# ---------------------------------------------------------------------
st.markdown(
    """
    <div style="font-size: 0.875rem; opacity: 0.6;">
        Aplikasi demonstrasi EAS - Matematika Diskrit FOL dan PySwip. 
        Pastikan fakta berlabel asumsi dibedakan dari fakta yang bersumber berita.
    </div>
    <div style="text-align: center; font-size: 0.875rem;  margin-top: 125px;">
        ᓚᘏᗢ
    </div>
    """,
    unsafe_allow_html=True,
)