import tkinter as tk
import serial
import serial.tools.list_ports


class LedControlApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Управление RGB светодиодами")
        self.root.geometry("600x400")

        # Подключение к Arduino
        self.ser = None
        self.connect_arduino()

        # Создание интерфейса
        self.create_widgets()

    def connect_arduino(self):
        """Поиск и подключение к Arduino"""
        ports = list(serial.tools.list_ports.comports())
        for port in ports:
            if 'Arduino' in port.description or 'USB' in port.device:
                try:
                    self.ser = serial.Serial(port.device, 9600, timeout=1)
                    print(f"Подключено к {port.device}")
                    return
                except:
                    continue
        print("Arduino не найдена")

    def send_command(self, cmd):
        """Отправка команды на Arduino"""
        if self.ser and self.ser.is_open:
            self.ser.write(f"{cmd}\n".encode())
            print(f"Отправлено: {cmd}")

    def create_widgets(self):
        """Создание элементов интерфейса"""
        # Фрейм для кнопок управления всеми светодиодами
        frame_all = tk.LabelFrame(self.root, text="Общее управление", padx=10, pady=10)
        frame_all.pack(padx=10, pady=5, fill="x")

        tk.Button(frame_all, text="Все ВКЛ", command=lambda: self.send_command("all_on"),
                  bg="green", fg="white", width=15).pack(side="left", padx=5)
        tk.Button(frame_all, text="Все ВЫКЛ", command=lambda: self.send_command("all_off"),
                  bg="red", fg="white", width=15).pack(side="left", padx=5)

        # Фрейм для выбора светодиода
        frame_select = tk.LabelFrame(self.root, text="Выбор светодиода", padx=10, pady=10)
        frame_select.pack(padx=10, pady=5, fill="x")

        self.led_var = tk.IntVar(value=0)
        for i in range(8):
            tk.Radiobutton(frame_select, text=f"LED {i}", variable=self.led_var,
                           value=i).pack(side="left", padx=5)

        # Фрейм для управления цветом
        frame_color = tk.LabelFrame(self.root, text="Управление цветом", padx=10, pady=10)
        frame_color.pack(padx=10, pady=5, fill="x")

        # Красный
        frame_red = tk.Frame(frame_color)
        frame_red.pack(fill="x", pady=2)
        tk.Label(frame_red, text="Красный:", width=10).pack(side="left")
        self.red_slider = tk.Scale(frame_red, from_=0, to=255, orient="horizontal", length=200)
        self.red_slider.pack(side="left", padx=5)
        tk.Button(frame_red, text="ВКЛ", command=self.set_red,
                  bg="red", fg="white", width=5).pack(side="left", padx=5)
        tk.Button(frame_red, text="ВЫКЛ", command=lambda: self.set_color("r", 0),
                  bg="gray", fg="white", width=5).pack(side="left", padx=5)

        # Зеленый
        frame_green = tk.Frame(frame_color)
        frame_green.pack(fill="x", pady=2)
        tk.Label(frame_green, text="Зеленый:", width=10).pack(side="left")
        self.green_slider = tk.Scale(frame_green, from_=0, to=255, orient="horizontal", length=200)
        self.green_slider.pack(side="left", padx=5)
        tk.Button(frame_green, text="ВКЛ", command=self.set_green,
                  bg="green", fg="white", width=5).pack(side="left", padx=5)
        tk.Button(frame_green, text="ВЫКЛ", command=lambda: self.set_color("g", 0),
                  bg="gray", fg="white", width=5).pack(side="left", padx=5)

        # Синий
        frame_blue = tk.Frame(frame_color)
        frame_blue.pack(fill="x", pady=2)
        tk.Label(frame_blue, text="Синий:", width=10).pack(side="left")
        self.blue_slider = tk.Scale(frame_blue, from_=0, to=255, orient="horizontal", length=200)
        self.blue_slider.pack(side="left", padx=5)
        tk.Button(frame_blue, text="ВКЛ", command=self.set_blue,
                  bg="blue", fg="white", width=5).pack(side="left", padx=5)
        tk.Button(frame_blue, text="ВЫКЛ", command=lambda: self.set_color("b", 0),
                  bg="gray", fg="white", width=5).pack(side="left", padx=5)

        # Кнопки для всех цветов
        frame_all_colors = tk.Frame(frame_color)
        frame_all_colors.pack(pady=10)

        colors = [
            ("Белый", 255, 255, 255),
            ("Желтый", 255, 255, 0),
            ("Пурпурный", 255, 0, 255),
            ("Голубой", 0, 255, 255),
            ("Оранжевый", 255, 165, 0),
            ("Розовый", 255, 192, 203)
        ]

        for color_name, r, g, b in colors:
            tk.Button(frame_all_colors, text=color_name,
                      command=lambda r=r, g=g, b = b: self.set_rgb(r, g, b),
                      width=12).pack(side="left", padx=2)

        # Управление яркостью
        frame_brightness = tk.LabelFrame(self.root, text="Яркость", padx=10, pady=10)
        frame_brightness.pack(padx=10, pady=5, fill="x")

        self.brightness_slider = tk.Scale(frame_brightness, from_=0, to=255,
                                          orient="horizontal", length=300,
                                          command=self.set_brightness)
        self.brightness_slider.set(50)
        self.brightness_slider.pack()

        # Эффекты
        frame_effects = tk.LabelFrame(self.root, text="Эффекты", padx=10, pady=10)
        frame_effects.pack(padx=10, pady=5, fill="x")

        effects = ["Радуга", "Дыхание", "Бегущий огонь", "Случайные цвета"]

        for effect in effects:
            tk.Button(frame_effects, text=effect, width=15,
                      command=lambda e=effect: self.send_command(f"mode,{e.lower()}")).pack(side="left", padx=5)

    def set_color(self, color, value=None):
        """Установка цвета для выбранного светодиода"""
        led_num = self.led_var.get()
        if value is None:
            if color == "r":
                value = self.red_slider.get()
            elif color == "g":
                value = self.green_slider.get()
            elif color == "b":
                value = self.blue_slider.get()

        self.send_command(f"led,{led_num},{color},{value}")

    def set_red(self):
        self.set_color("r")

    def set_green(self):
        self.set_color("g")

    def set_blue(self):
        self.set_color("b")

    def set_rgb(self, r, g, b):
        """Установка RGB цвета"""
        led_num = self.led_var.get()
        self.send_command(f"led,{led_num},r,{r}")
        self.send_command(f"led,{led_num},g,{g}")
        self.send_command(f"led,{led_num},b,{b}")

    def set_brightness(self, value):
        """Установка яркости"""
        self.send_command(f"bright,{value}")

    def __del__(self):
        """Закрытие соединения при выходе"""
        if self.ser and self.ser.is_open:
            self.ser.close()


if __name__ == "__main__":
    root = tk.Tk()
    app = LedControlApp(root)
    root.mainloop()