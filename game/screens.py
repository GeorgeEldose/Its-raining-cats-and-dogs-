from pathlib import Path

from PyQt6.QtWidgets import QApplication, QWidget, QPushButton
from PyQt6.QtGui import QPainter, QPixmap

from game.game import CatchMeow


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

        self.hide()

        self.game = CatchMeow()
        self.game.main_menu = self
        self.game.show()

    def paintEvent(self, event):

        painter = QPainter(self)

        #bakground image

        painter.drawPixmap(self.rect(), self.menu_image)