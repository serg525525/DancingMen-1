import flet as ft
from crypto_codec import ALPHABET, DancingCrypto, ImageCodec
from ui_graphics import draw_three_pigs, draw_dancing_man

UI_TEXT = {
    "ru": {
        "title": "Three Pigs: Пляшущие человечки: Шифратор",
        "key_label": "Секретный ключ (пароль)",
        "text_label": "Текст (RU/EN, цифры, !?.,@()/+-) или код человечков",
        "btn_encrypt": "Зашифровать",
        "btn_decrypt": "Расшифровать",
        "btn_import": "Импорт (Текст / PNG)",
        "btn_export_png": "Экспорт в PNG",
        "err_empty": "Введите текст и секретный ключ!",
        "err_invalid_chars": "Недопустимые символы в тексте: ",
        "err_decrypt": "Неверный ключ или поврежденный шифр!",
        "err_png_read": "Не удалось распознать человечков на картинке.",
        "err_generic": "Ошибка: ",
        "hint_chars": "Поддерживаются: А–Я, A–Z, 0–9 и символы ! ? . , @ ( ) / + -",
    },
    "en": {
        "title": "Three Pigs: Dancing Men: Cipher Tool",
        "key_label": "Secret Key (Password)",
        "text_label": "Text (RU/EN, digits, !?.,@()/+-) or Dancing Men code",
        "btn_encrypt": "Encrypt",
        "btn_decrypt": "Decrypt",
        "btn_import": "Import (Text / PNG)",
        "btn_export_png": "Export PNG",
        "err_empty": "Please enter text and secret key!",
        "err_invalid_chars": "Unsupported characters found: ",
        "err_decrypt": "Wrong password or corrupted cipher!",
        "err_png_read": "Could not recognize dancing men in the image.",
        "err_generic": "Error: ",
        "hint_chars": "Supported: А–Я, A–Z, 0–9 and symbols ! ? . , @ ( ) / + -",
    },
}


def main(page: ft.Page):
    current_lang = "ru"
    page.title = UI_TEXT[current_lang]["title"]
    page.theme_mode = ft.ThemeMode.SYSTEM
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO

    pigs_logo = draw_three_pigs()
    title_text = ft.Text(UI_TEXT[current_lang]["title"], size=22, weight=ft.FontWeight.BOLD)
    hint_text = ft.Text(UI_TEXT[current_lang]["hint_chars"], size=12, color=ft.Colors.OUTLINE)

    password_input = ft.TextField(
        label=UI_TEXT[current_lang]["key_label"],
        password=True,
        can_reveal_password=True,
        prefix_icon=ft.Icons.KEY,
        expand=True,
    )

    text_input = ft.TextField(
        label=UI_TEXT[current_lang]["text_label"],
        multiline=True,
        min_lines=3,
        max_lines=6,
        expand=True,
    )

    status_text = ft.Text(color=ft.Colors.RED_400)
    men_container = ft.Row(wrap=True, spacing=4, run_spacing=8)

    btn_encrypt = ft.Button(content=UI_TEXT[current_lang]["btn_encrypt"], icon=ft.Icons.LOCK)
    btn_decrypt = ft.OutlinedButton(content=UI_TEXT[current_lang]["btn_decrypt"], icon=ft.Icons.LOCK_OPEN)
    btn_import = ft.TextButton(content=UI_TEXT[current_lang]["btn_import"], icon=ft.Icons.UPLOAD_FILE)
    btn_export_png = ft.TextButton(content=UI_TEXT[current_lang]["btn_export_png"], icon=ft.Icons.IMAGE)

    def switch_language(e):
        nonlocal current_lang
        current_lang = "en" if current_lang == "ru" else "ru"
        lang_btn.content = "EN" if current_lang == "ru" else "RU"
        t = UI_TEXT[current_lang]

        page.title = t["title"]
        title_text.value = t["title"]
        hint_text.value = t["hint_chars"]
        password_input.label = t["key_label"]
        text_input.label = t["text_label"]
        btn_encrypt.content = t["btn_encrypt"]
        btn_decrypt.content = t["btn_decrypt"]
        btn_import.content = t["btn_import"]
        btn_export_png.content = t["btn_export_png"]
        status_text.value = ""
        page.update()

    lang_btn = ft.OutlinedButton(content="EN", icon=ft.Icons.LANGUAGE, on_click=switch_language)

    def render_men(cipher_code: str):
        men_container.controls.clear()
        for i, ch in enumerate(cipher_code):
            if ch in ALPHABET:
                has_flag = (i + 1) % 4 == 0
                men_container.controls.append(draw_dancing_man(ch, has_flag))
        page.update()

    def on_encrypt(e):
        t = UI_TEXT[current_lang]
        status_text.value = ""
        pwd = (password_input.value or "").strip()
        if not pwd or not text_input.value:
            status_text.value = t["err_empty"]
            page.update()
            return
        try:
            encoded = DancingCrypto.encrypt(text_input.value, pwd)
            text_input.value = encoded
            render_men(encoded)
        except ValueError as ve:
            status_text.value = f"{t['err_invalid_chars']}{ve}"
        except Exception as ex:
            status_text.value = f"{t['err_generic']}{ex}"
        page.update()

    def on_decrypt(e):
        t = UI_TEXT[current_lang]
        status_text.value = ""
        pwd = (password_input.value or "").strip()
        if not pwd or not text_input.value:
            status_text.value = t["err_empty"]
            page.update()
            return
        try:
            decoded = DancingCrypto.decrypt(text_input.value, pwd)
            text_input.value = decoded
            men_container.controls.clear()
        except Exception as ex:
            status_text.value = f"{t['err_decrypt']} ({type(ex).__name__}: {ex})"
        page.update()

    btn_encrypt.on_click = on_encrypt
    btn_decrypt.on_click = on_decrypt

    file_picker = ft.FilePicker()
    page.services.append(file_picker)

    async def handle_import(e):
        files = await file_picker.pick_files(
            allowed_extensions=["txt", "dmen", "png", "jpg", "jpeg"],
            with_data=True,
        )
        if not files or not files[0].bytes:
            return
        t = UI_TEXT[current_lang]
        name = files[0].name.lower()
        raw_bytes = files[0].bytes
        status_text.value = ""
        try:
            if name.endswith((".png", ".jpg", ".jpeg")):
                extracted_code = ImageCodec.import_png_bytes(raw_bytes)
                if not extracted_code:
                    status_text.value = t["err_png_read"]
                else:
                    text_input.value = extracted_code
                    render_men(extracted_code)
            else:
                content = raw_bytes.decode("utf-8").strip()
                text_input.value = content
                if all(c in ALPHABET for c in content):
                    render_men(content)
        except Exception as ex:
            status_text.value = f"{t['err_generic']}{ex}"
        page.update()

    async def handle_export_png(e):
        png_bytes = ImageCodec.export_png_bytes(text_input.value)
        if not png_bytes:
            return
        try:
            await file_picker.save_file(
                file_name="dancing_men.png",
                allowed_extensions=["png"],
                src_bytes=png_bytes,
            )
        except Exception as ex:
            status_text.value = f"{UI_TEXT[current_lang]['err_generic']}{ex}"
            page.update()

    btn_import.on_click = handle_import
    btn_export_png.on_click = handle_export_png

    page.add(
        ft.Row(
            [
                ft.Row([pigs_logo, title_text], spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                lang_btn,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            wrap=True,
        ),
        ft.Row([password_input]),
        ft.Row([text_input]),
        hint_text,
        ft.Row([btn_encrypt, btn_decrypt], wrap=True),
        ft.Row([btn_import, btn_export_png], wrap=True),
        status_text,
        ft.Divider(),
        ft.Container(
            content=men_container,
            padding=10,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=8,
        ),
    )


ft.run(main)