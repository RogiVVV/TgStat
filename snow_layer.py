import asyncio
import math
import random

import flet as ft
import flet.canvas as cv


@ft.control(isolated=True)
class _SnowCanvas(cv.Canvas):
    """Рисует снег на фоне стартового экрана."""

    def init(self) -> None:
        self._size = (0.0, 0.0)
        self._task = None
        self.on_resize = self._resize
        self._flakes = []

        for _ in range(50):
            radius = random.uniform(1.0, 2.5)
            color = ft.Colors.with_opacity(random.uniform(0.2, 0.7), ft.Colors.WHITE)
            circle = cv.Circle(0, 0, radius, paint=ft.Paint(color=color))
            self.shapes.append(circle)
            self._flakes.append((
                circle,
                random.random(),             # Доля ширины холста
                random.random(),             # Доля высоты холста
                random.uniform(20, 50),      # Скорость падения в пикселях в секунду
                random.uniform(0, math.tau), # Фаза покачивания
            ))

    async def _resize(self, event: cv.CanvasResizeEvent) -> None:
        """Использует фактические размеры холста после изменения вёрстки."""
        self._size = (event.width, event.height)

    def did_mount(self) -> None:
        """Запускает анимацию после добавления холста на страницу."""
        self._task = self.page.run_task(self._animate)

    def will_unmount(self) -> None:
        """Останавливает анимацию при уходе со стартового экрана."""
        if self._task is not None:
            self._task.cancel()
            self._task = None

    async def _animate(self) -> None:
        """Перемещает снежинки и возвращает их наверх за нижней границей."""
        loop = asyncio.get_running_loop()
        start = loop.time()

        while True:
            width, height = self._size
            if width > 0 and height > 0:
                elapsed = loop.time() - start
                for circle, x, y, speed, phase in self._flakes:
                    span = height + 2 * circle.radius
                    circle.x = x * width + 10 * math.sin(elapsed * 0.8 + phase)
                    circle.y = (y * span + speed * elapsed) % span - circle.radius
                self.update()

            await asyncio.sleep(1 / 30)


def make_snow_layer() -> ft.Container:
    """
    Создаёт фоновый слой снега для ft.Stack.
    :return: слой, занимающий всю область стека и пропускающий нажатия
    """
    return ft.Container(
        left=0,
        top=0,
        right=0,
        bottom=0,
        ignore_interactions=True,
        content=_SnowCanvas(expand=True),
    )
