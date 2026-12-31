
import random
import time

from pathlib import Path

from PyQt6.QtWidgets import QApplication, QWidget, QPushButton, QFrame, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt, QTimer, QRectF, QUrl
from PyQt6.QtGui import QPainter, QColor, QPixmap, QShortcut, QKeySequence
from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer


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

        # falling animals

        self.cats = []
        self.cat_size = 44

        # load images

        assets = Path(__file__).resolve().parent.parent / "assets"

        #sounds

        self.sounds = {}
        self.sound_output = {}
        self.sound_busy = {}
        self.sound_next = {}

        for sound in ["meow", "dogbark", "Victorysound", "losesfx1", "losesfx2", "losesfx3"]:

            self.sounds[sound] = []
            self.sound_output[sound] = []
            self.sound_busy[sound] = []
            self.sound_next[sound] = 0

            for i in range(4):
                
                audio = QAudioOutput(self)
                audio.setVolume(0.7)

                player = QMediaPlayer(self)
                player.setAudioOutput(audio)
                player.setSource(QUrl.fromLocalFile(str(assets / f"{sound}.mp3")))

                player.playbackStateChanged.connect(
                    lambda state, sound=sound, i=i: self.sound_state_changes(sound, i , state)
                )

                self.sounds[sound].append(player)
                self.sound_output[sound].append(audio)
                self.sound_busy[sound].append(False)
                

        self.player_image = QPixmap(str(assets / "jeffrey.png"))
        self.cat_image = QPixmap(str(assets / "cat.png"))
        self.floor_image = QPixmap(str(assets / "grass.png"))
        self.dog_image = QPixmap(str(assets / "dog.png"))

        # result screen images

        self.victory_image = QPixmap(str(assets / "Victory.png"))
        self.lose_image = QPixmap(str(assets / "Lose.png"))

        self.win_title_image = QPixmap(str(assets / "Win.png"))
        self.lose_title_image = QPixmap(str(assets / "Lose!.png"))

        self.cookie_image = QPixmap(str(assets / "CookieRating.png"))

        # score and controls

        self.score = 0
        self.keys_pressed = set()

        # game statistics

        self.cats_caught = 0
        self.dogs_caught = 0

        self.start_time = time.time()
        self.elapsed_time = 0

        # game state

        self.game_over = False
        self.game_result = None
        self.win_condition = True
        self.paused = False
        self.main_menu = None

        #buttonss

        self.retry_button = QPushButton("retry", self)
        self.retry_button.setGeometry(65, 425, 150, 32)
        self.retry_button.clicked.connect(self.retry_game)
        self.retry_button.hide()

        self.continue_button = QPushButton("continue", self)
        self.continue_button.setGeometry(65, 425, 150, 32)
        self.continue_button.clicked.connect(self.continue_game)
        self.continue_button.hide()

        self.exit_button = QPushButton("exit", self)
        self.exit_button.setGeometry(250, 425, 100, 32)
        self.exit_button.clicked.connect(QApplication.quit)
        self.exit_button.hide()

        #make butons loook gud

        button_style = """

            QPushButton {
                background-color: #8B5E3C;
                color: #FFF0D2;
                border: 3px solid #30251D;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;

            }

            QPushButton:hover {
                color: #ffdd99;
            }
        """

        self.retry_button.setStyleSheet(button_style)
        self.continue_button.setStyleSheet(button_style)
        self.exit_button.setStyleSheet(button_style)

        #pausepanel

        panel_width = 260
        panel_height = 230

        panel_x = (self.width() - panel_width) // 2
        panel_y = (self.height() - panel_height) // 2

        self.pause_panel = QFrame(self)
        self.pause_panel.setObjectName("pause_panel")
        self.pause_panel.setGeometry(
            panel_x, panel_y, panel_width, panel_height
        ) 

        self.pause_panel.setStyleSheet("""
            QFrame#pause_panel {
                background-color: #8B5E3C;
                border: 1px solid black;
            }
        """)

        pause_layout = QVBoxLayout(self.pause_panel)
        pause_layout.setContentsMargins(25, 20, 25, 20)
        pause_layout.setSpacing(12)

        self.pause_title = QLabel("Paused", self.pause_panel)
        self.pause_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        pause_layout.addWidget(self.pause_title)

        self.pause_continue_button = QPushButton("continue")
        self.pause_continue_button.clicked.connect(self.resume_game)
        pause_layout.addWidget(self.pause_continue_button)

        self.return_button = QPushButton("return")
        self.return_button.clicked.connect(self.return_to_menu)
        pause_layout.addWidget(self.return_button)

        self.pause_exit_button = QPushButton("exit")
        self.pause_exit_button.clicked.connect(QApplication.quit)
        pause_layout.addWidget(self.pause_exit_button)

        self.pause_panel.hide()

        #press esc to open pause thingy

        self.pause_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        self.pause_shortcut.setContext(Qt.ShortcutContext.WindowShortcut)
        self.pause_shortcut.activated.connect(self.toggle_pause)

        # update timer

        self.game_timer = QTimer(self)
        self.game_timer.timeout.connect(self.update_game)
        self.game_timer.start(16)

        # object spawn timer

        self.spawn_timer = QTimer(self)
        self.spawn_timer.timeout.connect(self.spawn_cat)
        self.spawn_timer.start(900)

    def toggle_pause(self):

        if self.game_over:
            return

        if self.paused:
            self.resume_game()
        else:
            self.pause_game()

    def pause_game(self):

        if self.game_over:
            return

        self.paused = True

        self.game_timer.stop()
        self.spawn_timer.stop()

        self.pause_panel.show()
        self.pause_panel.raise_()

    def resume_game(self):

        if not self.paused:
            return

        self.paused = False

        self.pause_panel.hide()

        self.setFocus()

        self.game_timer.start(16)
        self.spawn_timer.start(900)

    def return_to_menu(self):

        self.game_timer.stop()
        self.spawn_timer.stop()

        self.pause_panel.hide()
        self.paused = False

        menu = self.main_menu
        self.main_menu = None

        self.hide()

        if menu is not None:
            menu.game = None
            menu.show()

    def sound_state_changes(self, sound, index, state):

        self.sound_busy[sound][index] = state == QMediaPlayer.PlaybackState.PlayingState
   
    def play_sound(self, sound):

        players = self.sounds[sound]

        for i in range(len(players)):

            index = (self.sound_next[sound] + i) % len(players)

            if not self.sound_busy[sound][index]:

                self.sound_busy[sound][index] = True

                player = players[index]
                player.setPosition(0)
                player.play()

                self.sound_next[sound] = (index + 1) % len(players)
                return

    def spawn_cat(self):

        # the big question.. cats or dogs...

        kind = random.choices(["cat", "dog"], weights=[4, 1], k=1)[0]

        x = random.randint(0, self.width() - self.cat_size)
        speed = random.randint(3, 4)

        # rotate

        angle = random.uniform(-10, 10)
        rotation_speed = random.uniform(-0.8, 0.8)

        self.cats.append([x, -self.cat_size, speed, angle, rotation_speed, kind])

    def end_game(self, result):

        self.game_over = True
        self.game_result = result

        if result == "win":
            self.play_sound("Victorysound")
        else:
            lose_sound = random.choice(["losesfx1", "losesfx2", "losesfx3"])
            self.play_sound(lose_sound)

        self.elapsed_time = time.time() - self.start_time

        self.game_timer.stop()
        self.spawn_timer.stop()

        #show butons

        self.retry_button.hide()
        self.continue_button.hide()

        if result == "lose":
            self.retry_button.show()
        else:
            self.continue_button.show()

        self.exit_button.show()

    def retry_game(self):

        self.score = 0
        self.cats = []
        self.player_x = (self.width() - self.player_width) / 2

        self.cats_caught = 0
        self.dogs_caught = 0

        self.start_time = time.time()
        self.elapsed_time = 0

        self.game_over = False
        self.game_result = None
        self.win_condition = True

        self.retry_button.hide()
        self.continue_button.hide()
        self.exit_button.hide()

        self.setFocus()

        self.game_timer.start(16)
        self.spawn_timer.start(900)

        self.update()

    def continue_game(self):

        self.game_over = False
        self.game_result = None
        self.win_condition = False

        self.cats = []

        self.start_time = time.time() - self.elapsed_time

        self.retry_button.hide()
        self.continue_button.hide()
        self.exit_button.hide()

        self.setFocus()

        self.game_timer.start(16)
        self.spawn_timer.start(900)

        self.update()

    def update_game(self):

        if self.game_over:
            return

        #player movement

        if Qt.Key.Key_Left in self.keys_pressed or Qt.Key.Key_A in self.keys_pressed:
            self.player_x -= self.player_speed

        if Qt.Key.Key_Right in self.keys_pressed or Qt.Key.Key_D in self.keys_pressed:
            self.player_x += self.player_speed

        # stay inside

        self.player_x = max(0, min(self.width() - self.player_width, self.player_x))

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

            cat_rect = QRectF(cat[0], cat[1], self.cat_size, self.cat_size)

            if cat_rect.intersects(player_rect):

                #what was caught

                if cat[5] == "cat":
                    self.score += 1
                    self.cats_caught += 1
                    self.play_sound("meow")

                elif cat[5] == "dog":
                    self.score -= 10
                    self.dogs_caught += 1
                    self.play_sound("dogbark")

                # condition to lose

                if self.score < 0:
                    self.end_game("lose")
                    break

                #condition to win

                elif self.score >= 100 and self.win_condition:
                    self.end_game("win")
                    break

            elif cat[1] < self.height():
                remaining_cats.append(cat)

        self.cats = remaining_cats

        self.update()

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

    def keyPressEvent(self, event):
        self.keys_pressed.add(event.key())

    def keyReleaseEvent(self, event):
        self.keys_pressed.discard(event.key())
