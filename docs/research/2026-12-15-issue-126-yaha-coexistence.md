# Issue #126: совместимость с существующим Yaha Cloud / Home Assistant

Дата: 2026-12-15
Issue: <https://github.com/trudenboy/ma-provider-yandex-smarthome/issues/126>

## Проблема

Пользователь уже привязывал Yaha Cloud (`dext0r/yandex_smart_home`) через
Home Assistant к своему Яндекс Умному Дому. Ему не удаётся «привязать второй
экземпляр либо дополнить YaHa к умному дому с медиа плеерами из MA», и он
просит «добавить возможность подключения к существующему YaHa», чтобы
использовать вместе умные устройства из HA и медиаплееры из Music Assistant.

Нужно разделить два разных желания:

1. **Чтобы устройства MA были доступны Алисе в том же доме Яндекса рядом с
   устройствами HA** (не обязательно внутри того же навыка).
2. **Чтобы медиаплееры MA оказались внутри уже привязанного навыка Yaha Cloud**
   (одна привязка навыка/аккаунта на всё: устройства HA и плееры MA).

## Ограничения платформы и текущих сервисов

### Яндекс Умный Дом

- Провайдер (навык) — самостоятельный бэкенд: платформа запрашивает у него
  список устройств, состояния и действия; у одного навыка один Backend URL.
  См. [общую концепцию](https://yandex.ru/dev/dialogs/smart-home/doc/ru/concepts/general-concept.md),
  [протокол платформы](https://yandex.ru/dev/dialogs/smart-home/doc/ru/concepts/platform-protocol.md)
  и [правила публикации навыка](https://yandex.ru/dev/dialogs/smart-home/doc/ru/publishing.md).
- В одном Яндекс ID можно связать несколько производителей/навыков; их
  устройства отображаются в одном доме. Устройства разных производителей можно
  объединять в группы и сценарии. См.
  [справку Яндекса «Добавить устройство из приложения партнёра»](https://alice.yandex.ru/support/ru/smart-home/third-party/turn-on)
  и [«Группы устройств»](https://alice.yandex.ru/support/ru/smart-home/several/groups).
- Нет API «добавить устройство в чужой навык»: провайдер отдаёт только свои
  устройства, а платформа не умеет склеивать списки устройств двух бэкендов
  внутри одного навыка.

### Yaha Cloud и Home Assistant

- Публичный навык Yaha Cloud допускает **одну привязку аккаунта/экземпляра на
  Яндекс-аккаунт**. В документации Yaha прямо указано: «Платформы умного дома не
  позволяют подключать несколько учётных записей к одному навыку… не получится
  добавить несколько навыков Yaha Cloud к одному аккаунту УДЯ/Маруси». Для
  дополнительных HA предлагаются Cloud Plus (свой приватный навык), Direct,
  шаринг дома между аккаунтами или Remote Home Assistant. См.
  [«Подключение нескольких HA»](https://docs.yaha-cloud.ru/v1.1.x/config/multi-ha/)
  и [«Тип подключения»](https://docs.yaha-cloud.ru/v1.1.x/config/connection-type/).
- Cloud Plus в Yaha — это отдельный приватный навык, работающий через тот же
  облачный релей. У каждого приватного навыка свой OAuth-клиент/бэкенд, поэтому
  два экземпляра не могут «делить» один и тот же приватный навык.
- Пользователи Home Assistant уже имеют интеграцию Yaha Cloud, поэтому при
  попытке подключить Music Assistant в режиме Cloud возникает конфликт
  единственной привязки публичного навыка.

### Наш провайдер сейчас

- Три режима: **Cloud** (публичный навык Yaha Cloud), **Cloud Plus** (свой
  приватный навык через релей yaha-cloud.ru) и **Direct** (свой HTTPS-backend на
  webserver MA). См. `provider/plugin.py`, `provider/setup_flow.py`,
  `provider/cloud.py`, `provider/_smarthome_auto_create.py`.
- В `provider/manifest.json` стоит `"multi_instance": false`; текущая версия
  поддерживает один экземпляр провайдера на один сервер MA (в `known-issues.md`
  это описано как «Несколько аккаунтов пока не поддерживаются»).
- Официальная страница плагина MA также говорит: Cloud — «Only one thing per
  Yandex account can use it, so if you already have Yaha Cloud linked to
  something else such as Home Assistant, use Cloud Plus instead»
  ([Music Assistant Yandex Smart Home Plugin](https://www.music-assistant.io/plugins/yandex-smarthome/)).

### Home Assistant как мост (существующие компоненты)

- Официальная интеграция Music Assistant для Home Assistant создаёт
  `media_player`-сущности для всех плееров и групп MA
  ([Music Assistant integration](https://www.home-assistant.io/integrations/music_assistant/),
  [обзор интеграции MA](https://www.music-assistant.io/integration/)).
- Интеграция `dext0r/yandex_smart_home` поддерживает домен `media_player` и
  функции `volume_mute`, `volume_set`, `next_previous_track`,
  `select_source`, `turn_on_off`, `play_pause`, `play_media`
  ([документация Yaha: Параметры устройств](https://docs.yaha-cloud.ru/v1.1.x/config/entity/),
  [поддерживаемые устройства](https://docs.yaha-cloud.ru/v1.1.x/supported-devices/)).
- Значит, MA-плееры можно отдавать в **уже существующий** навык Yaha Cloud через
  Home Assistant, не создавая второй навык и не используя наш провайдер.

## Варианты решения

| Вариант | Что делать | Кому подходит | Стоимость / риски |
|---|---|---|---|
| **A. Cloud Plus / Direct (уже есть)** | В режиме Cloud Plus создать отдельный приватный навык для MA; устройства MA появятся в том же доме Яндекса рядом с устройствами Yaha Cloud. Direct — альтернатива без релея при наличии публичного HTTPS. | Всем, включая пользователей без HA и тех, кому нужны возможности нашего провайдера (плейлисты-слоты, каналы, mute и т.д.). | Работы в коде не нужны; нужно лишь пройти мастер и добавить второй навык в приложении. Ограничение: устройства остаются в отдельном навыке/провайдере, а не внутри Yaha Cloud; при одном и том же плеере в двух местах будут дубли. |
| **B. Мост через Home Assistant (zero-code)** | В HA установить/использовать интеграцию Music Assistant (плееры MA станут `media_player`-сущностями), затем включить нужные сущности в фильтр существующей интеграции `yandex_smart_home` (при необходимости задать `features` в `entity_config`). | Пользователям, у которых HA и Yaha Cloud уже настроены и хочется один навык/привычный список устройств. | Кода в нашем провайдере не требуется. Зависит от HA и его интеграций; возможности берутся из маппинга HA `media_player` → УДЯ; может понадобиться ручная настройка фильтра/функций; двойной хоп MA → HA → Яндекс. |
| **C. UX-подсказки в мастере и документации** | В первом шаге мастера и в описании Cloud явно писать, что публичный Yaha Cloud допускает только одну привязку, и предлагать Cloud Plus/Direct, если Yaha Cloud уже занят (например, Home Assistant). Добавить раздел документации «Совместимость с существующим YaHa/Home Assistant» с вариантами A и B. | Всем новым пользователям с существующим Yaha Cloud/HA. | Небольшой объём: строки в `provider/strings.json` и переводах, обновление docs-site, при желании тест на рендер/тексты. Риск минимальный. |
| **D. Подключение к существующему инстансу Yaha Cloud / общий навык** | Позволить нашему провайдеру добавлять устройства в уже привязанный навык Yaha Cloud или делить его облачный инстанс. | Тем, кто хочет буквально «дополнить YaHa», не создавая второй навык. | В нашем провайдере нереализуемо: один навык имеет один Backend URL и один аккаунт-линк; релей Yaha маршрутизирует привязанный инстанс одному WS-клиенту. Нужны изменения в `yaha-cloud.ru` и/или `dext0r/yandex_smart_home` (мультиплексирование бэкендов, общий список устройств, роутинг callback'ов, коллизии ID). Внешняя зависимость, безопасность и поддержка — высокий риск; лучше как upstream-предложение, а не изменение провайдера. |
| **E. Включить `multi_instance: true`** | Разрешить несколько конфигураций провайдера в одном MA (несколько Yandex-аккаунтов/навыков/наборов плееров). | Если под «вторым экземпляром» имеется в виду второй провайдер/аккаунт в одном MA. | Средний/большой объём: уникальные `task_id`, namespace Direct-маршрутов и OAuth-кодов на инстанс, проверка setup flow, тесты и изменение `manifest.json`/`known-issues`. Не решает слияние с существующим навыком YaHa; лучше отдельная spec/issue. |
| **F. Шаринг дома между Яндекс-аккаунтами** | Завести отдельный Яндекс-аккаунт для MA Cloud и поделиться домом с основным аккаунтом (способ 2 из документации Yaha). | Если Cloud Plus по какой-то причине недоступен. | Кода не требует; работает для УДЯ, ограничено для Маруси, менее удобно. |

## Рекомендация

1. **Сейчас закрыть практическую потребность пользователя** вариантом **A** или
   **B**: объяснить, что устройства из разных навыков уже работают в одном доме
   Яндекса, и дать пошаговую инструкцию:
   - Cloud Plus / Direct — если нужен сам провайдер MA;
   - мост MA → Home Assistant → существующий Yaha Cloud — если нужен один навык
     и плееры должны быть видны среди устройств HA.
2. **Небольшим изменением (вариант C)** улучшить мастер и docs-site:
   - в описании Cloud/Cloud Plus явно указать сценарий «Yaha Cloud уже привязан к
     Home Assistant»;
   - добавить раздел «Совместимость с Home Assistant / существующим YaHa» с
     двумя рецептами;
   - при необходимости дополнить `docs/CLOUD_PLUS_SETUP.md` и `known-issues.md`.
3. **Вариант D** не пытаться реализовать только в провайдере: если запрос на
   единый навык для HA и MA будет повторяться, оформить upstream-предложение в
   `yaha-cloud` / `dext0r/yandex_smart_home` с описанием требуемого протокола.
4. **Вариант E** вынести в отдельную задачу/спеку, если пользователи просят
   несколько независимых экземпляров провайдера или аккаунтов в одном MA; он не
   связан напрямую со слиянием с существующим YaHa.

## Источники

- Issue #126: <https://github.com/trudenboy/ma-provider-yandex-smarthome/issues/126>
- Yandex Smart Home, общая концепция и протокол платформы:
  <https://yandex.ru/dev/dialogs/smart-home/doc/ru/concepts/general-concept.md>,
  <https://yandex.ru/dev/dialogs/smart-home/doc/ru/concepts/platform-protocol.md>
- Yandex Smart Home, связка аккаунтов:
  <https://yandex.ru/dev/dialogs/smart-home/doc/ru/auth/how-it-works.md>
- Справка Яндекса: устройства партнёров и группы:
  <https://alice.yandex.ru/support/ru/smart-home/third-party/turn-on>,
  <https://alice.yandex.ru/support/ru/smart-home/several/groups>
- Yaha Cloud, несколько HA и типы подключения:
  <https://docs.yaha-cloud.ru/v1.1.x/config/multi-ha/>,
  <https://docs.yaha-cloud.ru/v1.1.x/config/connection-type/>
- Yaha, параметры `media_player` и поддерживаемые устройства:
  <https://docs.yaha-cloud.ru/v1.1.x/config/entity/>,
  <https://docs.yaha-cloud.ru/v1.1.x/supported-devices/>
- Music Assistant, официальные docs по Yandex Smart Home:
  <https://www.music-assistant.io/plugins/yandex-smarthome/>
- Home Assistant интеграция Music Assistant:
  <https://www.home-assistant.io/integrations/music_assistant/>,
  <https://www.music-assistant.io/integration/>
- Код провайдера: `provider/plugin.py`, `provider/setup_flow.py`,
  `provider/cloud.py`, `provider/_smarthome_auto_create.py`,
  `provider/manifest.json`.
