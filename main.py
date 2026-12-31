
import sys

from PyQt6.QtWidgets import QApplication

from game.game import CatchMeow


app = QApplication(sys.argv)

game = CatchMeow()
game.show()

sys.exit(app.exec())
