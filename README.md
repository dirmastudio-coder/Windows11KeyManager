# Windows 11 Key Manager (WKM 11)

[ EN ]

A simple GUI utility for managing Windows 11 activation keys via KMS. The interface is styled to look like the classic Windows XP Luna theme.

A ready-to-use compiled version is available as `wkm11.exe`.

### Features
*   **KMS Activation:** Install GVLK keys for various Windows 11 editions and activate them via a custom KMS server.
*   **License Cleanup:** Remove the current product key and clear it from the registry (`slmgr /upk` and `/cpky`).
*   **Store Restore:** Backup and rename `tokens.dat` to rebuild the licensing store (`slmgr /rilc`). *Requires a reboot.*
*   **System Repair:** Built-in shortcuts to run `DISM /RestoreHealth` and `SFC /scannow`.
*   **Custom UI:** Frameless window with a custom-drawn Windows XP style title bar, gradient buttons, and classic group boxes.
*   **Real-time Logs:** Displays all executed commands and their outputs.

### Usage
1. Download `wkm11.exe`.
2. Right-click and select **"Run as administrator"** (the app will try to elevate itself if you forget, but it's better to do it manually).
3. Select your Windows edition, verify the GVLK, and enter your KMS server address.
4. Click **"Install and activate"**.


[ RU ]

Простая графическая утилита для управления ключами активации Windows 11 через KMS. Интерфейс выполнен в стиле классической темы оформления Windows XP — «Luna».

Готовая скомпилированная версия доступна в виде файла `wkm11.exe`.

### Возможности
*   **Активация через KMS:** Установка ключей GVLK для различных редакций Windows 11 и их активация с использованием указанного KMS-сервера.
*   **Очистка лицензии:** Удаление текущего ключа продукта и его очистка из реестра (команды `slmgr /upk` и `/cpky`).
*   **Восстановление хранилища лицензий:** Создание резервной копии и переименование файла `tokens.dat` для восстановления хранилища лицензий (команда `slmgr /rilc`). *Требуется перезагрузка.*
*   **Восстановление системы:** Встроенные функции для запуска команд `DISM /RestoreHealth` и `SFC /scannow`.
*   **Пользовательский интерфейс:** Окно без стандартной рамки, стилизованное под Windows XP: с отрисованным вручную заголовком, градиентными кнопками и классическими групповыми рамками (group boxes).
*   **Логи в реальном времени:** Отображение всех выполненных команд и результатов их выполнения.

### Использование
1. Скачайте файл `wkm11.exe`.
2. Нажмите правой кнопкой мыши на файл и выберите пункт **«Запуск от имени администратора»** (приложение попытается запросить права администратора автоматически, если вы забудете это сделать, но лучше выполнить действие вручную).
3. Выберите редакцию Windows, проверьте ключ GVLK и введите адрес вашего KMS-сервера.
4. Нажмите кнопку **«Установить и активировать»** («Install and activate»).
