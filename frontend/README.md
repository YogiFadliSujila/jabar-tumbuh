# Frontend — Dashboard Stunting & Gizi Jawa Barat

React + TypeScript + Vite 9, TanStack Query, React Router, ECharts, Tailwind CSS.

```bash
npm install
cp .env.example .env      # VITE_API_BASE_URL=http://localhost:8000
npm run dev               # http://localhost:5173
npm run build             # tsc -b && vite build
npm run lint              # oxlint (template resmi Vite 9)
```

Halaman: Ringkasan, Ketimpangan, Data Explorer, Kualitas Data, Metodologi.
Peta koroplet (C02) dan halaman determinan/layanan/kapasitas belum dibangun;
lihat `agent/PROGRESS.md`. Tipe API di `src/api/schema.ts` dibangkitkan dari
`backend/openapi.json` (openapi-typescript dijalankan via `npx` dengan TypeScript 5).
Jangan menambahkan unduh CSV sampai ketentuan penggunaan Galura diperiksa.
