# Конечно! Ниже приведён **полностью прокомментированный** Python-скрипт для вашего приложения "Записная книжка контактов" с графическим интерфейсом. Каждая строка (или блок) имеет пояснение, чтобы вы могли понять, как работает программа.
#
# ---
#
# ```python
import json  # Для работы с JSON-данными
import os  # Для работы с файловой системой
import tkinter as tk  # Основной модуль для GUI
from tkinter import messagebox, filedialog, ttk, simpledialog  # Вспомогательные модули для диалогов и виджетов
from colorama import Fore, init  # Для цветного вывода в консоль (опционально)
init(autoreset=True)  # Автоматически сбрасывает цвет после каждого print()

# Путь к папке с контактами и файлом по умолчанию
CONTACTS_DIR = 'contacts'
DEFAULT_CONTACTS_FILE = os.path.join(CONTACTS_DIR, 'default_contacts.json')

# Создаём папку contacts, если её нет
def ensure_dir_exists():
    if not os.path.exists(CONTACTS_DIR):
        os.makedirs(CONTACTS_DIR)

# Загружаем контакты из файла
def load_contacts(file_path):
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []  # Если файл не существует, возвращаем пустой список

# Сохраняем контакты в файл
def save_contacts(contacts, file_path):
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(contacts, f, indent=4, ensure_ascii=False)

# Проверяем корректность телефона
def is_valid_phone(phone):
    return phone.replace('+', '').replace('-', '').replace(' ', '').isdigit()

# Основной класс приложения
class ContactApp:
    def __init__(self, root):
        self.root = root  # Основное окно приложения
        self.root.title("Записная книжка контактов")  # Название окна
        self.file_path = os.path.join(CONTACTS_DIR, 'default_contacts.json')  # Путь к файлу контактов
        self.contacts = load_contacts(self.file_path)  # Загружаем контакты

        # Переменные для ввода имени и телефона
        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()

        # Интерфейс: метки и поля ввода
        tk.Label(root, text="Имя:").grid(row=0, column=0, padx=10, pady=5)
        self.name_entry = tk.Entry(root, textvariable=self.name_var)
        self.name_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(root, text="Телефон:").grid(row=1, column=0, padx=10, pady=5)
        self.phone_entry = tk.Entry(root, textvariable=self.phone_var)
        self.phone_entry.grid(row=1, column=1, padx=10, pady=5)

        # Кнопки
        self.add_button = tk.Button(root, text="Добавить", command=self.add_contact)
        self.add_button.grid(row=2, column=0, padx=10, pady=5)

        self.view_button = tk.Button(root, text="Просмотреть", command=self.view_contacts)
        self.view_button.grid(row=2, column=1, padx=10, pady=5)

        self.search_button = tk.Button(root, text="Поиск", command=self.search_contact)
        self.search_button.grid(row=3, column=0, padx=10, pady=5)

        self.delete_button = tk.Button(root, text="Удалить", command=self.delete_contact)
        self.delete_button.grid(row=3, column=1, padx=10, pady=5)

        self.edit_button = tk.Button(root, text="Редактировать", command=self.edit_contact)
        self.edit_button.grid(row=4, column=0, padx=10, pady=5)

        self.save_button = tk.Button(root, text="Сохранить", command=self.save_contacts_gui)
        self.save_button.grid(row=4, column=1, padx=10, pady=5)

        self.select_file_button = tk.Button(root, text="Выбрать файл", command=self.select_contacts_file)
        self.select_file_button.grid(row=5, column=0, padx=10, pady=5)

        # Таблица контактов
        self.tree = ttk.Treeview(root, columns=("name", "phone"), show='headings')
        self.tree.heading("name", text="Имя")
        self.tree.heading("phone", text="Телефон")
        self.tree.grid(row=6, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)

        # Настройка расширения таблицы
        root.grid_rowconfigure(6, weight=1)
        root.grid_columnconfigure(0, weight=1)

    # Добавление нового контакта
    def add_contact(self):
        name = self.name_var.get().strip()
        phone = self.phone_var.get().strip()
        if not name or not phone:
            messagebox.showerror("Ошибка", "Пожалуйста, заполните все поля.")
            return
        if not is_valid_phone(phone):
            messagebox.showerror("Ошибка", "Некорректный формат телефона.")
            return
        self.contacts.append({"name": name, "phone": phone})
        self.name_var.set("")
        self.phone_var.set("")
        self.refresh_list()
        messagebox.showinfo("Успех", "Контакт добавлен!")

    # Обновление списка контактов
    def view_contacts(self):
        self.refresh_list()

    # Очистка и перерисовка таблицы
    def refresh_list(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for contact in self.contacts:
            self.tree.insert("", "end", values=(contact["name"], contact["phone"]))

    # Поиск контакта
    def search_contact(self):
        query = self.name_var.get().strip().lower()
        if not query:
            messagebox.showerror("Ошибка", "Введите имя для поиска.")
            return
        results = [c for c in self.contacts if query in c["name"].lower() or query in c["phone"]]
        self.refresh_list_with_results(results)

    # Обновление таблицы результатами поиска
    def refresh_list_with_results(self, contacts):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for contact in contacts:
            self.tree.insert("", "end", values=(contact["name"], contact["phone"]))

    # Удаление контакта
    def delete_contact(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите контакт для удаления.")
            return
        item = self.tree.item(selected)
        name = item["values"][0]
        self.contacts = [c for c in self.contacts if c["name"] != name]
        self.refresh_list()
        messagebox.showinfo("Успех", "Контакт удален.")

    # Редактирование контакта
    def edit_contact(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите контакт для редактирования.")
            return
        item = self.tree.item(selected)
        name = item["values"][0]
        for contact in self.contacts:
            if contact["name"] == name:
                new_name = simpledialog.askstring("Редактировать", f"Новое имя ({contact['name']}):", initialvalue=contact["name"])
                if new_name is None:
                    return
                while True:
                    new_phone = simpledialog.askstring("Редактировать", f"Новый телефон ({contact['phone']}):", initialvalue=contact["phone"])
                    if new_phone is None:
                        return
                    if is_valid_phone(new_phone):
                        break
                    messagebox.showerror("Ошибка", "Некорректный формат телефона.")
                contact["name"] = new_name
                contact["phone"] = new_phone
                self.refresh_list()
                messagebox.showinfo("Успех", "Контакт обновлён!")
                return

    # Выбор файла для хранения контактов
    def select_contacts_file(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])
        if file_path:
            self.file_path = file_path
            self.contacts = load_contacts(self.file_path)
            self.refresh_list()
            messagebox.showinfo("Успех", f"Файл {file_path} выбран.")

    # Сохранение контактов в файл
    def save_contacts_gui(self):
        save_contacts(self.contacts, self.file_path)
        messagebox.showinfo("Успех", "Данные сохранены!")

if __name__ == "__main__":
    ensure_dir_exists()  # Гарантируем существование папки contacts
    root = tk.Tk()  # Создаём главное окно
    app = ContactApp(root)  # Инициализируем приложение
    root.mainloop()  # Запускаем главный цикл событий
# ```
#
# ---
#
## 📌 Что делает каждая часть кода?

# | Блок | Описание |
# |------|----------|
# | `import` | Подключает нужные модули |
# | `ensure_dir_exists()` | Создаёт папку для хранения данных |
# | `load_contacts()` / `save_contacts()` | Загрузка/сохранение контактов в JSON |
# | `is_valid_phone()` | Проверяет, является ли телефон корректным |
# | `ContactApp.__init__()` | Инициализация GUI и всех кнопок |
# | `add_contact()` | Добавляет новый контакт |
# | `refresh_list()` | Обновляет отображение контактов |
# | `search_contact()` | Ищет контакт по имени или телефону |
# | `delete_contact()` | Удаляет выбранный контакт |
# | `edit_contact()` | Редактирует выбранный контакт |
# | `select_contacts_file()` | Позволяет выбрать файл для хранения контактов |
# | `save_contacts_gui()` | Сохраняет контакты в текущий файл |
# | `root.mainloop()` | Запускает GUI-приложение |
#
# ---
#
# Если хотите, я могу:
# - Переписать это приложение на другой фреймворк (например, `PyQt`).
# - Перевести интерфейс на английский.
# - Добавить темную тему и другие улучшения.
#
# Готов помочь дальше! 😊