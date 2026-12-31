
import sys

from PyQt6.QtWidgets import QApplication

from game.screens import MainMenu


app = QApplication(sys.argv)

menu = MainMenu()
menu.show()

sys.exit(app.exec())
