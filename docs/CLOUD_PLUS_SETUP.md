# Настройка Cloud Plus

Cloud Plus — режим подключения через облачный релей yaha-cloud.ru с вашим
собственным приватным навыком Яндекс.Диалогов. Он нужен, если публичный навык
Yaha Cloud уже привязан к вашему аккаунту (например, через Home Assistant) или
если вы хотите отдельный приватный навык для Music Assistant.

Как вариант для пользователей Home Assistant можно вместо отдельного навыка
передать плееры MA в существующий навык Yaha Cloud через интеграцию
`yandex_smart_home` — см. раздел
[«Совместимость с Home Assistant / существующим YaHa»](https://trudenboy.github.io/ma-provider-yandex-smarthome/configuration/).

## Установка провайдера

Провайдер устанавливается из
[Music Assistant Community Catalog](https://github.com/music-assistant/community-catalog)
в Music Assistant 2.11+ (каналы 2.11, beta, nightly). Включите community catalog
в **Settings → Marketplace** и установите **Yandex Smart Home** на вкладке
**Plugins**. Подробности — в
[настройке](https://trudenboy.github.io/ma-provider-yandex-smarthome/configuration/).

## Настройка через мастер

1. Откройте настройки провайдера **Yandex Smart Home** и запустите мастер
   настройки (при добавлении плагина он запускается сам; для изменения
   подключения используйте перенастройку провайдера).
2. Выберите **Connection Type → Cloud Plus (private skill)**.
3. Укажите **Instance Name** — это имя получит приватный навык при автоматическом
   создании — и выберите **Yandex account source**: войти своим аккаунтом по коду
   подтверждения или использовать аккаунт уже настроенного провайдера
   **Яндекс Музыка**.
4. Дождитесь шага регистрации облака: мастер зарегистрирует приватный экземпляр
   на yaha-cloud.ru.
5. Выберите способ настройки навыка:
   - **Create the skill for me (recommended)** — мастер покажет код и адрес
     подтверждения (`ya.ru/device`), войдёт в Яндекс и сам создаст приватный
     навык; **Skill ID** заполнится автоматически;
   - **I already have a skill** — вставьте **Skill ID** навыка, созданного
     вручную (UUID из адреса
     `https://dialogs.yandex.ru/developer/skills/<skill_id>`).
6. Получите **Skill OAuth token**: откройте ссылку рядом с полем, разрешите
   доступ для «Яндекс.Диалогов», скопируйте `access_token` из адреса после
   `#access_token=` и вставьте его в поле.
7. Мастер покажет одноразовый код привязки. В приложении **Дом с Алисой** (или
   «Яндекс») откройте **Устройства → Добавить устройство → Умный дом**, выберите
   ваш приватный навык и введите код. Подтвердите привязку в мастере.

Если автоматическое создание навыка прервалось, запустите мастер повторно:
он продолжит с сохранённого шага (уже подтверждать вход в Яндекс заново не нужно).

## Ручное создание навыка (запасной вариант)

Если автоматическое создание недоступно, навык можно создать в
[консоли Яндекс.Диалогов](https://dialogs.yandex.ru/developer/smart-home)
вручную и выбрать в мастере способ **I already have a skill**.

В форме навыка укажите:

- **Backend URL**: `https://yaha-cloud.ru/api/yandex_smart_home`
- **Access type**: Private
- **Account linking**:
  - Client identifier: `yandex_smart_home:<cloud_instance_id>` (ID облачного
    экземпляра, который зарегистрировал мастер);
  - Client secret: `secret`
  - Authorization URL: `https://yaha-cloud.ru/oauth/authorize`
  - Token endpoint: `https://yaha-cloud.ru/oauth/token`
  - Refresh token endpoint: `https://yaha-cloud.ru/oauth/token`

Опубликуйте навык, затем скопируйте его **Skill ID** из адреса консоли и
продолжите мастер: введите Skill ID, получите **Skill OAuth token** и пройдите
привязку по одноразовому коду.

## Частые проблемы

- **Навык не виден в приложении Яндекса.** Приватный навык виден только тому
  аккаунту Яндекса, который его создал. Убедитесь, что вход в мастере и вход в
  приложении выполнен под одним аккаунтом.
- **Не приходят обновления состояния.** Проверьте, что **Skill OAuth token**
  действителен и принадлежит тому же аккаунту; в логах Music Assistant ищите
  сообщения `State callback failed`. Яндекс.Диалоги отвечают HTTP 202 (а не 200)
  на успешный callback — это нормально.
- **Дубли устройств.** Если Home Assistant тоже публикует плееры через публичный
  навык Yaha Cloud, настройте список **Exposed Players** в обоих интеграциях или
  используйте для медиаплееров только Cloud Plus.
