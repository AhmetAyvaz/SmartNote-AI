# SmartNote AI - Toplantı Notu Uygulaması

SmartNote AI, gelişmiş ses temizleme ve yapay zeka destekli transkripsiyon özellikleriyle toplantı notlarınızı otomatik olarak oluşturan bir web uygulamasıdır.

## Özellikler

- **Gelişmiş Ses Temizleme**: Arka plan gürültüsü, kalem sesi, klavye tıkırtısı gibi istenmeyen sesleri otomatik temizler
- **Konuşmacı Ayrıştırma**: Pyannote.audio ile farklı konuşmacıları otomatik olarak tanır ve ayırır
- **Türkçe Transkripsiyon**: OpenAI Whisper ile yüksek doğrulukta Türkçe transkripsiyon
- **Real-time İzleme**: WebSocket ile canlı transkript görüntüleme
- **Akıllı Konuşmacı Eşleştirme**: Bilinmeyen konuşmacıları katılımcı listesinden kolayca eşleştirin
- **Modern UI**: Tailwind CSS ile responsive ve kullanıcı dostu arayüz

## Teknik Stack

### Backend
- Django 5.x
- Django REST Framework
- Django Channels (WebSockets)
- PostgreSQL
- Faster-Whisper
- Pyannote.audio
- Librosa, Noisereduce, WebRTC VAD

### Frontend
- React 18
- Vite
- Tailwind CSS
- Lucide React Icons
- Axios

## Kurulum

### Gereksinimler

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- CUDA (GPU desteği için, opsiyonel)

### Backend Kurulumu

1. PostgreSQL veritabanı oluşturun:
```bash
createdb smartnote_db
```

2. Backend dizinine gidin ve sanal ortam oluşturun:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows
```

3. Bağımlılıkları yükleyin:
```bash
pip install -r requirements.txt
```

4. `.env` dosyası oluşturun (`.env.example` dosyasını kopyalayın):
```bash
cp .env.example .env
```

5. `.env` dosyasını düzenleyin:
```
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=smartnote_db
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432

HUGGINGFACE_TOKEN=your-hf-token-here
```

**Not**: Pyannote.audio modeli için Hugging Face token gereklidir. [Hugging Face](https://huggingface.co/) hesabı oluşturup token alabilirsiniz.

6. Veritabanı migration'larını çalıştırın:
```bash
python manage.py makemigrations
python manage.py migrate
```

7. Admin kullanıcısı oluşturun (opsiyonel):
```bash
python manage.py createsuperuser
```

8. Sunucuyu başlatın:
```bash
python manage.py runserver
# veya Channels için
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

### Frontend Kurulumu

1. Frontend dizinine gidin:
```bash
cd frontend
```

2. Bağımlılıkları yükleyin:
```bash
npm install
```

3. Geliştirme sunucusunu başlatın:
```bash
npm run dev
```

Frontend `http://localhost:5173` adresinde çalışacaktır.

## Kullanım

1. Tarayıcıda `http://localhost:5173` adresini açın
2. Toplantı detaylarını girin:
   - Toplantı konusu
   - Tarih/saat
   - Beklenen katılımcılar
3. "Toplantıyı Başlat" butonuna tıklayın
4. Mikrofon izni verin
5. Toplantı otomatik olarak kaydedilir ve transkript edilir
6. Konuşmacıları katılımcılarla eşleştirin
7. Toplantı bittiğinde "Kaydı Durdur" butonuna tıklayın

## Ses İşleme Pipeline

SmartNote AI, ses kalitesini artırmak için çok aşamalı bir işleme pipeline'ı kullanır:

1. **Stationary Noise Reduction (Noisereduce)**: Klima, fan gibi sabit arka plan gürültülerini temizler
2. **Impulse Noise Suppression**: Kalem vurma, klavye tıkırtısı gibi ani sesleri bastırır
3. **Voice Activity Detection (WebRTC VAD)**: Sadece insan sesi olan bölümleri işler
4. **Normalization (Librosa)**: Farklı mesafedeki konuşmacıların ses seviyelerini eşitler
5. **De-reverberation**: Yankı ve eko etkilerini azaltır

## API Endpoints

### Meetings
- `POST /api/meetings/` - Yeni toplantı oluştur
- `GET /api/meetings/` - Toplantı listesi
- `GET /api/meetings/{id}/` - Toplantı detayı
- `PATCH /api/meetings/{id}/` - Toplantı güncelle
- `POST /api/meetings/{id}/add_participant/` - Katılımcı ekle
- `GET /api/meetings/{id}/transcripts/` - Toplantı transkriptleri

### Transcripts
- `GET /api/transcripts/?meeting_id={id}` - Toplantıya göre transkriptler
- `PATCH /api/transcripts/{id}/` - Transkript güncelle
- `POST /api/transcripts/bulk_update_speaker/` - Toplu konuşmacı güncelleme

### WebSocket
- `ws://localhost:8000/ws/meeting/{meeting_id}/` - Canlı transkripsiyon

## Geliştirme Notları

### GPU Desteği
Whisper ve Pyannote modelleri GPU üzerinde çalıştırılabilir. CUDA yüklü bir sistem için:
```bash
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### RNNoise
RNNoise Python wrapper'ı requirements.txt'e dahil edilmemiştir. Manuel olarak yüklemek için:
```bash
# C library ve Python binding'i gerektirir
# Detaylı kurulum: https://github.com/xiph/rnnoise
```

### Production Deployment
Production ortamı için:
1. `DEBUG=False` yapın
2. `SECRET_KEY` güvenli bir değere ayarlayın
3. `ALLOWED_HOSTS` ve `CORS_ALLOWED_ORIGINS` ayarlayın
4. Gunicorn + Daphne kullanın
5. Nginx reverse proxy yapılandırın
6. SSL sertifikası ekleyin

## Sorun Giderme

### PostgreSQL Bağlantı Hatası
```bash
# PostgreSQL servisinin çalıştığından emin olun
sudo systemctl start postgresql
```

### Mikrofon İzni
Tarayıcınızın mikrofon erişimine izin verdiğinden emin olun. HTTPS veya localhost gereklidir.

### GPU Out of Memory
Whisper model boyutunu düşürün:
```python
# transcriber.py içinde
WhisperTranscriber(model_size="medium")  # veya "small"
```

### WebSocket Bağlantı Hatası
CORS ayarlarını kontrol edin ve Daphne sunucusunun çalıştığından emin olun.

## Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

## Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit edin (`git commit -m 'Add amazing feature'`)
4. Push edin (`git push origin feature/amazing-feature`)
5. Pull Request açın

## Destek

Sorularınız için GitHub Issues kullanabilirsiniz.

---

**SmartNote AI** - Kusursuz ses netliği ile akıllı toplantı notları
