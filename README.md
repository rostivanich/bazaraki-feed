# Bazaraki XML — 15 объявлений (продажа, €1–2 млн)

Файл `bazaraki.xml` — готовый фид в формате Bazaraki. 15 объектов: по 5 от каждого застройщика,
размазаны по диапазону €1 000 000 – €2 000 000, приоритет ликвидности и разных локаций.

## Что внутри

| № | € | Объект | Локация | Категория | Фото |
|---|---|---|---|---|---|
| Aristo |||||
| 1 | 1 100 000 | 3-сп. вилла с бассейном | Peyia | Houses (678) | 3 |
| 2 | 1 280 000 | 3-сп. вилла (готова) | Kouklia/Venus Rock | Houses | 16 |
| 3 | 1 583 000 | 3-сп. вилла | Kouklia/Venus Rock | Houses | 2 |
| 4 | 1 750 000 | 4-сп. вилла | Peyia | Houses | 6 |
| 5 | 2 000 000 | 5-сп. вилла | Limassol | Houses | 16 |
| Leptos |||||
| 6 | 1 040 000 | 3-сп. вилла | Tsada | Houses | 8 |
| 7 | 1 395 000 | 3-сп. вилла | Tala/Kamares | Houses | 7 |
| 8 | 1 570 000 | 2-сп. апартамент | Limassol/Cavalli Tower | Apartments (3528) | 16 |
| 9 | 1 622 000 | 2-сп. апартамент | Limassol/Cavalli Tower | Apartments | 16 |
| 10 | 1 950 000 | 3-сп. вилла | Chloraka | Houses | 10 |
| Pafilia |||||
| 11 | 1 070 000 | 3-сп. вилла | Yermasoyia/Lana | Houses | 6 |
| 12 | 1 215 000 | 3-сп. вилла | Tsada/Minthis | Houses | 6 |
| 13 | 1 420 000 | 3-сп. вилла | Tsada/Minthis | Houses | 6 |
| 14 | 1 700 000 | 3-сп. вилла | Latsi/Amorosa | Houses | 8 |

Итого **14 объявлений, все с фото** (Konia убрана из-за отсутствия фото). Все ссылки на фото проверены.

## Как выложить на GitHub и подключить к Bazaraki

1. Зайди на https://github.com → **New repository** → имя, например `bazaraki-feed`, тип **Public** → Create.
2. На странице репозитория: **Add file → Upload files** → перетащи `bazaraki.xml` → **Commit changes**.
3. Открой файл в репозитории, нажми кнопку **Raw**. Скопируй URL из адресной строки — он вида:
   `https://raw.githubusercontent.com/<логин>/bazaraki-feed/main/bazaraki.xml`
4. Вставь этот URL в личном кабинете Bazaraki: **Profile → Settings → XML settings** → поле фида → **Save feed**.
5. Bazaraki подтягивает файл раз в ~1–3 часа. После первой загрузки объявления уходят на модерацию.

**Обновление:** когда нужно поменять объекты/цены — я пересобираю `bazaraki.xml`, ты заливаешь ту же
кнопку **Upload files** (перезаписать) в тот же репозиторий. URL остаётся прежним.

## Допущения (при необходимости поправлю и пересоберу)
- **Готовность:** у всех кроме готовой виллы Aristo №2 стоит «Under construction» (в фидах нет точного
  статуса по юниту).
- **Энергоэффективность:** Aristo — реальные классы из фида; Leptos и Pafilia — «In Progress»
  (класса в фиде нет).
- **Фото Pafilia** взяты с CDN застройщика (`media.pafilia.cn`); у Neo и Konia фото недоступны, поэтому
  Pafilia = Lana + Minthis×2 + Amorosa (4 объекта, все с фото).
