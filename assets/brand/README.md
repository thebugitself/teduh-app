# Teduh — Logo Kit

Konsep: kanopi daun (tempat berteduh) yang menaungi titik hangat (pikiranmu).

## Warna
| Nama | Hex |
|---|---|
| Daun (primary) | #6E9A74 |
| Hangat (accent) | #F0A04B |
| Krem (background) | #FFF3E3 |
| Teks gelap | #3B3A36 |
| Teks lembut | #8A7F72 |
| Background dark mode | #2F3A33 |

## File
- `teduh-mark.svg` — logo tanpa background (header, dashboard, loading)
- `teduh-mark-mono.svg` — satu warna, ikut `color` CSS (`currentColor`)
- `teduh-icon.svg` / `teduh-icon-dark.svg` — app icon dengan background (light/dark)
- `teduh-lockup.svg/.png` — logo + nama, untuk header/sidebar dashboard
- `favicon.svg`, `favicon.ico` (16/32/48), `favicon-16/32/48.png` — versi disederhanakan agar jelas di ukuran kecil
- `apple-touch-icon.png` (180), `icon-192/512.png`, `icon-maskable-192/512.png`, `icon-1024.png`
- `og-image.png` (1200×630) — preview saat link dibagikan
- `site.webmanifest`

## Pasang di <head>
```html
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#6E9A74">
<meta property="og:image" content="/og-image.png">
```

Catatan: teks di lockup & OG image memakai font DM Sans. Versi PNG sudah aman; untuk versi SVG pastikan DM Sans dimuat di web, atau pakai PNG.
