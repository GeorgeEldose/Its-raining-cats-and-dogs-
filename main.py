import sys
import random

from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtCore import Qt, QTimer, QRectF
from PyQt6.QtGui import QPainter, QColor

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
        self.cat_size = 22

        # score n controls

        self.score = 0
        self.keys_pressed = set()

        # upd timer

        self.game_timer = QTimer(self)
        self.game_timer.timeout.connect(self.update_game)
        self.game_timer.start(16)

        # obj spawn timer

        self.spawn_timer = QTimer(self)
        self.spawn_timer.timeout.connect(self.spawn_cat)
        self.spawn_timer.start(900)

    def spawn_cat(self):
        x = random.randint(0, self.width() - self.cat_size)
        speed = random.randint(3, 4)

        self.cats.append([x, -self.cat_size, speed])

    def update_game(self):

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

            cat_rect = QRectF(

                cat[0],
                cat[1],
                self.cat_size,
                self.cat_size
            )

            if cat_rect.intersects(player_rect):
                self.score += 1

            elif cat[1] < self.height():
                remaining_cats.append(cat)

        self.cats = remaining_cats

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)

        #background

        painter.fillRect(self.rect(), QColor("#87CEEB"))

        #score

        painter.setPen(QColor("black"))
        painter.drawText(15, 30, f"Scoore: {self.score}")

        #grass

        painter.fillRect(
            
            0,
            self.height() - self.floor_height,
            self.width(),
            self.floor_height,
            QColor("#3F9B0B")
        )

        #player

        painter.setBrush(QColor("black"))
        painter.drawRect(
            int(self.player_x),
            self.height() - 45,
            self.player_width,
            self.player_height
        )

        # falling cats

        painter.setBrush(QColor("white"))

        for cat in self.cats:
            painter.drawRect(
                int(cat[0]),
                int(cat[1]),
                self.cat_size,
                self.cat_size
            )

    def keyPressEvent(self, event):
            self.keys_pressed.add(event.key())

    def keyReleaseEvent(self, event):
            self.keys_pressed.discard(event.key())

app = QApplication(sys.argv)

game = CatchMeow()
game.show()

sys.exit(app.exec())
