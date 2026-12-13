import flet as ft
import flet.canvas as cv
from crypto_codec import ALPHABET, L_ARMS, R_ARMS, LEGS


def draw_three_pigs() -> cv.Canvas:
    """Векторная иллюстрация трёх поросят (Ниф-Ниф, Нуф-Нуф и Наф-Наф)"""
    pink_fill = ft.Paint(color=ft.Colors.PINK_200, style=ft.PaintingStyle.FILL)
    snout_fill = ft.Paint(color=ft.Colors.PINK_300, style=ft.PaintingStyle.FILL)
    outline = ft.Paint(
        color=ft.Colors.PINK_800,
        stroke_width=1.8,
        style=ft.PaintingStyle.STROKE,
    )
    eye_fill = ft.Paint(color=ft.Colors.BLACK, style=ft.PaintingStyle.FILL)
    hat_colors = [ft.Colors.AMBER_400, ft.Colors.LIGHT_GREEN_400, ft.Colors.LIGHT_BLUE_400]

    shapes = []
    centers = [28, 78, 128]

    for idx, cx in enumerate(centers):
        cy = 34
        shapes.append(cv.Path([cv.Path.MoveTo(cx - 14, cy - 8), cv.Path.LineTo(cx - 18, cy - 22), cv.Path.LineTo(cx - 5, cy - 14), cv.Path.Close()], paint=pink_fill))
        shapes.append(cv.Path([cv.Path.MoveTo(cx - 14, cy - 8), cv.Path.LineTo(cx - 18, cy - 22), cv.Path.LineTo(cx - 5, cy - 14), cv.Path.Close()], paint=outline))
        shapes.append(cv.Path([cv.Path.MoveTo(cx + 14, cy - 8), cv.Path.LineTo(cx + 18, cy - 22), cv.Path.LineTo(cx + 5, cy - 14), cv.Path.Close()], paint=pink_fill))
        shapes.append(cv.Path([cv.Path.MoveTo(cx + 14, cy - 8), cv.Path.LineTo(cx + 18, cy - 22), cv.Path.LineTo(cx + 5, cy - 14), cv.Path.Close()], paint=outline))

        shapes.append(cv.Circle(cx, cy, 17, pink_fill))
        shapes.append(cv.Circle(cx, cy, 17, outline))

        hat_paint = ft.Paint(color=hat_colors[idx], style=ft.PaintingStyle.FILL)
        shapes.append(cv.Path([cv.Path.MoveTo(cx - 10, cy - 14), cv.Path.LineTo(cx, cy - 26), cv.Path.LineTo(cx + 10, cy - 14), cv.Path.Close()], paint=hat_paint))
        shapes.append(cv.Path([cv.Path.MoveTo(cx - 10, cy - 14), cv.Path.LineTo(cx, cy - 26), cv.Path.LineTo(cx + 10, cy - 14), cv.Path.Close()], paint=outline))

        shapes.append(cv.Circle(cx - 6, cy - 4, 2, eye_fill))
        shapes.append(cv.Circle(cx + 6, cy - 4, 2, eye_fill))

        shapes.append(cv.Oval(cx - 7, cy + 1, 14, 10, snout_fill))
        shapes.append(cv.Oval(cx - 7, cy + 1, 14, 10, outline))
        shapes.append(cv.Circle(cx - 3, cy + 6, 1.5, eye_fill))
        shapes.append(cv.Circle(cx + 3, cy + 6, 1.5, eye_fill))

    return cv.Canvas(shapes, width=156, height=56)


def draw_dancing_man(char: str, has_flag: bool = False) -> cv.Canvas:
    scale = 2 / 3  # Размер уменьшен на треть (~33x37)

    idx = ALPHABET.index(char) if char in ALPHABET else 0
    left_arm = idx & 3
    right_arm = (idx >> 2) & 3
    legs = (idx >> 4) & 1

    paint = ft.Paint(
        color=ft.Colors.ON_SURFACE,
        stroke_width=2.5 * scale,
        style=ft.PaintingStyle.STROKE,
        stroke_cap=ft.StrokeCap.ROUND,
    )
    head_paint = ft.Paint(color=ft.Colors.ON_SURFACE, style=ft.PaintingStyle.FILL)

    shapes = [
        cv.Circle(25 * scale, 12 * scale, 5 * scale, head_paint),
        cv.Line(25 * scale, 17 * scale, 25 * scale, 34 * scale, paint),
    ]

    lx, ly = L_ARMS[left_arm]
    rx, ry = R_ARMS[right_arm]
    shapes.append(cv.Line(25 * scale, 21 * scale, lx * scale, ly * scale, paint))
    shapes.append(cv.Line(25 * scale, 21 * scale, rx * scale, ry * scale, paint))

    if has_flag:
        shapes.append(cv.Line(rx * scale, ry * scale, (rx + 5) * scale, (ry - 10) * scale, paint))
        shapes.append(cv.Rect((rx + 5) * scale, (ry - 10) * scale, 7 * scale, 5 * scale, paint=head_paint))

    (l1x, l1y), (l2x, l2y) = LEGS[legs]
    shapes.append(cv.Line(25 * scale, 34 * scale, l1x * scale, l1y * scale, paint))
    shapes.append(cv.Line(25 * scale, 34 * scale, l2x * scale, l2y * scale, paint))

    return cv.Canvas(shapes, width=round(50 * scale), height=round(55 * scale))