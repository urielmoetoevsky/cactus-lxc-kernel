# Redmi 6A (`cactus`) LXC Custom Kernel Builder

Workflow GitHub Actions otomatis untuk membangun kernel **Linux 4.9.117** dari sumber resmi Xiaomi (`MiCode/Xiaomi_Kernel_OpenSource`, branch `cactus-p-oss`) dengan dukungan **LXC** untuk **Redmi 6A (`cactus`)** di MIUI 11 / Android 9 (`arm32_binder64`).

## Profil Build
- **`full` (default saat push)**: Mengaktifkan namespaces, cgroups, `veth`, `bridge`, `macvlan`, `overlayfs`, `seccomp`, `netfilter/NAT`, plus **`CONFIG_MEMCG=y`** & **`CONFIG_MEMCG_SWAP=y`**.
- **`safe` (fallback)**: Semua fitur LXC di atas **tanpa `MEMCG`**, jika modul `.ko` vendor MediaTek gagal *load* atau bootloop akibat perubahan *struct layout*.

Untuk menjalankan profil lain secara manual: buka tab **Actions** → **Build Redmi 6A (cactus) LXC Kernel** → **Run workflow** → pilih `full` atau `safe`.

## Catatan Penting Sebelum Flash
1. Backup **`boot.img`** stok terlebih dahulu (simpan di host/OTG).
2. Flash zip AnyKernel3 lewat TWRP **atau** ekstrak `zImage-dtb` dari artifact.
3. Karena userspace MIUI 11 `cactus` adalah **32-bit (`armv7l`)**, rootfs LXC yang digunakan wajib arsitektur **`armhf` / `armv7l`**.
