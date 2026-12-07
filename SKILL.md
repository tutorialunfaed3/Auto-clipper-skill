---
name: auto_clipper
description: Potong video YouTube jadi klip viral vertikal 9:16 dengan teks transkrip terbakar. Pengguna cukup mengirim tautan YouTube; skill mengunduh, mentranskrip per kata, memilih 3-5 momen viral, dan menyiapkan caption posting.
---

# Auto Clipper — Potong Video YouTube Jadi Klip Viral

Pengguna cukup mengirim tautan YouTube; skill ini mengunduh video, membuat
transkrip, memilih momen yang berpotensi viral, memotongnya menjadi klip
vertikal 9:16 dengan teks transkrip terbakar di video, dan menyiapkan
caption posting.

## Kapan dipakai

- Pengguna mengirim tautan YouTube dan meminta klip/clipper/potong video.
- Pengguna berkata "clipper", "buatkan klip", "potong video ini", atau sejenisnya.

## Alat

- Venv: `~/workspace/tools/clipper-venv/` (yt-dlp, faster-whisper, av==13.1.0)
- ffmpeg sistem
- Skrip skill: `scripts/` di folder skill ini
  - `transcribe.py <url> <work_dir>` — unduh video (maks 720p), ekstrak audio,
    transkrip dengan timestamp per kata → `transcript.json` + `transcript.txt`
  - `make_clip.py <work_dir> <clip_spec.json> <out.mp4>` — potong satu klip,
    jadikan vertikal 1080x1920 (latar blur), bakar caption 3 kata per tampil
    + judul hook 3 detik pertama. clip_spec: `{"start": detik, "end": detik, "title": "judul"}`

Instalasi venv bila belum ada:

```bash
python3 -m venv ~/workspace/tools/clipper-venv
~/workspace/tools/clipper-venv/bin/pip install yt-dlp faster-whisper 'av==13.1.0'
```

## Langkah kerja

1. Buat folder kerja: `~/workspace/clipper/<slug-video>/`.
2. Jalankan transcribe.py dengan tautan dari pengguna. Tunggu sampai selesai
   (video panjang bisa beberapa menit; jalankan di background bila perlu).
3. Baca `transcript.txt`. Pilih 3–5 momen berpotensi viral dengan kriteria:
   - Hook kuat di 3 detik pertama (kalimat mengejutkan, pertanyaan, angka besar)
   - Emosi: lucu, haru, marah, takjub, kontroversial
   - Kutipan yang bisa berdiri sendiri tanpa konteks video penuh
   - Cerita mini yang utuh (awal–tengah–akhir) dalam 20–60 detik
   - Hindari bagian yang menyebut "seperti yang saya bilang tadi" tanpa konteks
   Setiap klip: mulai tepat di awal kalimat hook, akhiri di akhir kalimat
   penutupnya. Beri judul hook 5–7 kata.
4. Untuk tiap momen, tulis clip_spec.json lalu jalankan make_clip.py.
   Hasil: `klip-1.mp4`, `klip-2.mp4`, dst. di folder kerja.
5. Verifikasi tiap klip dengan ffprobe (durasi, 1080x1920) dan satu frame
   contoh untuk memastikan caption terbaca.
6. Kirim klip ke pengguna sebagai lampiran, masing-masing dengan:
   - Judul hook + rentang waktu asal (menit:detik)
   - Alasan singkat kenapa momen ini berpotensi viral
   - Caption posting siap salin sesuai gaya pengguna
7. Ingatkan: klip dari video orang lain adalah konten repost — untuk
   monetisasi, tambahkan nilai tambah (narasi/komentar sendiri) agar tidak
   dianggap konten tidak orisinal; klip dari video milik pengguna sendiri aman.

## Aturan

- Jangan mengarang isi transkrip; momen dipilih hanya dari transkrip asli.
- Bila video tidak bisa diunduh (privat/dibatasi), laporkan apa adanya dan
  minta tautan lain.
- Bila transkrip kosong (video tanpa suara bicara), laporkan dan tawarkan
  potong berdasarkan adegan visual saja.
- Durasi klip 20–60 detik; jangan memotong di tengah kata.
- Bahasa caption mengikuti bahasa video; judul hook boleh bahasa pengguna.
