# E-posta Otomasyon Sistemi

IMAP protokolü üzerinden e-posta hesaplarını periyodik olarak tarayan, gelen ekleri dosya türlerine göre otomatik sınıflandıran ve tarih bazlı klasör yapısında arşivleyen Python otomasyon aracı.

## Özellikler
- **Otomatik Sınıflandırma:** Gelen ekleri uzantılarına göre (`documents`, `images`, `archives`, `others`) kategorize eder.
- **Güvenli Dosya Adlandırma:** Dosya adlarındaki geçersiz karakterleri temizler ve `archive/YYYY-AA/<kategori>/` yapısında saklar.
- **Konteyner Desteği:** `Dockerfile` ile ortam bağımlılıklarından izole şekilde çalıştırılabilir.
- **CI Pipeline:** GitHub Actions üzerinden her güncellemede birim testleri (`unittest`) ve Docker imaj derlemesi otomatik doğrulanır.

## Docker ile Çalıştırma
```bash
docker build -t email-automation-system .
docker run --rm \
  -e IMAP_HOST="imap.gmail.com" \
  -e EMAIL_USER="ornek@gmail.com" \
  -e EMAIL_PASS="uygulama-sifresi" \
  -v $(pwd)/archive:/app/archive \
  email-automation-system
