import random

from PyQt6.QtCore import Qt, QRectF


class AnimalMethods:

    def spawn_cat(self):

        # the big question.. cats or dogs...

        kind = random.choices(["cat", "dog"], weights=[4, 1], k=1)[0]

        x = random.randint(0, self.width() - self.cat_size)
        speed = random.randint(3, 4)

        # rotate

        angle = random.uniform(-10, 10)
        rotation_speed = random.uniform(-0.8, 0.8)

        self.cats.append([x, -self.cat_size, speed, angle, rotation_speed, kind])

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