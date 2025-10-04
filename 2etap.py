#!/usr/bin/env python3
"""
Эмулятор командной оболочки ОС - Этап 2
Вариант №23
"""

import os
import shlex
import subprocess
import getpass
import socket
import argparse
import sys

class ShellEmulator:
    def __init__(self, vfs_path=None, custom_prompt=None, startup_script=None):
        # Инициализация с параметрами конфигурации
        self.running = True
        self.current_dir = os.getcwd()
        self.vfs_path = vfs_path or os.getcwd()
        self.custom_prompt = custom_prompt
        self.startup_script = startup_script

        # Отладочный вывод параметров
        print("=== КОНФИГУРАЦИЯ ЭМУЛЯТОРА ===")
        print(f"VFS путь: {self.vfs_path}")
        print(f"Пользовательское приглашение: {self.custom_prompt or 'не задано'}")
        print(f"Стартовый скрипт: {self.startup_script or 'не задан'}")
        print("=" * 40)

    def get_prompt(self):
        """Формирование приглашения с учетом пользовательской настройки"""
        if self.custom_prompt:
            return self.custom_prompt + " "

        # Стандартное приглашение
        username = getpass.getuser()
        hostname = socket.gethostname()
        home_dir = os.path.expanduser("~")
        current_dir = os.getcwd()

        if current_dir.startswith(home_dir):
            display_dir = "~" + current_dir[len(home_dir):]
        else:
            display_dir = current_dir

        return f"{username}@{hostname}:{display_dir}$ "

    def parse_command(self, command_line):
        """Парсер командной строки с поддержкой переменных окружения"""
        try:
            args = shlex.split(command_line)
            parsed_args = []
            for arg in args:
                if arg.startswith('$'):
                    var_name = arg[1:]
                    var_value = os.environ.get(var_name, arg)
                    parsed_args.append(var_value)
                else:
                    parsed_args.append(arg)
            return parsed_args
        except Exception as e:
            print(f"Ошибка парсинга: {e}")
            return []

    def expand_path(self, path):
        """Раскрытие специальных символов в путях"""
        if path.startswith('~'):
            path = os.path.expanduser(path)
        path = os.path.expandvars(path)
        return path

    def execute_script(self, script_path):
        """Выполнение стартового скрипта"""
        if not os.path.exists(script_path):
            print(f"Ошибка: скрипт '{script_path}' не найден")
            return False

        try:
            with open(script_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()

            print(f"\n=== ВЫПОЛНЕНИЕ СКРИПТА: {script_path} ===")

            for line_num, line in enumerate(lines, 1):
                line = line.strip()

                # Пропускаем пустые строки и комментарии
                if not line or line.startswith('#'):
                    continue

                print(f"\n[{line_num}] {self.get_prompt()}{line}")

                # Выполняем команду
                args = self.parse_command(line)
                if args:
                    self.execute_command(args, from_script=True)

            print(f"\n=== ВЫПОЛНЕНИЕ СКРИПТА ЗАВЕРШЕНО ===")
            return True

        except Exception as e:
            print(f"Ошибка при выполнении скрипта: {e}")
            return False

    def execute_command(self, args, from_script=False):
        """Выполнение команды"""
        if not args:
            return

        command = args[0]

        # Команда выхода
        if command == "exit":
            self.running = False
            if not from_script:
                print("Выход из эмулятора")

        # Команда ls - заглушка
        elif command == "ls":
            if not from_script:
                print(f"Команда: ls")
                if len(args) > 1:
                    print(f"Аргументы: {args[1:]}")
                else:
                    print("Аргументы: нет")
            else:
                print(f"ls: вывод содержимого директории")

        # Команда cd - заглушка
        elif command == "cd":
            if not from_script:
                print(f"Команда: cd")
                if len(args) > 1:
                    target_dir = self.expand_path(args[1])
                    print(f"Аргумент: {target_dir}")
                else:
                    print("Аргументы: нет (переход в домашнюю директорию)")
            else:
                print(f"cd: смена директории")

        # Команда echo
        elif command == "echo":
            if len(args) > 1:
                print(' '.join(args[1:]))
            else:
                print()

        # Команда pwd
        elif command == "pwd":
            print(os.getcwd())

        # Попытка выполнить системную команду
        else:
            try:
                result = subprocess.run(args, capture_output=True, text=True)
                if result.returncode == 0:
                    print(result.stdout, end='')
                else:
                    print(f"Ошибка выполнения команды: {command}")
                    if result.stderr:
                        print(result.stderr, end='')
            except FileNotFoundError:
                print(f"Неизвестная команда: {command}")
            except Exception as e:
                print(f"Ошибка при выполнении команды: {e}")

    def run(self):
        """Основной цикл REPL"""
        # Выполняем стартовый скрипт если задан
        if self.startup_script:
            self.execute_script(self.startup_script)

        print("\nДобро пожаловать в эмулятор командной оболочки!")
        print("Доступные команды: ls, cd, echo, pwd, exit")
        print("Поддерживаются переменные окружения ($HOME, $USER, etc.)")
        print("Для выхода введите 'exit'")
        print("-" * 50)

        while self.running:
            try:
                prompt = self.get_prompt()
                user_input = input(prompt).strip()

                if not user_input:
                    continue

                args = self.parse_command(user_input)
                self.execute_command(args)

            except KeyboardInterrupt:
                print("\nДля выхода введите 'exit'")
            except EOFError:
                print("\nВыход из эмулятора")
                break
            except Exception as e:
                print(f"Неожиданная ошибка: {e}")

def parse_arguments():
    """Парсинг аргументов командной строки"""
    parser = argparse.ArgumentParser(description='Эмулятор командной оболочки ОС')

    parser.add_argument(
        '--vfs-path',
        help='Путь к физическому расположению VFS',
        default=os.getcwd()
    )

    parser.add_argument(
        '--prompt',
        help='Пользовательское приглашение к вводу',
        default=None
    )

    parser.add_argument(
        '--startup-script',
        help='Путь к стартовому скрипту',
        default=None
    )

    return parser.parse_args()

def main():
    """Точка входа в программу"""
    args = parse_arguments()

    # Создаем эмулятор с переданными параметрами
    shell = ShellEmulator(
        vfs_path=args.vfs_path,
        custom_prompt=args.prompt,
        startup_script=args.startup_script
    )

    shell.run()

if __name__ == "__main__":
    main()
