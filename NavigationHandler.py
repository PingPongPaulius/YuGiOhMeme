import cv2
import mss
import time
import numpy as np
import pyautogui as gui


class Navigator:

    def __init__(self, agent):
        self.monitor = {"top": 0, "left": 0, "width": 2048, "height": 1152}
        self.second_monitor_top = 0
        self.second_monitor_left = 0
        self.agent = agent
        self.last_image = None

    def capture_screen(self):
        with mss.mss() as screen:
            monitor = screen.monitors[2]
            self.second_monitor_top = monitor["top"]
            self.second_monitor_left = monitor["left"]
            self.monitor["top"] = self.second_monitor_top
            self.monitor["left"] = self.second_monitor_left
            return screen.grab(self.monitor)

    def show_img(self, img):
        while True:
            cv2.imshow("Screen Capture", img)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cv2.destroyAllWindows()

    def find_gaps(self, img):
        lines = []
        is_prev_line_black = False
        thickness = 0
        for i, y in enumerate(img):
            # Weird number is sum of black
            is_black_line = np.sum(img[y]) == 2325600
            if not is_black_line and is_prev_line_black and thickness > 10:
                lines.append(i)
            if is_black_line:
                thickness += 1
            else:
                thickness = 0
            is_prev_line_black = is_black_line
        return lines

    def handle_gaps(self, x_crop, y_crop, cards_in_a_row, bw_image, card_names, image=None):
        gaps = self.find_gaps(bw_image)
        #color = (0, 0, 255)
        #thickness = 2
        print(gaps)
        prev_card_name = ""
        for y in gaps:
            #start_point = (1400, y+350)
            #end_point = (game.shape[1] - 1, y+350)
            #cv2.line(image, start_point, end_point, color, thickness)
            for card in range(cards_in_a_row):
                gui.moveTo(card*100 + x_crop + self.second_monitor_left + 30, y+y_crop+10+self.second_monitor_top, 0.1)
                gui.leftClick()
                if self.agent is not None:
                    img = np.array(self.capture_screen())[400:500, 380:420]
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    card_count = self.agent.classify(gray)[0]
                    img = np.array(self.capture_screen())[100:200, 35:440]
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    card_name = self.agent.classify(gray)
                    if card_name is None:
                        img = np.array(self.capture_screen())[240:280, 75:225]
                        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                        card_name = self.agent.classify(gray)

                    if card_name in card_names and prev_card_name == card_name:
                        card_names[card_name] += int(card_count)
                    elif card_name not in card_names:
                        card_names[card_name] = int(card_count)

        return card_names

    def step(self, card_names, cards_in_a_row=6):
        game = np.array(self.capture_screen())
        if self.last_image is not None and np.array_equal(game[240:470, 75:225], self.last_image):
            return False
        gray_game = cv2.cvtColor(game, cv2.COLOR_BGR2GRAY)
        _, bw = cv2.threshold(gray_game, 128, 255, cv2.THRESH_BINARY)
        x_crop = 1400
        y_crop = 350
        black_white = bw[y_crop:1085, x_crop:1970]
        card_names = self.handle_gaps(x_crop, y_crop, cards_in_a_row, black_white, card_names, game)
        gui.scroll(-7)
        self.last_image = game[240:470, 75:225]
        return True

    def run(self, x=200):
        time.sleep(4)
        card_names = dict()
        for i in range(x):
            proceed = self.step(card_names)
            if not proceed:
                print('Done')
                break
            time.sleep(1)
        with open("Data/cards.txt", 'a') as file:
            for name, count in card_names.items():
                file.write(f"{name} x{max(count, 3)}" + '\n')

if __name__ == "__main__":
    nav = Navigator(None)
    nav.run(5)
