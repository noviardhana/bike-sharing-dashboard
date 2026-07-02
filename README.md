# 🚲 Bike Sharing Dashboard

Proyek ini dibuat untuk membangun dashboard interaktif yang menampilkan analisis penggunaan layanan bike sharing, mulai dari eksplorasi data hingga visualisasi yang dapat diakses secara langsung melalui web.

**🔗 Demo Aplikasi:** [Bike Sharing Dashboard](https://bike-sharing-noviardhana.streamlit.app/)

## Tentang Proyek

Dashboard ini dibangun menggunakan **Streamlit** dan menyajikan analisis data penyewaan sepeda dalam beberapa fokus utama:

- **Trend Analysis** — melihat tren penyewaan sepeda dari waktu ke waktu, termasuk moving average dan rata-rata penyewaan per bulan.
- **Seasonal & Weather Analysis** — membandingkan rata-rata penyewaan berdasarkan musim (season) dan kondisi cuaca (weather situation).
- **Hourly Pattern Analysis** — mengeksplorasi pola penyewaan sepeda per jam, serta perbedaannya antara hari kerja dan akhir pekan/libur.

Proses analisis data, mulai dari pembersihan data hingga eksplorasi awal, didokumentasikan pada `notebook.ipynb`, sementara hasil akhirnya disajikan dalam bentuk dashboard interaktif pada folder `dashboard/`.

## Dataset

Dataset yang digunakan adalah **Bike Sharing Dataset**, bersumber dari:

[Bike Sharing Dataset | Kaggle](https://www.kaggle.com/datasets/lakshmi25npathi/bike-sharing-dataset)

## Struktur Folder

```
bike_sharing
├───dashboard
│   ├───day_data.csv
│   ├───hour_data.csv
│   └───dashboard.py
├───data
│   ├───day.csv
│   └───hour.csv
├───notebook.ipynb
├───README.md
└───requirements.txt
```

- **dashboard/** — aplikasi dashboard (`dashboard.py`) beserta data yang digunakan.
- **data/** — data mentah hasil pengumpulan.
- **notebook.ipynb** — proses analisis data secara lengkap.

## Cara Menjalankan Secara Lokal

1. Install library yang dibutuhkan:

   ```
   pip install -r requirements.txt
   ```

2. Jalankan dashboard:

   ```
   cd dashboard
   streamlit run dashboard.py
   ```

3. Dashboard akan otomatis terbuka di browser.