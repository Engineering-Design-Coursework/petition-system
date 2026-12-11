# Proje Planı

**Son güncelleme:** 11 Aralık 2026

Görev dağılımı (kim aldı, ne zaman bitti) ekibin Google Sheets tablosunda, **"PROJE-TASK MANAGEMENT"**, tutulur.
Kodlama görevlerinin durumu için: `python scripts/check.py` (en altta ✅ / ⏳ tablosu).
Bu dosyada takvim, teslim kuralları ve tabloda olmayan ekip işleri yer alır.

## Takvim

| Faz | Tarih | Hedef | Son teslim / Durum |
|---|---|---|---|
| 0 — Kurulum | 13–16 Eki | İskelet, CI, belgeler, sözleşme testleri, Firebase projesi | ✅ Tamamlandı |
| 1 — Kampanya çekirdeği | 17–26 Eki | Kampanya oluştur/listele/detay/ara, mobil uyum (T1.1–T1.8) | ✅ Tamamlandı |
| 2 — İmza ve doğrulama | 22–30 Eki | Firebase girişi, tekil imza, canlı ilerleme, paylaşım, Firestore (T2.1–T2.8) | ✅ Tamamlandı |
| Ara rapor | 31 Eki | 197 test (%96 kapsam), Render + gerçek Firebase doğrulaması, ara rapor | ✅ Tamamlandı |
| Vize haftası | 2–9 Kas | Ara dönem / hata düzeltme | ✅ Geçti |
| 3 — Özellik ve kalite | 4–11 Ara | T3.1–T3.8 (kampanya kapatma, CI kapıları, mutation, emulator, E2E, duman testi, a11y) | **11 Ara** |
| 4 — Kabul testi ve ölçüm | 12–14 Ara | UAT (≥ 5 öğrenci), NFR-3 yerel yanıt süresi ölçümü (< 500 ms), hata düzeltme | **14 Ara** |
| Final raporu | 15–18 Ara | Final raporu, yeni bulgular ve ekran görüntüleri, PDF teslimi | **18 Ara, 23:59** |
| Final sunumu | 19–25 Ara | Ayrı sunum dosyası, demo hazırlığı, zamanlama provası | **25 Ara** |

## Faz 3 — Özellik ve kalite (4–11 Aralık)

Görev dağılımı Google Sheets'te yapılır; önerilen sıra:

1. **T3.2** Coverage kapısı (%85) — `.github/workflows/ci.yml` (`NFR-4`)
2. **T3.7** `pip-audit` güvenlik taraması — `.github/workflows/ci.yml`
3. **T3.1** Kampanyayı kapatma — `app/services/petition_service.py` + route/şablon (`FR-10`, önce sözleşme testleri)
4. **T3.8** Erişilebilirlik kontrolü — `app/templates/`
5. **T3.3** Mutation testing (`mutmut`) — `.github/workflows/`
6. **T3.4** Firestore Emulator testleri — `tests/integration/`
7. **T3.5** Playwright uçtan uca (E2E) testler — `tests/e2e/`
8. **T3.6** Render'a güncel yayın + duman testi

## Faz 4 — Kabul testi ve ölçüm (12–14 Aralık)

- [ ] En az 5 öğrenciyle kabul testi (UAT) ve kısa geri bildirim özeti
- [x] Yerel yanıt süresi ölçümü (`NFR-3`: < 500 ms) — `scripts/measure_latency.py` ile doğrulandı (maks 52.18 ms)
- [ ] Görev tablosundaki elle deneme satırlarının (demo modu + gerçek Firebase) güncellenmesi
- [ ] UAT sırasında bulunan ufak hataların giderilmesi

## Final raporu (15–18 Aralık — son teslim: 18 Aralık 2026, 23:59)

**Teslim kuralları:**
- **Alıcı:** `cen317engineeringdesign@gmail.com`
- **Format:** `.pdf` *(kesinlikle `.docx` veya `.pdf` dışı formatta gönderilmeyecek)*
- **Konu:** Yalnızca takım bilgisi (örn. `24. Takım`) — **proje konusu kesinlikle yazılmayacak**

**Yapılacaklar:**
- [ ] Faz 3–4 sonuçlarının (kampanya kapatma, coverage kapısı, mutation skoru, emulator/E2E testleri, `pip-audit`, erişilebilirlik, UAT ve performans ölçümü) rapora eklenmesi
- [ ] Güncel ekran görüntüleri ve CI/test özetleri
- [ ] Ara rapordaki `(verify year)` notunun doğrulanıp kaldırılması ve kaynakların (APA 7) son kontrolü
- [ ] Bölüm Word şablonuna aktarım, kod eklerinin biçimlendirilmesi ve `.pdf` dışa aktarımı
- [ ] 18 Aralık 23:59'dan önce e-posta gönderimi

## Final sunumu (19–25 Aralık — tarih: 25 Aralık 2026)

**Sunum kuralları:**
- Raporun kendisi değil, **rapor ve proje üzerinden hazırlanmış ayrı bir sunum dosyası** sunulacak
- **Süre:** 15 dakika sunum + 5 dakika soru-cevap
- **Katılım:** Tüm takım üyeleri (Süleyman, Emir, Görkem) katılacak
- Saat bilgisi duyurulduğunda buraya eklenecek

**Yapılacaklar:**
- [ ] Sunum dosyasının hazırlanması (problem, mimari, güvenlik/mükerrer imza engeli, TDD + test teknikleri, canlı/kayıtlı demo, Faz 3–4 kalite ve UAT sonuçları)
- [ ] Ekip içi süre paylaşımı (kişi başı ~5 dk) ve en az bir tam zamanlamalı prova
- [ ] Canlı demo için yedek ekran kaydı hazırlanması
