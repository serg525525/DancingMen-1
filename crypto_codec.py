import base64
import hashlib
import io
import math
import os
from PIL import Image, ImageDraw
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Алфавит Base32 для визуализации (32 позы человечков)
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"

# Разрешенные символы для входного текста: RU, EN, цифры, пробелы и спецсимволы
ALLOWED_CHARS = set(
    "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
    "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "abcdefghijklmnopqrstuvwxyz"
    "0123456789"
    "!?.,@()/+- \n\r\t"
)

# Координаты конечностей для отрисовки и распознавания
L_ARMS = [(13, 10), (11, 21), (13, 32), (17, 13)]
R_ARMS = [(37, 10), (39, 21), (37, 32), (33, 13)]
LEGS = [((17, 48), (33, 48)), ((13, 43), (31, 49))]


class DancingCrypto:
    """Модуль шифрования AES-256 + динамический сдвиг с солью"""

    @staticmethod
    def validate_text(text: str) -> list[str]:
        """Возвращает список недопустимых символов, если они есть"""
        return sorted({ch for ch in text if ch not in ALLOWED_CHARS})

    @staticmethod
    def _derive_key(password: str, salt: bytes) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100_000,
        )
        return kdf.derive(password.encode("utf-8"))

    @staticmethod
    def _dynamic_shift(text: str, password: str, decrypt: bool = False) -> str:
        pwd_hash = hashlib.sha256(password.encode("utf-8")).digest()
        result = []
        n = len(ALPHABET)
        for i, char in enumerate(text):
            if char not in ALPHABET:
                continue
            idx = ALPHABET.index(char)
            shift = (pwd_hash[i % len(pwd_hash)] + i * 7) % n
            new_idx = (idx - shift) % n if decrypt else (idx + shift) % n
            result.append(ALPHABET[new_idx])
        return "".join(result)

    @classmethod
    def encrypt(cls, plaintext: str, password: str) -> str:
        password = password.strip()
        invalid = cls.validate_text(plaintext)
        if invalid:
            raise ValueError("".join(invalid))

        salt = os.urandom(16)
        nonce = os.urandom(12)
        key = cls._derive_key(password, salt)
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)

        raw_payload = salt + nonce + ciphertext
        b32_str = base64.b32encode(raw_payload).decode("ascii").rstrip("=")
        return cls._dynamic_shift(b32_str, password, decrypt=False)

    @classmethod
    def decrypt(cls, encoded_str: str, password: str) -> str:
        password = password.strip()
        clean_str = "".join(c for c in encoded_str.upper() if c in ALPHABET)
        if not clean_str:
            raise ValueError("EMPTY_CIPHER")

        b32_str = cls._dynamic_shift(clean_str, password, decrypt=True)

        pad_len = (8 - len(b32_str) % 8) % 8
        b32_padded = b32_str + ("=" * pad_len)

        raw_payload = base64.b32decode(b32_padded)
        salt = raw_payload[:16]
        nonce = raw_payload[16:28]
        ciphertext = raw_payload[28:]

        key = cls._derive_key(password, salt)
        aesgcm = AESGCM(key)
        return aesgcm.decrypt(nonce, ciphertext, None).decode("utf-8")


class ImageCodec:
    """Генерация и оптическое распознавание пляшущих человечков в PNG (через байты)"""

    CELL_W = 50
    CELL_H = 55
    COLS = 12
    MARGIN = 20

    @classmethod
    def export_png_bytes(cls, code: str) -> bytes:
        clean_code = [c for c in code if c in ALPHABET]
        if not clean_code:
            return b""

        rows = math.ceil(len(clean_code) / cls.COLS)
        img_w = cls.COLS * cls.CELL_W + cls.MARGIN * 2
        img_h = rows * cls.CELL_H + cls.MARGIN * 2

        img = Image.new("RGB", (img_w, img_h), "white")
        draw = ImageDraw.Draw(img)

        # Калибровочные угловые маркеры
        draw.rectangle([5, 5, 12, 12], fill="black")
        draw.rectangle([img_w - 12, img_h - 12, img_w - 5, img_h - 5], fill="black")

        for i, ch in enumerate(clean_code):
            idx = ALPHABET.index(ch)
            row, col = divmod(i, cls.COLS)
            ox = cls.MARGIN + col * cls.CELL_W
            oy = cls.MARGIN + row * cls.CELL_H

            l_arm = idx & 3
            r_arm = (idx >> 2) & 3
            leg = (idx >> 4) & 1
            has_flag = (i + 1) % 4 == 0

            # Голова и тело
            draw.ellipse([ox + 20, oy + 7, ox + 30, oy + 17], fill="black")
            draw.line([ox + 25, oy + 17, ox + 25, oy + 34], fill="black", width=3)

            # Руки
            lx, ly = L_ARMS[l_arm]
            rx, ry = R_ARMS[r_arm]
            draw.line([ox + 25, oy + 21, ox + lx, oy + ly], fill="black", width=3)
            draw.line([ox + 25, oy + 21, ox + rx, oy + ry], fill="black", width=3)

            # Флажок (разделитель блоков)
            if has_flag:
                draw.line([ox + rx, oy + ry, ox + rx + 5, oy + ry - 10], fill="black", width=2)
                draw.rectangle([ox + rx + 5, oy + ry - 10, ox + rx + 12, oy + ry - 5], fill="black")

            # Ноги
            (l1x, l1y), (l2x, l2y) = LEGS[leg]
            draw.line([ox + 25, oy + 34, ox + l1x, oy + l1y], fill="black", width=3)
            draw.line([ox + 25, oy + 34, ox + l2x, oy + l2y], fill="black", width=3)

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    @classmethod
    def import_png_bytes(cls, data: bytes) -> str:
        """Распознает позы человечков из байтов изображения"""
        img = Image.open(io.BytesIO(data)).convert("L")
        w, h = img.size

        target_w = cls.COLS * cls.CELL_W + cls.MARGIN * 2
        scale = target_w / w
        new_h = round(h * scale)
        img = img.resize((target_w, new_h), Image.Resampling.BILINEAR)
        pixels = img.load()

        rows = round((new_h - cls.MARGIN * 2) / cls.CELL_H)
        decoded_chars = []

        def is_dark(px, py):
            x = min(max(0, round(px)), target_w - 1)
            y = min(max(0, round(py)), new_h - 1)
            return pixels[x, y] < 128

        def segment_score(x1, y1, x2, y2):
            hits = 0
            for t in (0.35, 0.50, 0.65, 0.80, 0.90):
                px = x1 + (x2 - x1) * t
                py = y1 + (y2 - y1) * t
                if is_dark(px, py):
                    hits += 1
            return hits

        for r in range(rows):
            for c in range(cls.COLS):
                ox = cls.MARGIN + c * cls.CELL_W
                oy = cls.MARGIN + r * cls.CELL_H

                if not is_dark(ox + 25, oy + 12):
                    return "".join(decoded_chars)

                l_arm = max(
                    range(4),
                    key=lambda i: segment_score(ox + 25, oy + 21, ox + L_ARMS[i][0], oy + L_ARMS[i][1]),
                )
                r_arm = max(
                    range(4),
                    key=lambda i: segment_score(ox + 25, oy + 21, ox + R_ARMS[i][0], oy + R_ARMS[i][1]),
                )

                leg = 1 if segment_score(ox + 25, oy + 34, ox + 13, oy + 43) >= 4 else 0
                char_idx = l_arm | (r_arm << 2) | (leg << 4)
                decoded_chars.append(ALPHABET[char_idx])

        return "".join(decoded_chars)