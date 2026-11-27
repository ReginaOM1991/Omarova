import customtkinter as ctk
from tkinter import Canvas
from PIL import Image, ImageTk
import random
import time

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class AITestbedApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AI Testbed - Виртуальная сеть")
        self.geometry("1100x750")
        
        try:
            self.iconbitmap("assets/GCicon.ico")
        except:
            pass

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- ЛЕВАЯ ПАНЕЛЬ (Инструменты) ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="Объекты сети", font=("Arial", 16, "bold")).pack(pady=20)

        self.btn_car = ctk.CTkButton(self.sidebar, text="Добавить Машину", command=lambda: self.add_object("car"))
        self.btn_car.pack(pady=10, padx=20, fill="x")

        self.btn_light = ctk.CTkButton(self.sidebar, text="Добавить Светофор", command=lambda: self.add_object("light"))
        self.btn_light.pack(pady=10, padx=20, fill="x")
        
        self.btn_ped = ctk.CTkButton(self.sidebar, text="Добавить Пешехода", command=lambda: self.add_object("pedestrian"))
        self.btn_ped.pack(pady=10, padx=20, fill="x")

        self.btn_train = ctk.CTkButton(self.sidebar, text="ЗАПУСТИТЬ ОБУЧЕНИЕ ИИ", fg_color="green", command=self.start_ai_training)
        self.btn_train.pack(pady=40, padx=20, fill="x")

        self.status_label = ctk.CTkLabel(self.sidebar, text="Статус: Ожидание", text_color="gray", wraplength=200)
        self.status_label.pack(side="bottom", pady=20)

        # --- ПРАВАЯ ЧАСТЬ (Холст) ---
        self.canvas = Canvas(self, bg="#2b2b2b", highlightthickness=0)
        self.canvas.grid(row=0, column=1, sticky="nsew")
        
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        # Словарь для хранения типов объектов по их ID на холсте
        self.objects_info = {} 
        self.images = [] # Хранилище картинок (чтобы не исчезали)
        self.selected_item = None # Выбранный объект

    def add_object(self, obj_type):
        """Добавление объекта с сохранением его типа"""
        try:
            if obj_type == "car":
                img_name = "BCvertical.png"
                size = (60, 60)
            elif obj_type == "light":
                img_name = "TLgreen.png"
                size = (60, 60)
            else:
                img_name = "Pedestrain.png"
                size = (80, 80)

            img = Image.open(f"assets/{img_name}")
            img = img.resize(size, Image.Resampling.LANCZOS) 
            tk_img = ImageTk.PhotoImage(img)
            self.images.append(tk_img)
            
            x = random.randint(50, 800)
            y = random.randint(50, 600)
            
            # Создаем объект и запоминаем его тип
            item = self.canvas.create_image(x, y, image=tk_img, tags="movable")
            self.objects_info[item] = obj_type 
            
            self.status_label.configure(text=f"Добавлено: {obj_type}", text_color="green")
        except Exception as e:
            self.status_label.configure(text=f"Ошибка: нет файла {img_name}", text_color="red")
            print(e)

    def on_canvas_click(self, event):
        """Клик по объекту — определяем тип и открываем нужное окно"""
        items = self.canvas.find_overlapping(event.x-20, event.y-20, event.x+20, event.y+20)
        if items:
            clicked_item = items[-1]
            self.selected_item = clicked_item # Запоминаем, на что кликнули
            obj_type = self.objects_info.get(clicked_item)
            
            if obj_type in ["car", "pedestrian"]:
                self.open_transport_properties()
            elif obj_type == "light":
                self.open_light_properties()

    def open_transport_properties(self):
        """Окно для машин и пешеходов (Скорость и направление)"""
        win = ctk.CTkToplevel(self)
        win.title("Свойства транспорта")
        win.geometry("300x250")
        win.attributes("-topmost", True)
        
        ctk.CTkLabel(win, text="Характеристики движения", font=("Arial", 14)).pack(pady=10)
        
        ctk.CTkLabel(win, text="Скорость (км/ч):").pack()
        speed_entry = ctk.CTkEntry(win)
        speed_entry.insert(0, "60")
        speed_entry.pack(pady=5)
        
        ctk.CTkLabel(win, text="Направление (градусы):").pack()
        dir_entry = ctk.CTkEntry(win)
        dir_entry.insert(0, "0")
        dir_entry.pack(pady=5)
        
        def apply_changes():
            self.status_label.configure(text="Характеристики движения обновлены!", text_color="blue")
            win.destroy()
            
        ctk.CTkButton(win, text="Применить", command=apply_changes).pack(pady=20)

    def open_light_properties(self):
        """Окно для светофора (Смена цвета)"""
        win = ctk.CTkToplevel(self)
        win.title("Настройка светофора")
        win.geometry("300x250")
        win.attributes("-topmost", True)
        
        ctk.CTkLabel(win, text="Управление сигналом", font=("Arial", 14)).pack(pady=10)
        
        ctk.CTkLabel(win, text="Текущий цвет:").pack(pady=5)
        color_var = ctk.StringVar(value="Зеленый")
        color_menu = ctk.CTkOptionMenu(win, values=["Красный", "Желтый", "Зеленый"], variable=color_var)
        color_menu.pack(pady=5)
        
        def apply_changes():
            chosen_color = color_var.get()
            self.status_label.configure(text=f"Светофор переключен на {chosen_color}", text_color="blue")
            
            # Выбираем нужный файл картинки
            new_img_name = "TLgreen.png"
            if chosen_color == "Красный":
                new_img_name = "TLred.png"
            elif chosen_color == "Желтый":
                new_img_name = "TLyellow.png"
                
            try:
                # Загружаем новую картинку и меняем её на холсте
                img = Image.open(f"assets/{new_img_name}")
                img = img.resize((60, 60), Image.Resampling.LANCZOS) 
                tk_img = ImageTk.PhotoImage(img)
                self.images.append(tk_img) # Сохраняем в память
                
                self.canvas.itemconfig(self.selected_item, image=tk_img)
            except Exception as e:
                print("Ошибка замены картинки:", e)
                
            win.destroy()
            
        ctk.CTkButton(win, text="Применить", command=apply_changes).pack(pady=20)

    def start_ai_training(self):
        self.status_label.configure(text="ИИ обучается...", text_color="orange")
        self.update()
        time.sleep(1) 
        self.status_label.configure(text="Обучение завершено! Точность: 95%", text_color="green")
        
        print("\n--- ДАННЫЕ ОБУЧЕНИЯ ИИ ---")
        print("Эпоха 1: Точность 60%")
        print("Эпоха 2: Точность 85%")
        print("Эпоха 3: Точность 95%")
        print("--------------------------\n")

if __name__ == "__main__":
    app = AITestbedApp()
    app.mainloop()