import sys
import random

from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtCore import Qt, QTimer, QRectF
from PyQt6.QtGui import QPainter, QColor, QPixmap
from pathlib import Path

class CatchMeow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Its Raining Cats and Dogs!")
        self.setFixedSize(800, 500)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        # player

        self.player_width = 30
        self.player_height = 30
        self.floor_height = 35
        self.player_x = (self.width() - self.player_width) / 2
        self.player_speed = 10

        # meow

        self.cats = []
        self.cat_size = 44

        #load images

        assets = Path(__file__).resolve().parent / "assets"

        self.player_image = QPixmap(str(assets / "jeffrey.png"))
        self.cat_image = QPixmap(str(assets / "cat.png"))
        self.floor_image = QPixmap(str(assets / "grass.png"))
        self.dog_image = QPixmap(str(assets / "dog.png"))
        self.victory_image = QPixmap(str(assets / "Victory.png"))
        self.lose_image = QPixmap(str(assets / "Lose.png"))

        # score n controls

        self.score = 0
        self.keys_pressed = set()

        self.game_over = False
        self.game_result = None

        # upd timer

        self.game_timer = QTimer(self)
        self.game_timer.timeout.connect(self.update_game)
        self.game_timer.start(16)

        # obj spawn timer

        self.spawn_timer = QTimer(self)
        self.spawn_timer.timeout.connect(self.spawn_cat)
        self.spawn_timer.start(900)

    def spawn_cat(self):

        # the big question.. cats or dogs...

        kind = random.choices(
            ["cat", "dog"],
            weights=[4, 1],
            k=1
        )[0]

        x = random.randint(0, self.width() - self.cat_size)
        speed = random.randint(3, 4)

        # rotate

        angle = random.uniform(-10, 10)
        rotation_speed = random.uniform(-0.8, 0.8)

        self.cats.append([
            x, 
            -self.cat_size, 
            speed,
            angle,
            rotation_speed,
            kind
        ])

    def update_game(self):

        if self.game_over:
            return

        #player movement

        if Qt.Key.Key_Left in self.keys_pressed or Qt.Key.Key_A in self.keys_pressed:
            self.player_x -= self.player_speed

        if Qt.Key.Key_Right in self.keys_pressed or Qt.Key.Key_D in self.keys_pressed:
            self.player_x += self.player_speed

        # stay inside

        self.player_x = max(

            0,
            min(self.width() - self.player_width, self.player_x)
        )

        player_rect = QRectF(
            self.player_x,
            self.height() - self.floor_height - self.player_height,
            self.player_width,
            self.player_height
        )

        #make cats fall and catch

        remaining_cats = []

        for cat in self.cats:
            cat[1] += cat[2]
            cat[3] += cat[4]

            cat_rect = QRectF(

                cat[0],
                cat[1],
                self.cat_size,
                self.cat_size
            )

            if cat_rect.intersects(player_rect):

                #what was caught

                if cat[5] == "cat":
                    self.score += 1

                elif cat[5] == "dog":
                    self.score -= 10

                #condition to lose

                if self.score < 0:
                    self.game_over = True
                    self.game_result = "lose"

                    self.game_timer.stop()
                    self.spawn_timer.stop()

                    break

                #condition to win

                elif self.score >= 100:
                    self.game_over = True
                    self.game_result = "win"

                    self.game_timer.stop()
                    self.spawn_timer.stop()

                    break


            elif cat[1] < self.height():
                remaining_cats.append(cat)

        self.cats = remaining_cats

        self.update()


    def paintEvent(self, event):
        painter = QPainter(self)

        # background

        painter.fillRect(self.rect(), QColor("#87CEEB"))

        # score

        painter.setPen(QColor("black"))
        painter.drawText(15, 30, f"Score: {self.score}")

        # pixel art rendering

        painter.setRenderHint(
            QPainter.RenderHint.SmoothPixmapTransform,
            False
        )

        # grass

        floor_y = self.height() - self.floor_height

        tile_width =  self.floor_image.width()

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

        # smooth images

        painter.setRenderHint(
            QPainter.RenderHint.SmoothPixmapTransform,
            True
        )

        # falling cats n dawgs

        for cat in self.cats:

            #select animal

            if cat[5] == "cat":
                image = self.cat_image

            else:
                image = self.dog_image

            painter.save()

            #find centre and move rotation orgin

            center_x = cat[0] + self.cat_size / 2
            center_y = cat[1] + self.cat_size / 2

            painter.translate(center_x, center_y)

            # rotate image and draw

            painter.rotate(cat[3])

            half_size = self.cat_size // 2

            painter.drawPixmap(
                -half_size,
                -half_size,
                self.cat_size,
                self.cat_size,
                image
            )

            painter.restore()

        #victory n lose screens

        if self.game_over:

            if self.game_result == "win":
                result_image = self.victory_image

            else:
                result_image = self.lose_image

            if not result_image.isNull():

                displayed_image = result_image.scaled(
                    self.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )

                x = (self.width() - displayed_image.width()) // 2
                y = (self.height() - displayed_image.height()) // 2

                painter.drawPixmap(
                    x,
                    y,
                    displayed_image
                )

    def keyPressEvent(self, event):
        self.keys_pressed.add(event.key())

    def keyReleaseEvent(self, event):
        self.keys_pressed.discard(event.key())


app = QApplication(sys.argv)

game = CatchMeow()
game.show()

sys.exit(app.exec())
