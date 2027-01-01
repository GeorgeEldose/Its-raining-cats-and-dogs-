from pathlib import Path

from PyQt6.QtWidgets import QApplication, QWidget, QPushButton
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QPixmap, QColor


class GameScreenMethods:

    def draw_result_screen(self, painter):

        # victory n lose screens

        if self.game_result == "win":
            title_image = self.win_title_image
            grandma_image = self.victory_image
            cookie_count = 5

        else:
            title_image = self.lose_title_image
            grandma_image = self.lose_image
            cookie_count = 0

        # entire result thingy panel

        panel_x = 30
        panel_y = 35
        panel_width = 740
        panel_height = 430

        painter.setPen(QColor("#30251D"))
        painter.setBrush(QColor("#FFF0D2"))
        painter.drawRect(panel_x, panel_y, panel_width, panel_height)

        left_x = 65

        #title

        displayed_title = title_image.scaled(
            350, 110,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation
        )

        painter.drawPixmap(left_x, 65, displayed_title)

        #stats heading

        painter.setPen(QColor("#30251D"))
        painter.drawText(left_x, 190, "ur stats")

        # elasped time

        total_seconds = int(self.elapsed_time)
        minutes = total_seconds // 60
        seconds = total_seconds % 60

        formatted_time = f"{minutes:02}:{seconds:02}"

        # stats

        painter.drawText(left_x, 230, f"Cats caught: {self.cats_caught}")
        painter.drawText(left_x, 265, f"Time taken: {formatted_time}")
        painter.drawText(left_x, 300, f"Dogs caught: {self.dogs_caught}")

        # cookie rating

        painter.drawText(left_x, 350, "rating")

        # cokie slots

        cookie_size = 42
        cookie_gap = 9
        cookie_y = 375

        displayed_cookie = self.cookie_image.scaled(
            cookie_size, cookie_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation
        )

        for i in range(5):

            cookie_x = left_x + i * (cookie_size + cookie_gap)

            if i < cookie_count:
                painter.setOpacity(1.0)
            else:
                painter.setOpacity(0.22)

            painter.drawPixmap(cookie_x, cookie_y, displayed_cookie)

            painter.setOpacity(1.0)

        # lets frame grandma

        frame_x = 485
        frame_y = 85
        frame_width = 245
        frame_height = 335

        # frame background

        painter.setPen(QColor("#30251D"))
        painter.setBrush(QColor("#FFFFFF"))

        painter.drawRect(
            frame_x,
            frame_y,
            frame_width,
            frame_height
        )

        # old lady inside the frame

        displayed_grandma = grandma_image.scaled(
            frame_width - 16,
            frame_height - 16,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation
        )

        # find centre and move image

        image_x = frame_x + (frame_width - displayed_grandma.width()) // 2
        image_y = frame_y + (frame_height - displayed_grandma.height()) // 2

        painter.drawPixmap(image_x, image_y, displayed_grandma)

        # outline for frame

        painter.setPen(QColor("#30251D"))
        painter.setBrush(Qt.BrushStyle.NoBrush)

        painter.drawRect(frame_x, frame_y, frame_width, frame_height)

    def paintEvent(self, event):

        painter = QPainter(self)

        # background

        painter.fillRect(self.rect(), QColor("#87CEEB"))

        # scoreee

        painter.setPen(QColor("black"))
        painter.drawText(15, 30, f"Score: {self.score}")

        # pixel art renderin

        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)

        # grass (not familiar with)

        floor_y = self.height() - self.floor_height
        tile_width = self.floor_image.width()

        for x in range(0, self.width(), tile_width):

            painter.drawPixmap(
                x,
                floor_y,
                tile_width,
                self.floor_height,
                self.floor_image
            )

        # player

        painter.drawPixmap(
            int(self.player_x),
            self.height() - self.floor_height - self.player_height,
            self.player_width,
            self.player_height,
            self.player_image
        )

        # falling cats n dawgs

        for cat in self.cats:

            # select cat or dawg

            if cat[5] == "cat":
                image = self.cat_image
            else:
                image = self.dog_image

            painter.save()

            # find centre and move rotation orgin

            center_x = cat[0] + self.cat_size / 2
            center_y = cat[1] + self.cat_size / 2

            painter.translate(center_x, center_y)

            # rotating image and drawww

            painter.rotate(cat[3])

            half_size = self.cat_size // 2

            painter.drawPixmap(-half_size, -half_size, self.cat_size, self.cat_size, image)

            painter.restore()

        # results

        if self.game_over:

            # keepping the pixel art sharp :)

            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)

            self.draw_result_screen(painter)


class MainMenu(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Its Raining Cats and Dogs!")
        self.setFixedSize(800, 500)

        #load maimenu image

        assets = Path(__file__).resolve().parent.parent / "assets"

        self.menu_image = QPixmap(str(assets / "mainmenu.png"))

        #buttons

        button_width = 190
        button_height = 48
        button_gap = 16

        button_x = (self.width() - button_width) // 2
        button_y = (self.height() - (button_height * 2 + button_gap)) // 2

        self.play_button = QPushButton("PLAY", self)
        self.play_button.setGeometry(
            button_x, button_y, button_width, button_height
        )
        self.play_button.clicked.connect(self.start_game)

        self.exit_button = QPushButton("EXIT", self)
        self.exit_button.setGeometry(
            button_x, button_y + button_height + button_gap,
            button_width, button_height
        )
        self.exit_button.clicked.connect(QApplication.quit)

    def start_game(self):

        from game.game import CatchMeow

        self.hide()

        self.game = CatchMeow()
        self.game.main_menu = self
        self.game.show()

    def paintEvent(self, event):

        painter = QPainter(self)

        #bakground image

        painter.drawPixmap(self.rect(), self.menu_image)