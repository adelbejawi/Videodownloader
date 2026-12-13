import os
import threading
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.core.clipboard import Clipboard
from kivy.clock import Clock
from kivy.utils import platform
import yt_dlp
import arabic_reshaper

try:
    from bidi import get_display
except ImportError:
    from bidi.algorithm import get_display


# البحث عن خط عربي موجود في هاتفك
FONTS = [
    "/system/fonts/NotoNaskhArabic-Regular.ttf",
    "/system/fonts/NotoNaskhArabicUI-Regular.ttf",
    "/system/fonts/DroidSansArabic.ttf",
    "/system/fonts/NotoSansArabic-Regular.ttf",
    "/system/fonts/NotoSansArabicUI-Regular.ttf",
]
FONT = None
for f in FONTS:
    if os.path.exists(f):
        FONT = f
        break


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


class MyLogger:
    def debug(self, msg):
        pass

    def info(self, msg):
        pass

    def warning(self, msg):
        pass

    def error(self, msg):
        print("YTDLP ERROR:", msg)


class Downloader(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=20, spacing=10, **kwargs)
        self.filename = ""
        kw = {"font_name": FONT} if FONT else {}

        self.link = TextInput(hint_text=ar("الصق رابط الفيديو هنا"),
                              multiline=False, **kw)
        paste = Button(text=ar("لصق الرابط"), **kw)
        b1 = Button(text=ar("تحميل فيديو"), **kw)
        b2 = Button(text=ar("تحميل صوت"), **kw)
        self.bar = ProgressBar(max=100, value=0)
        self.status = Label(text=ar("جاهز"), **kw)

        paste.bind(on_press=self.paste_link)
        b1.bind(on_press=lambda x: self.start("best"))
        b2.bind(on_press=lambda x: self.start("bestaudio"))

        for w in (self.link, paste, b1, b2, self.bar, self.status):
            self.add_widget(w)

    def paste_link(self, *args):
        self.link.text = Clipboard.paste() or ""

    def set_status(self, text):
        Clock.schedule_once(lambda dt: setattr(self.status, "text", ar(text)))

    def set_progress(self, value):
        Clock.schedule_once(lambda dt: setattr(self.bar, "value", value))

    def hook(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            done = d.get("downloaded_bytes", 0)
            if total:
                self.set_progress(done * 100 / total)
        elif d["status"] == "finished":
            self.filename = os.path.basename(d.get("filename", ""))

    def start(self, fmt):
        url = self.link.text.strip()
        if not url:
            self.set_status("الصق الرابط أولًا")
            return
        self.set_progress(0)
        self.set_status("جارٍ التحميل...")
        threading.Thread(target=self.run, args=(url, fmt), daemon=True).start()

    def run(self, url, fmt):
        opts = {
            "outtmpl": "/storage/emulated/0/Download/%(title)s.%(ext)s",
            "format": fmt,
            "quiet": True,
            "noprogress": True,
            "no_color": True,
            "logger": MyLogger(),
            "progress_hooks": [self.hook],
        }
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            self.set_progress(100)
            self.set_status("تم التحميل ✅")
        except Exception as e:
            print("ERROR:", e)
            self.set_progress(0)
            self.set_status("فشل التحميل، تأكد من الرابط")
            from kivy.utils import platform
class MyApp(App):
    def build(self):
        if platform == "android":
            try:
                from android.permissions import request_permissions, Permission
                request_permissions([
                    Permission.WRITE_EXTERNAL_STORAGE,
                    Permission.READ_EXTERNAL_STORAGE,
                ])
            except Exception as e:
                print("Permission request skipped:", e)
        return Downloader()


MyApp().run()          