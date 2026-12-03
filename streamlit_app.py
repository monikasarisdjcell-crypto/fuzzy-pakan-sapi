
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# =====================================================
# 1. KONFIGURASI HALAMAN
# =====================================================

st.set_page_config(
    page_title="Kalkulator Fuzzy Mamdani - Pakan Sapi",
    page_icon="🐄",
    layout="centered"
)

st.title("🐄 Kalkulator Logika Fuzzy Mamdani")
st.subheader("Penentu Kebutuhan Pakan Harian Sapi Potong")

st.write(
    "Dibuat oleh: **Monika Sari** "
    "(Universitas Muhammadiyah Metro)"
)

st.markdown("---")


# =====================================================
# 2. FUNGSI KEANGGOTAAN SEGITIGA
# =====================================================

def triangular_mf(x, a, b, c):
    """
    Fungsi keanggotaan segitiga dan bahu.
    Mendukung himpunan bahu kiri dan bahu kanan.
    """

    x = np.asarray(x, dtype=float)
    mu = np.zeros_like(x)

    # Bahu kiri
    if a == b:
        mu[x <= b] = 1.0
        mask = (x > b) & (x < c)
        mu[mask] = (c - x[mask]) / (c - b)

    # Bahu kanan
    elif b == c:
        mu[x >= b] = 1.0
        mask = (x > a) & (x < b)
        mu[mask] = (x[mask] - a) / (b - a)

    # Segitiga normal
    else:
        left = (x >= a) & (x <= b)
        right = (x > b) & (x <= c)

        mu[left] = (x[left] - a) / (b - a)
        mu[right] = (c - x[right]) / (c - b)

    return np.clip(mu, 0, 1)


# =====================================================
# 3. FUNGSI FUZZIFIKASI BERAT BADAN
# =====================================================

def fuzz_berat_badan(bb):

    return {
        "ringan": float(triangular_mf(
            np.array([bb]), 100, 100, 250
        )[0]),

        "sedang": float(triangular_mf(
            np.array([bb]), 150, 300, 450
        )[0]),

        "berat": float(triangular_mf(
            np.array([bb]), 350, 500, 500
        )[0])
    }


# =====================================================
# 4. FUNGSI FUZZIFIKASI UMUR SAPI
# =====================================================

def fuzz_umur(um):

    return {
        "muda": float(triangular_mf(
            np.array([um]), 6, 6, 18
        )[0]),

        "dewasa": float(triangular_mf(
            np.array([um]), 12, 24, 36
        )[0]),

        "tua": float(triangular_mf(
            np.array([um]), 24, 36, 36
        )[0])
    }


# =====================================================
# 5. HIMPUNAN FUZZY OUTPUT
# =====================================================

def fuzz_output(x):

    return {
        "sedikit": triangular_mf(x, 3, 3, 9),
        "sedang": triangular_mf(x, 4, 9, 14),
        "banyak": triangular_mf(x, 9, 15, 15)
    }


# =====================================================
# 6. BASIS ATURAN FUZZY (9 RULE)
# =====================================================

rules = [
    ("ringan", "muda", "sedikit"),
    ("ringan", "dewasa", "sedikit"),
    ("ringan", "tua", "sedikit"),

    ("sedang", "muda", "sedikit"),
    ("sedang", "dewasa", "sedang"),
    ("sedang", "tua", "sedang"),

    ("berat", "muda", "sedang"),
    ("berat", "dewasa", "banyak"),
    ("berat", "tua", "banyak")
]


# =====================================================
# 7. PROSES INFERENSI DAN DEFUZZIFIKASI
# =====================================================

def proses_mamdani(bb, umur):

    # Fuzzifikasi
    bb_fuzzy = fuzz_berat_badan(bb)
    umur_fuzzy = fuzz_umur(umur)

    # Rentang output
    x = np.linspace(3, 15, 1201)

    # Fungsi keanggotaan output
    output_mf = fuzz_output(x)

    # Inisialisasi hasil agregasi
    agregasi = np.zeros_like(x)

    detail_rules = []

    # Evaluasi 9 aturan menggunakan MIN
    for nomor, (bb_set, umur_set, output_set) in enumerate(
        rules, start=1
    ):

        alpha = min(
            bb_fuzzy[bb_set],
            umur_fuzzy[umur_set]
        )

        # Implikasi MIN
        hasil_implikasi = np.minimum(
            alpha,
            output_mf[output_set]
        )

        # Agregasi MAX
        agregasi = np.maximum(
            agregasi,
            hasil_implikasi
        )

        detail_rules.append({
            "Aturan": f"R{nomor}",
            "Berat": bb_set.capitalize(),
            "Umur": umur_set.capitalize(),
            "Output": output_set.capitalize(),
            "Alpha": alpha
        })

    # Defuzzifikasi menggunakan metode Centroid
    luas = np.sum(agregasi)

    if luas == 0:
        hasil = 0
    else:
        hasil = np.sum(x * agregasi) / luas

    return (
        bb_fuzzy,
        umur_fuzzy,
        x,
        output_mf,
        agregasi,
        hasil,
        detail_rules
    )


# =====================================================
# 8. INPUT PARAMETER SAPI
# =====================================================

st.subheader("Masukkan Parameter Sapi")

col1, col2 = st.columns(2)

with col1:
    berat_badan = st.slider(
        "Berat Badan Sapi (kg)",
        min_value=100,
        max_value=500,
        value=174,
        step=1
    )

with col2:
    umur_sapi = st.slider(
        "Umur Sapi (bulan)",
        min_value=6,
        max_value=36,
        value=10,
        step=1
    )


# =====================================================
# 9. MENAMPILKAN HASIL FUZZIFIKASI
# =====================================================

bb_fuzzy = fuzz_berat_badan(berat_badan)
umur_fuzzy = fuzz_umur(umur_sapi)

st.markdown("---")
st.subheader("Hasil Fuzzifikasi")

col1, col2 = st.columns(2)

with col1:
    st.write("**Fuzzifikasi Berat Badan**")

    for nama, nilai in bb_fuzzy.items():
        st.write(
            f"{nama.capitalize()}: "
            f"μ = {nilai:.3f}"
        )

with col2:
    st.write("**Fuzzifikasi Umur Sapi**")

    for nama, nilai in umur_fuzzy.items():
        st.write(
            f"{nama.capitalize()}: "
            f"μ = {nilai:.3f}"
        )


# =====================================================
# 10. TOMBOL PERHITUNGAN
# =====================================================

st.markdown("---")

if st.button(
    "Hitung Kebutuhan Pakan",
    type="primary",
    use_container_width=True
):

    (
        bb_fuzzy,
        umur_fuzzy,
        x,
        output_mf,
        agregasi,
        hasil_pakan,
        detail_rules
    ) = proses_mamdani(
        berat_badan,
        umur_sapi
    )

    if hasil_pakan == 0:

        st.error(
            "Tidak ditemukan hasil inferensi fuzzy."
        )

    else:

        # Menghitung rasio pakan
        rasio = (
            hasil_pakan / berat_badan
        ) * 100

        # Menampilkan hasil
        st.success(
            f"### Rekomendasi Kebutuhan Pakan: "
            f"{hasil_pakan:.2f} kg BK/hari"
        )

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Kebutuhan Pakan",
                f"{hasil_pakan:.2f} kg/hari"
            )

        with col2:
            st.metric(
                "Rasio terhadap Berat Badan",
                f"{rasio:.2f}%"
            )


        # =================================================
        # 11. VISUALISASI GRAFIK MEMBERSHIP FUNCTION
        # =================================================

        st.markdown("---")
        st.subheader(
            "Visualisasi Fungsi Keanggotaan Fuzzy"
        )

        fig, ax = plt.subplots(figsize=(10, 5))

        # Background grafik
        fig.patch.set_facecolor("#f0f2f6")
        ax.set_facecolor("#c5f8f8")

        # Kurva himpunan fuzzy output
        ax.plot(
            x,
            output_mf["sedikit"],
            color="#e74c3c",
            linewidth=2.5,
            label="Sedikit"
        )

        ax.plot(
            x,
            output_mf["sedang"],
            color="#34495e",
            linewidth=2.5,
            label="Sedang"
        )

        ax.plot(
            x,
            output_mf["banyak"],
            color="#27ae60",
            linewidth=2.5,
            label="Banyak"
        )

        # Area hasil agregasi
        ax.fill_between(
            x,
            0,
            agregasi,
            color="#f39c12",
            alpha=0.35,
            label="Hasil Agregasi"
        )

        # Garis hasil centroid
        ax.axvline(
            hasil_pakan,
            color="red",
            linestyle="--",
            linewidth=2.5,
            label=f"Centroid = {hasil_pakan:.2f} kg"
        )

        # Pengaturan grafik
        ax.set_title(
            "Membership Function Kebutuhan Pakan Sapi",
            fontsize=13,
            fontweight="bold",
            pad=15
        )

        ax.set_xlabel(
            "Kebutuhan Pakan (kg BK/hari)",
            fontsize=11
        )

        ax.set_ylabel(
            "Derajat Keanggotaan (μ)",
            fontsize=11
        )

        ax.set_xlim(3, 15)
        ax.set_ylim(0, 1.1)

        ax.set_xticks(np.arange(3, 16, 1))
        ax.set_yticks(np.arange(0, 1.1, 0.1))

        ax.grid(
            True,
            linestyle="--",
            alpha=0.3
        )

        ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, -0.15),
            ncol=3,
            frameon=True
        )

        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        st.caption(
            "Grafik menampilkan tiga himpunan fuzzy output, "
            "area agregasi hasil inferensi, serta garis merah "
            "yang menunjukkan titik centroid."
        )


        # =================================================
        # 12. MENAMPILKAN DETAIL 9 ATURAN
        # =================================================

        st.markdown("---")
        st.subheader("Detail Evaluasi 9 Aturan Fuzzy")

        st.write(
            "Setiap aturan dievaluasi menggunakan operator MIN."
        )

        st.table([
            {
                "Aturan": item["Aturan"],
                "Berat": item["Berat"],
                "Umur": item["Umur"],
                "Output": item["Output"],
                "Alpha": f'{item["Alpha"]:.3f}'
            }
            for item in detail_rules
        ])

        st.markdown("---")

        st.info(
            "Metode defuzzifikasi yang digunakan adalah "
            "Centroid, yaitu mencari titik pusat luas "
            "dari hasil agregasi seluruh aturan fuzzy."
        )

        st.write(
            f"**Nilai akhir kebutuhan pakan: "
            f"{hasil_pakan:.2f} kg BK/hari**"
        )

        st.caption(
            "Perhitungan menggunakan metode Fuzzy Mamdani "
            "dengan operator MIN, MAX, dan Centroid."
        )
