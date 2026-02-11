# Basit İş Planlama / Ödeme Takip CLI

Aklındaki senaryonun ilk versiyonu için hızlı bir komut satırı uygulaması:

- "şu yapıldı" tarzı kayıtlar
- Tarih bazlı takip (ör. 18 Şubat'ta yenile/öde)
- Açık/tamamlanan durumları
- Yaklaşan işleri görme

## Kullanım

```bash
python3 plan_tracker.py add "Fatura yenile" --kind odeme --due 2026-02-18 --note "Kredi kartı ile"
python3 plan_tracker.py add "Sprint planı" --kind is --due 2026-02-16
python3 plan_tracker.py list --status all
python3 plan_tracker.py upcoming --days 10
python3 plan_tracker.py done 1
```

## Kayıt tipleri

- `is`
- `odeme`
- `not`

## Veri dosyası

Aynı klasörde `tasks.json` dosyasında saklanır.
