import json
import threading
import urllib.request
from kivy.app import App
from kivy.clock import Clock
from kivy.properties import BooleanProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput


class WeatherAppRoot(BoxLayout):
    temp_text = StringProperty("Температура: -- °C")
    wind_text = StringProperty("Ветер: -- км/ч")
    status_text = StringProperty("Готово к обновлению")
    loading = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = 16
        self.spacing = 12

        self.add_widget(Label(
            text="Погода (Kivy + Buildozer)",
            font_size="20sp",
            bold=True,
            size_hint_y=None,
            height=42,
        ))

        coords = BoxLayout(size_hint_y=None, height=48, spacing=8)
        self.lat_input = TextInput(text="51.672", hint_text="Широта", multiline=False)
        self.lon_input = TextInput(text="39.184", hint_text="Долгота", multiline=False)
        coords.add_widget(self.lat_input)
        coords.add_widget(self.lon_input)
        self.add_widget(coords)

        self.btn = Button(text="Обновить погоду", size_hint_y=None, height=48)
        self.btn.bind(on_release=lambda *args: self.start_load())
        self.add_widget(self.btn)

        self.lbl_status = Label(text=self.status_text, size_hint_y=None, height=36)
        self.lbl_temp = Label(text=self.temp_text, font_size="22sp", size_hint_y=None, height=44)
        self.lbl_wind = Label(text=self.wind_text, font_size="18sp", size_hint_y=None, height=38)

        self.bind(status_text=lambda _, v: setattr(self.lbl_status, "text", v))
        self.bind(temp_text=lambda _, v: setattr(self.lbl_temp, "text", v))
        self.bind(wind_text=lambda _, v: setattr(self.lbl_wind, "text", v))
        self.bind(loading=lambda _, v: setattr(self.btn, "disabled", v))

        self.add_widget(self.lbl_status)
        self.add_widget(self.lbl_temp)
        self.add_widget(self.lbl_wind)

        Clock.schedule_once(lambda dt: self.start_load(), 0.2)

    def start_load(self):
        if self.loading:
            return
        self.loading = True
        self.status_text = "Загрузка данных..."
        lat = self.lat_input.text.strip()
        lon = self.lon_input.text.strip()
        threading.Thread(target=self._worker, args=(lat, lon), daemon=True).start()

    def _worker(self, lat: str, lon: str):
        url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m"
        )
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            current = data.get("current", {})
            temp = current.get("temperature_2m")
            wind = current.get("wind_speed_10m")
            Clock.schedule_once(lambda dt: self._on_success(temp, wind), 0)
        except Exception as exc:
            err_name = type(exc).__name__
            Clock.schedule_once(lambda dt: self._on_error(err_name), 0)

    def _on_success(self, temp, wind):
        self.temp_text = f"Температура: {temp} °C"
        self.wind_text = f"Ветер: {wind} км/ч"
        self.status_text = "Данные обновлены"
        self.loading = False

    def _on_error(self, err_name: str):
        self.status_text = f"Ошибка: {err_name}"
        self.loading = False


class WeatherBuildozerApp(App):
    def build(self):
        return WeatherAppRoot()


if __name__ == "__main__":
    WeatherBuildozerApp().run()