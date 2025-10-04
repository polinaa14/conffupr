#!/bin/bash
# Тест всех конфигурационных параметров

echo "Тест 1: Пользовательское приглашение"
python shell_emulator.py --prompt "МояОболочка>>"

echo -e "\nТест 2: VFS путь"
python shell_emulator.py --vfs-path "/tmp" --prompt "VFS-Test>>"

echo -e "\n Тест 3: Стартовый скрипт"
python shell_emulator.py --startup-script test_script1.sh

echo -e "\nТест 4: Все параметры вместе"
python shell_emulator.py --vfs-path "/home" --prompt "Full-Test>>" --startup-script test_script1.sh
