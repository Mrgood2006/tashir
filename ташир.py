import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import json

class TashirPizzaCourierTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("🍕 ТАШИР ПИЦЦА - Курьерская система")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1a1a2e')
        
        # Инициализация БД
        self.init_database()
        
        # Создание интерфейса
        self.create_main_interface()
        
        # Загрузка данных
        self.load_orders()
    
    def init_database(self):
        """База данных для пиццерии"""
        self.conn = sqlite3.connect('tashir_pizza_orders.db')
        self.cursor = self.conn.cursor()
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS pizza_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_number TEXT UNIQUE,
                customer_name TEXT,
                customer_phone TEXT,
                delivery_address TEXT,
                pizzas TEXT,
                drinks TEXT,
                total_amount REAL,
                payment_method TEXT,
                status TEXT DEFAULT 'Принят',
                courier_name TEXT DEFAULT 'Не назначен',
                estimated_time TEXT,
                created_date TEXT,
                updated_date TEXT,
                notes TEXT
            )
        ''')
        self.conn.commit()
    
    def create_main_interface(self):
        """Основной интерфейс"""
        # Заголовок
        title_frame = tk.Frame(self.root, bg='#16213e', height=60)
        title_frame.pack(fill=tk.X, pady=(0,10))
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="🍕 ТАШИР ПИЦЦА", font=('Arial', 28, 'bold'), 
                bg='#16213e', fg='#ff6b35').pack(side=tk.LEFT, padx=20, pady=10)
        
        tk.Label(title_frame, text="🟢 Система активна", font=('Arial', 14), 
                bg='#16213e', fg='#00ff88').pack(side=tk.RIGHT, padx=20, pady=15)
        
        # Основной контейнер
        main_frame = tk.Frame(self.root, bg='#1a1a2e')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Левая панель - форма заказа
        left_frame = tk.LabelFrame(main_frame, text="➕ НОВЫЙ ЗАКАЗ", 
                                  font=('Arial', 16, 'bold'), bg='#0f3460', fg='white')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,15))
        
        # Правая панель - список заказов
        right_frame = tk.LabelFrame(main_frame, text="📦 АКТИВНЫЕ ЗАКАЗЫ", 
                                   font=('Arial', 16, 'bold'), bg='#0f3460', fg='white')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.create_order_form(left_frame)
        self.create_orders_list(right_frame)
    
    def create_order_form(self, parent):
        """Форма заказа"""
        # Номер заказа
        tk.Label(parent, text="🆔 Номер заказа:", bg='#0f3460', fg='white', 
                font=('Arial', 12, 'bold')).pack(anchor='w', padx=15, pady=10)
        self.order_number = tk.Entry(parent, font=('Arial', 14), relief='solid', bd=2)
        self.order_number.pack(fill=tk.X, padx=15, pady=5)
        
        # Клиент и телефон
        client_frame = tk.Frame(parent, bg='#0f3460')
        client_frame.pack(fill=tk.X, padx=15, pady=5)
        tk.Label(client_frame, text="👤 Клиент:", bg='#0f3460', fg='white', 
                font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        self.customer_name = tk.Entry(client_frame, font=('Arial', 13), relief='solid', bd=2)
        self.customer_name.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10,10))
        self.customer_phone = tk.Entry(client_frame, font=('Arial', 13), width=15, relief='solid', bd=2)
        self.customer_phone.pack(side=tk.RIGHT)
        
        # Адрес
        tk.Label(parent, text="📍 Адрес доставки:", bg='#0f3460', fg='white', 
                font=('Arial', 12, 'bold')).pack(anchor='w', padx=15, pady=(10,2))
        self.delivery_address = tk.Text(parent, height=2, font=('Arial', 12), relief='solid', bd=2)
        self.delivery_address.pack(fill=tk.X, padx=15, pady=5)
        
        # Пиццы
        tk.Label(parent, text="🍕 Пиццы (кол-во):", bg='#0f3460', fg='#ff6b35', 
                font=('Arial', 12, 'bold')).pack(anchor='w', padx=15, pady=(10,2))
        self.pizzas = tk.Text(parent, height=3, font=('Arial', 11), relief='solid', bd=2)
        self.pizzas.pack(fill=tk.X, padx=15, pady=5)
        self.pizzas.insert(tk.END, "Маргарита x2\nПепперони x1\n4 Сыра x1")
        
        # Напитки
        tk.Label(parent, text="🥤 Напитки:", bg='#0f3460', fg='#ff6b35', 
                font=('Arial', 12, 'bold')).pack(anchor='w', padx=15, pady=(5,2))
        self.drinks = tk.Text(parent, height=2, font=('Arial', 11), relief='solid', bd=2)
        self.drinks.pack(fill=tk.X, padx=15, pady=5)
        self.drinks.insert(tk.END, "Coca-Cola x2\nСок x1")
        
        # Сумма, оплата, статус
        bottom_frame = tk.Frame(parent, bg='#0f3460')
        bottom_frame.pack(fill=tk.X, padx=15, pady=10)
        
        self.total_amount = tk.Entry(bottom_frame, font=('Arial', 16), width=10, relief='solid', bd=3)
        self.total_amount.pack(side=tk.LEFT)
        tk.Label(bottom_frame, text="₽", bg='#0f3460', fg='white', font=('Arial', 20)).pack(side=tk.LEFT, padx=5)
        
        self.payment_method = ttk.Combobox(bottom_frame, values=['Наличные', 'Карта'], state='readonly')
        self.payment_method.set('Наличные')
        self.payment_method.pack(side=tk.LEFT, padx=(20,10))
        
        self.order_status = ttk.Combobox(bottom_frame, values=['Принят', 'Готовится', 'В доставке', 'Доставлен'], 
                                        state='readonly')
        self.order_status.set('Принят')
        self.order_status.pack(side=tk.LEFT, padx=10)
        
        # Кнопки
        btn_frame = tk.Frame(parent, bg='#0f3460')
        btn_frame.pack(fill=tk.X, padx=15, pady=20)
        
        tk.Button(btn_frame, text="✅ ПРИНЯТЬ ЗАКАЗ", command=self.add_order,
                 bg='#00ff88', fg='black', font=('Arial', 14, 'bold'), height=2).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,10))
        tk.Button(btn_frame, text="🗑️ ОЧИСТИТЬ", command=self.clear_form,
                 bg='#ff4757', fg='white', font=('Arial', 14, 'bold'), height=2).pack(side=tk.RIGHT, fill=tk.X)
    
    def create_orders_list(self, parent):
        """Список заказов"""
        # Кнопки управления
        btn_frame = tk.Frame(parent, bg='#0f3460')
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        tk.Button(btn_frame, text="🔄 ОБНОВИТЬ", command=self.load_orders, bg='#3498db', fg='white').pack(side=tk.LEFT)
        tk.Button(btn_frame, text="📊 СТАТИСТИКА", command=self.show_stats, bg='#f39c12', fg='white').pack(side=tk.LEFT, padx=(10,0))
        
        # Таблица
        columns = ('ID', 'Номер', 'Клиент', 'Сумма', 'Статус', 'Оплата')
        self.tree = ttk.Treeview(parent, columns=columns, show='headings', height=25)
        
        self.tree.heading('ID', text='ID')
        self.tree.heading('Номер', text='№')
        self.tree.heading('Клиент', text='Клиент')
        self.tree.heading('Сумма', text='Сумма')
        self.tree.heading('Статус', text='Статус')
        self.tree.heading('Оплата', text='Оплата')
        
        self.tree.column('ID', width=50)
        self.tree.column('Номер', width=80)
        self.tree.column('Клиент', width=200)
        self.tree.column('Сумма', width=100)
        self.tree.column('Статус', width=120)
        self.tree.column('Оплата', width=100)
        
        v_scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=v_scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10,0), pady=10)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
        
        self.tree.bind('<Double-1>', self.edit_status)
    
    def add_order(self):
        """Добавить заказ"""
        try:
            order_data = {
                'order_number': self.order_number.get(),
                'customer_name': self.customer_name.get(),
                'customer_phone': self.customer_phone.get(),
                'delivery_address': self.delivery_address.get(1.0, tk.END).strip(),
                'pizzas': self.pizzas.get(1.0, tk.END).strip(),
                'drinks': self.drinks.get(1.0, tk.END).strip(),
                'total_amount': float(self.total_amount.get() or 0),
                'payment_method': self.payment_method.get(),
                'status': self.order_status.get(),
                'notes': ''
            }
            
            now = datetime.now().strftime('%Y-%m-%d %H:%M')
            
            self.cursor.execute('''
                INSERT INTO pizza_orders (order_number, customer_name, customer_phone, delivery_address,
                                        pizzas, drinks, total_amount, payment_method, status, 
                                        created_date, updated_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (order_data['order_number'], order_data['customer_name'], order_data['customer_phone'],
                  order_data['delivery_address'], order_data['pizzas'], order_data['drinks'],
                  order_data['total_amount'], order_data['payment_method'], order_data['status'],
                  now, now))
            
            self.conn.commit()
            messagebox.showinfo("✅ УСПЕХ", f"Заказ #{order_data['order_number']} принят!")
            self.clear_form()
            self.load_orders()
            
        except ValueError:
            messagebox.showerror("❌ ОШИБКА", "Введите корректную сумму!")
        except sqlite3.IntegrityError:
            messagebox.showerror("❌ ОШИБКА", "Номер заказа уже существует!")
    
    def clear_form(self):
        """Очистить форму"""
        self.order_number.delete(0, tk.END)
        self.customer_name.delete(0, tk.END)
        self.customer_phone.delete(0, tk.END)
        self.delivery_address.delete(1.0, tk.END)
        self.pizzas.delete(1.0, tk.END)
        self.drinks.delete(1.0, tk.END)
        self.total_amount.delete(0, tk.END)
        self.order_status.set('Принят')
        self.payment_method.set('Наличные')
    
    def load_orders(self):
        """Обновить таблицу"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        self.cursor.execute('SELECT id, order_number, customer_name, total_amount, status, payment_method FROM pizza_orders ORDER BY id DESC')
        orders = self.cursor.fetchall()
        
        for order in orders:
            self.tree.insert('', tk.END, values=order)
    
    def edit_status(self, event):
        """Изменить статус (двойной клик)"""
        selected = self.tree.selection()
        if not selected:
            return
        
        item = self.tree.item(selected)
        order_id = item['values'][0]
        
        status_window = tk.Toplevel(self.root)
        status_window.title("Изменить статус")
        status_window.geometry("300x200")
        status_window.configure(bg='#1a1a2e')
        
        tk.Label(status_window, text=f"Заказ #{item['values'][1]}", font=('Arial', 16, 'bold'), 
                bg='#1a1a2e', fg='white').pack(pady=20)
        
        status_var = tk.StringVar()
        combo = ttk.Combobox(status_window, textvariable=status_var, 
                            values=['Принят', 'Готовится', 'В доставке', 'Доставлен'],
                            state='readonly')
        combo.pack(pady=10)
        combo.set(item['values'][4])
        
        def save_status():
            new_status = status_var.get()
            now = datetime.now().strftime('%Y-%m-%d %H:%M')
            self.cursor.execute('UPDATE pizza_orders SET status = ?, updated_date = ? WHERE id = ?', 
                              (new_status, now, order_id))
            self.conn.commit()
            self.load_orders()
            status_window.destroy()
        
        tk.Button(status_window, text="💾 СОХРАНИТЬ", command=save_status,
                 bg='#00ff88', fg='black', font=('Arial', 12, 'bold')).pack(pady=20)
    
    def show_stats(self):
        """Статистика"""
        self.cursor.execute("SELECT status, COUNT(*), SUM(total_amount) FROM pizza_orders GROUP BY status")
        stats = self.cursor.fetchall()
        
        text = "📊 СТАТИСТИКА ТАШИР ПИЦЦА\n\n"
        total = 0
        total_sum = 0
        
        for status, count, amount in stats:
            text += f"{status}: {count} заказов ({amount or 0}₽)\n"
            total += count
            total_sum += amount or 0
        
        text += f"\n🎯 ИТОГО: {total} заказов на {total_sum}₽"
        messagebox.showinfo("Статистика", text)
    
    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = TashirPizzaCourierTracker(root)
    root.mainloop()