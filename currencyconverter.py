import tkinter as tk
from tkinter import ttk
import requests
import json
import os
from datetime import datetime

# Константы
HISTORY_FILE = "conversion_history.json"
API_KEY = "YOUR_API_KEY"  # Ключ не сгенировался т.к. сайт https://www.exchangerate-api.com/ не открывается, видимо в России
BASE_URL = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/"

# Доступные валюты
CURRENCIES = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY", "TRY", "UAH", "KZT"]

# Глобальные переменные
history = []
amount_entry = None
from_currency = None
to_currency = None
result_label = None
error_label = None
history_listbox = None
root = None

def load_history():
    """Загрузка истории из JSON файла"""
    global history
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            loaded = json.load(f)
    else:
        history = []

def save_history_to_file():
    """Сохранение текущей истории в JSON"""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=4)

def add_to_history(amount, from_cur, to_cur, result, rate):
    """Добавление записи в историю"""
    global history
    record = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "amount": amount,
        "from": from_cur,
        "to": to_cur,
        "result": result,
        "rate": rate
    }
    history.insert(0, record)
    if len(history) > 10:
        history = history[:10]
    save_history_to_file()
    update_history_display()

def clear_history():
    """Очистка истории"""
    global history
    history = []
    save_history_to_file()
    update_history_display()
    show_error("История очищена", "green")

def format_history_record(record):
   
    return f"{record['time']} | {record['amount']}   {record['from']} => {record['result']} (курс: {record['rate']})"
   

def update_history_display():
    """Обновление отображения истории в Listbox"""
    global history_listbox
    history_listbox.delete(0, tk.END)
    
    for record in history:
        formatted_record = format_history_record(record)
        history_listbox.insert(tk.END, formatted_record)

def show_error(message, color="red"):
    """Показать сообщение об ошибке"""
    global error_label
    error_label.config(text=message, foreground=color)
    root.after(3000, lambda: error_label.config(text=""))

def convert():
    """Основная логика конвертации"""
    global amount_entry, from_currency, to_currency, result_label
    
    amount_str = amount_entry.get().strip()
    if not amount_str:
        show_error("Ошибка: Введите сумму")
        return
    
    amount = float(amount_str)
    if amount <= 0:
        show_error("Ошибка: Сумма должна быть положительным числом")
        return
    
    from_cur = from_currency.get()
    to_cur = to_currency.get()
    
    if not from_cur or not to_cur:
        show_error("Ошибка: Выберите валюты")
        return
    
    # Реальный API запрос
    url = BASE_URL + from_cur
    response = requests.get(url, timeout=10)
    data = response.json()
    
    if response.status_code == 200 and data.get("result") == "success":
        rate = data["conversion_rates"].get(to_cur)
        if rate is None:
            show_error(f"Ошибка: Курс для валюты {to_cur} не найден")
            return
        
        converted = amount * rate
        if converted.is_integer():
            result_text = f"{int(converted)}{to_cur}"
        else:
            result_text = f"{converted:.2f}{to_cur}"
        
        result_label.config(
            text=f"{amount}{from_cur} = {result_text} (курс: {rate:.4f})",
            foreground="blue"
        )
        
        add_to_history(amount, from_cur, to_cur, result_text, f"{rate:.4f}")
    else:
        error_msg = data.get("error-type", "Неизвестная ошибка")
        show_error(f"Ошибка API: {error_msg}")

def on_enter_key(event):
    """Обработчик нажатия Enter"""
    convert()

def on_listbox_select(event):
    """Обработчик выбора элемента в Listbox"""
    selection = history_listbox.curselection()
    if selection:
        index = selection[0]
        if index < len(history):
            record = history[index]
            amount_entry.delete(0, tk.END)
            amount_value = record['amount']
            if isinstance(amount_value, (int, float)):
                amount_entry.insert(0, str(amount_value))
            else:
                import re
                numbers = re.findall(r'[\d.]+', str(amount_value))
                if numbers:
                    amount_entry.insert(0, numbers[0])
                else:
                    amount_entry.insert(0, str(amount_value))
            
            from_currency.set(record['from'])
            to_currency.set(record['to'])
            convert()

def repair_history_file():
    """Функция для восстановления файла истории"""
    if os.path.exists(HISTORY_FILE):
        backup_file = HISTORY_FILE + ".backup"
        if not os.path.exists(backup_file):
            import shutil
            shutil.copy2(HISTORY_FILE, backup_file)
            show_error(f"Создан бэкап: {backup_file}", "green")
        
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)
        
        global history
        history = []
        update_history_display()
        show_error("Файл истории восстановлен", "green")

def create_widgets():
   
    global root, amount_entry, from_currency, to_currency, result_label, error_label, history_listbox
    
    main_frame = ttk.Frame(root, padding="10")
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    top_frame = ttk.Frame(main_frame)
    top_frame.pack(fill=tk.X, pady=(0, 5))
    
    ttk.Label(top_frame, text="Сумма:").pack(side=tk.LEFT, padx=(0, 5))
    amount_entry = ttk.Entry(top_frame, width=12)
    amount_entry.pack(side=tk.LEFT, padx=(0, 10))
    amount_entry.bind("<Return>", on_enter_key)
    
    ttk.Label(top_frame, text="Из:").pack(side=tk.LEFT, padx=(0, 5))
    from_currency = ttk.Combobox(top_frame, values=CURRENCIES, width=6, state="readonly")
    from_currency.pack(side=tk.LEFT, padx=(0, 10))
    from_currency.set("USD")
    from_currency.bind("<<ComboboxSelected>>", lambda e: convert())
    
    ttk.Label(top_frame, text="В:").pack(side=tk.LEFT, padx=(0, 5))
    to_currency = ttk.Combobox(top_frame, values=CURRENCIES, width=6, state="readonly")
    to_currency.pack(side=tk.LEFT, padx=(0, 10))
    to_currency.set("EUR")
    to_currency.bind("<<ComboboxSelected>>", lambda e: convert())
    
    convert_btn = ttk.Button(top_frame, text="Конвертировать", command=convert)
    convert_btn.pack(side=tk.LEFT, padx=(0, 10))
    
    result_label = ttk.Label(top_frame, text="Результат: -", font=("Arial", 10, "bold"), foreground="blue")
    result_label.pack(side=tk.LEFT, padx=(0, 10))
    
    clear_btn = ttk.Button(top_frame, text="Очистить историю", command=clear_history)
    clear_btn.pack(side=tk.LEFT, padx=(0, 10))
    
    save_btn = ttk.Button(top_frame, text="Сохранить историю", command=save_history_to_file)
    save_btn.pack(side=tk.LEFT, padx=(0, 10))
    
    error_label = ttk.Label(main_frame, text="", foreground="red")
    error_label.pack(fill=tk.X, pady=(0, 10))
    
    history_frame = ttk.LabelFrame(main_frame, text="История конвертаций")
    history_frame.pack(fill=tk.BOTH, expand=True)
    
    listbox_frame = ttk.Frame(history_frame)
    listbox_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    history_listbox = tk.Listbox(listbox_frame, height=10, font=("Courier", 9))
    history_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=history_listbox.yview)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    history_listbox.configure(yscrollcommand=scrollbar.set)
    
    history_listbox.bind("<<ListboxSelect>>", on_listbox_select)

def main():
    """Главная функция запуска приложения"""
    global root
    root = tk.Tk()
    root.title("Currency Converter")
    root.geometry("950x450")
    
    load_history()
    create_widgets()
    update_history_display()
    root.mainloop()

if __name__ == "__main__":
    main()