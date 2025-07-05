import sys
import cv2
import os
import numpy as np
from PyQt6.QtWidgets import *
from PyQt6.QtGui import QImage, QPixmap, QCursor
from PyQt6.QtCore import pyqtSignal, Qt


class ImageEditorApp(QWidget):
    """Основной класс приложения для редактирования изображений.

    Атрибуты:
    image: Текущее редактируемое изображение
    original_image: Исходное загруженное изображение для сброса
    points: Сохраняет точки для рисования прямоугольника
    drawing_mode: Флаг для режима рисования прямоугольника
    """
    def __init__(self):
        super().__init__()
        self.image = None
        self.channel_selected = False
        self.init_ui()
        self.points = []
        self.drawing_mode = False

    def init_ui(self):
        self.setWindowTitle("Редактор изображений")
        self.setMinimumSize(400, 600)

        # Основные элементы интерфейса
        self.label = QLabel("Изображение не загружено")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("border: 1px solid black;")

        # Кнопка загрузки изображения
        btn_load = QPushButton("Загрузить изображение")
        btn_load.clicked.connect(self.load_image)

        # Кнопка сохранения изображения
        btn_save = QPushButton("Сохранить изображение")
        btn_save.clicked.connect(self.save_image)

        # Кнопка для фото с камеры
        btn_camera = QPushButton("Сделать фото с камеры \n(чтобы сделать фото нужно нажать на пробел)")
        btn_camera.clicked.connect(self.capture_from_camera)

        # Кнопка изменения размера изображения
        btn_resize = QPushButton("Изменить размер")
        btn_resize.clicked.connect(self.resize_image)

        # Кнопка создания границ
        btn_border = QPushButton("Добавить границу")
        btn_border.clicked.connect(self.add_border)

        # Кнопка создания прямоугольника
        btn_draw = QPushButton("Нарисовать прямоугольник")
        btn_draw.clicked.connect(self.draw_rectangle_from_points)

        # Кнопка сброса изменений
        btn_reset = QPushButton("Сбросить до исходого")
        btn_reset.clicked.connect(self.reset_image)

        # Кнопки цветовых каналов
        channels_layout = QHBoxLayout()
        btn_r = QPushButton("Красный канал")
        btn_r.clicked.connect(lambda: self.show_color_channel('r'))
        btn_g = QPushButton("Зелёный канал")
        btn_g.clicked.connect(lambda: self.show_color_channel('g'))
        btn_b = QPushButton("Синий канал")
        btn_b.clicked.connect(lambda: self.show_color_channel('b'))

        channels_layout.addWidget(btn_r)
        channels_layout.addWidget(btn_g)
        channels_layout.addWidget(btn_b)

        # Основной layout
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(btn_load)
        layout.addWidget(btn_save)
        layout.addWidget(btn_camera)
        layout.addWidget(btn_resize)
        layout.addWidget(btn_border)
        layout.addWidget(btn_draw)
        layout.addLayout(channels_layout)
        layout.addWidget(btn_reset)
        layout.addWidget(QPushButton("Выход", clicked=self.close))

        self.setLayout(layout)

    def update_display(self):
        """Обновляет отображение изображения"""
        if self.image is not None:
            # Конвертируем OpenCV изображение в QPixmap
            rgb_image = cv2.cvtColor(self.image, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_image.shape
            bytes_per_line = 3 * w
            qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
            pixmap = QPixmap.fromImage(qt_image)

            # Масштабируем с сохранением пропорций
            self.label.setPixmap(pixmap.scaled(
                self.label.width(), self.label.height(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        else:
            self.label.setText("Изображение не загружено")

    def load_image(self):
        """Загружает изображение из файла"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите изображение", "",
            "Изображения (*.jpg *.jpeg *.png)"
        )
        if self.drawing_mode:
            self.drawing_mode = False
            QMessageBox.information(self, "Режим рисования",
                                    "Режиим рисования отключен, тк не был использован")
        if file_path:
            try:
                # Чтение изображения с поддержкой кириллицы, простой imread с кириллицей не читал
                self.image = cv2.imdecode(np.fromfile(file_path, dtype=np.uint8), cv2.IMREAD_COLOR)
                if self.image is not None:
                    # Сохраняем копию оригинала для сброса
                    self.original_image = self.image.copy()
                    self.update_display()
                else:
                    QMessageBox.critical(self, "Ошибка", "Не удалось загрузить изображение")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при загрузке: {str(e)}")

    def save_image(self):
        """Сохраняет изображение в файл"""
        if self.image is None:
            QMessageBox.warning(self, "Предупреждение", "Нет изображения для сохранения")
            return
        if self.drawing_mode:
            self.drawing_mode = False
            QMessageBox.information(self, "Режим рисования",
                                    "Режим рисования отключен, так как не был использован")

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить изображение", "",
            "JPEG (*.jpg *.jpeg);;PNG (*.png)"
        )
        if file_path:
            try:
                # Добавляем расширение, если его нет
                base, ext = os.path.splitext(file_path)
                if not ext:
                    file_path += ".jpg"  # По умолчанию сохраняем как JPG

                # Сохраняем с поддержкой кириллицы
                is_success, buffer = cv2.imencode(os.path.splitext(file_path)[1], self.image)
                if is_success:
                    with open(file_path, 'wb') as f:
                        f.write(buffer)
                    QMessageBox.information(self, "Успех", f"Изображение успешно сохранено:\n{file_path}")
                else:
                    QMessageBox.critical(self, "Ошибка", "Не удалось закодировать изображение")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при сохранении: {str(e)}")

    def capture_from_camera(self):
        """Захватывает изображение с камеры"""
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            QMessageBox.critical(self, "Ошибка", "Не удалось открыть камеру")
            return
        if self.drawing_mode:
            self.drawing_mode = False
            QMessageBox.information(self, "Режим рисования",
                                    "Режиим рисования отключен, тк не был использован")
        QMessageBox.information(self, "камера",
                                "Нажмите на пробел для снимка, или на ESC чтобы выйти")

        while True:

            ret, frame = cap.read()
            if not ret:
                QMessageBox.critical(self, "Ошибка", "Не удалось получить кадр с камеры")
                break

            cv2.imshow('Press SPACE to make a photo, or ESC to cancel', frame)
            key = cv2.waitKey(1)
            key_space = 32  # Пробел
            if key == key_space:
                self.image = frame
                self.original_image = self.image.copy()
                cv2.destroyAllWindows()
                self.update_display()
                break
            elif key == 27:  # ESC
                cv2.destroyAllWindows()
                break

        cap.release()

    def show_color_channel(self, channel):
        """Отображает выбранный цветовой канал"""
        if self.image is None:
            QMessageBox.warning(self, "Предупреждение", "Сначала загрузите изображение")
            return
        if self.drawing_mode:
            self.drawing_mode = False
            QMessageBox.information(self, "Режим рисования",
                                    "Режиим рисования отключен, тк не был использован")
        if hasattr(self, 'channel_selected') and self.channel_selected:
            # Если канал уже выбран, возвращаемся к оригинальному изображению
            self.image = self.original_image.copy()

        try:
            b, g, r = cv2.split(self.image)

            if channel == 'r':
                channel_image = cv2.merge([np.zeros_like(b), np.zeros_like(g), r])
            elif channel == 'g':
                channel_image = cv2.merge([np.zeros_like(b), g, np.zeros_like(r)])
            elif channel == 'b':
                channel_image = cv2.merge([b, np.zeros_like(g), np.zeros_like(r)])
            else:
                return

            self.image = channel_image
            self.channel_selected =True
            self.update_display()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка обработки канала: {str(e)}")

    def reset_image(self):
        """Сбрасывает изображение к оригиналу"""
        if hasattr(self, 'original_image'):
            self.image = self.original_image.copy()
            self.update_display()
        else:
            QMessageBox.warning(self, "Предупреждение", "Нет оригинального изображения для сброса")

    def resize_image(self):
        """Изменяет размер изображения"""
        if self.image is None:
            QMessageBox.warning(self, "Предупреждение", "Сначала загрузите изображение")
            return
        if self.drawing_mode:
            self.drawing_mode = False
            QMessageBox.information(self, "Режим рисования",
                                    "Режиим рисования отключен, тк не был использован")

        height, width = self.image.shape[:2]

        new_width, ok1 = QInputDialog.getInt(
            self, "Изменение размера", "Введите новую ширину:", width, 1, 10000
        )

        if not ok1:
            return

        new_height, ok2 = QInputDialog.getInt(
            self, "Изменение размера", "Введите новую высоту:", height, 1, 10000
        )

        if ok1 and ok2:
            try:
                self.image = cv2.resize(self.image, (new_width, new_height))
                self.update_display()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка изменения размера: {str(e)}")

    def add_border(self):
        """Добавляет граници изображению"""
        if self.image is None:
            QMessageBox.warning(self, "Предупреждение", "Сначала загрузите изображение")
            return
        if self.drawing_mode:
            self.drawing_mode = False
            QMessageBox.information(self, "Режим рисования",
                                    "Режиим рисования отключен, тк не был использован")

        border_size, ok = QInputDialog.getInt(
            self, "Добавить границу", "Толщина границы (пиксели):", 10, 0, 100
        )

        if ok:
            try:
                self.image = cv2.copyMakeBorder(
                    self.image,
                    border_size, border_size, border_size, border_size,
                    cv2.BORDER_CONSTANT,
                    value=[0, 0, 0]  # Черный цвет
                )
                self.update_display()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка добавления границы: {str(e)}")

    cursor_point = pyqtSignal(int, int)

    def mousePressEvent(self, event):
        """Отслеживает клики по картинке"""
        if not self.drawing_mode:
            return

        if not self.label.pixmap():
            return

        # Получаем позицию клика относительно QLabel (внутри)
        pos = event.pos()
        x = pos.x() - self.label.x()
        y = pos.y() - self.label.y()

        # Получаем размеры pixmap и QLabel
        pixmap = self.label.pixmap()
        pixmap_width = pixmap.width()
        pixmap_height = pixmap.height()
        label_width = self.label.width()
        label_height = self.label.height()

        # Рассчитываем смещение из-за выравнивания (KeepAspectRatio)
        x_offset = (label_width - pixmap_width) // 2
        y_offset = (label_height - pixmap_height) // 2

        # Проверяем, что клик был внутри изображения (а не в пустых областях QLabel)
        if (x >= x_offset and x < x_offset + pixmap_width and
                y >= y_offset and y < y_offset + pixmap_height):

            # Нормализуем координаты относительно изображения
            img_x = int((x - x_offset) * (self.image.shape[1] / pixmap_width))
            img_y = int((y - y_offset) * (self.image.shape[0] / pixmap_height))

            self.points.append((img_x, img_y))
            print(f"Точка добавлена: ({img_x}, {img_y})")

            if len(self.points) == 2:
                self.draw_rectangle()
                self.drawing_mode = False

    def draw_rectangle(self):
        """Рисует прямоугольник по 2 точкам, которые отмечает пользователь"""
        xs = [p[0] for p in self.points]
        ys = [p[1] for p in self.points]
        min_x = min(xs)
        max_x = max(xs)
        min_y = min(ys)
        max_y = max(ys)

        img_copy = self.image.copy()
        cv2.rectangle(img_copy, (min_x, min_y), (max_x, max_y), (255, 0, 0), 2)
        self.image = img_copy
        self.update_display()

        self.points.clear()
        QMessageBox.information(self, "Готово", "Прямоугольник успешно нарисован!")

    def draw_rectangle_from_points(self):
        """Обраюотчик режима рисовния"""
        if self.image is None:
            QMessageBox.warning(self, "Предупреждение", "Сначала загрузите изображение")
            return

        self.points.clear()
        self.drawing_mode = True  # Включаем режим рисования
        QMessageBox.information(self, "Режим рисования",
                                "Кликните 2 точки на изображении, чтобы нарисовать прямоугольник.")

    def resizeEvent(self, event):
        """Обработчик изменения размера окна"""
        super().resizeEvent(event)
        self.update_display()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    editor = ImageEditorApp()
    editor.show()
    sys.exit(app.exec())