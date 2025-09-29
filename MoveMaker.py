import random

import pyautogui
import time

import Logger


class MoveMaker:

    @staticmethod
    def quadratic_tween(x):
        return x * x

    @staticmethod
    def pow_tween(x):
        return x ** 1.2

    def build_crd(self):
        self.crd = {}
        for i in range(0, 8):
            for j in range(0, 8):
                s = chr((ord('a') + i)) + str(j + 1)
                self.crd[s] = (self.a1_x + int(i * (self.h8_x - self.a1_x) / 7),
                               self.a1_y + int(j * (self.h8_y - self.a1_y) / 7))

    def __init__(self, x1, y1, x2, y2, color):
        self.a1_x = x1
        self.a1_y = y1
        self.h8_x = x2
        self.h8_y = y2
        self.color = color
        self.build_crd()

    def set_color(self, color):
        assert color == 'w' or color == 'b'
        self.color = color

    def move_mouse_to(self, x, y, mouse_speed_range=(4000, 5000)):
        mouse_speed = random.randint(*mouse_speed_range)
        (cx, cy) = pyautogui.position()
        dist = (abs(x - cx) ** 2 + abs(y - cy) ** 2) ** 0.5
        if mouse_speed == 0:
            pyautogui.moveTo(x, y)
        else:
            pyautogui.moveTo(x, y, duration=dist / mouse_speed, tween=self.quadratic_tween)

    def drag_mouse_to(self, x, y, mouse_speed_range=(4000, 5000)):
        mouse_speed = random.randint(*mouse_speed_range)
        (cx, cy) = pyautogui.position()
        dist = (abs(x - cx) ** 2 + abs(y - cy) ** 2) ** 0.5
        if mouse_speed == 0:
            pyautogui.dragTo(x, y)
        else:
            pyautogui.dragTo(x, y, button='left', duration=dist / mouse_speed, tween=self.quadratic_tween)

    @staticmethod
    def check_move(move):
        return (4 <= len(move) <= 5 and
                'a' <= move[0] <= 'h' and '1' <= move[1] <= '8' and
                'a' <= move[2] <= 'h' and '1' <= move[3] <= '8' and
                (len(move) == 4 or move[4] in {'q', 'n', 'r', 'b'}))

    def make_move(self, move, mouse_speed_range=(4000, 5000), slow_mode=0, noise_coordinates=10):
        Logger.write("MoveMaker.py makemove() Move:", move)
        assert self.check_move(move)
        from_x, from_y = self.crd[move[0:2]]
        to_x, to_y = self.crd[move[2:4]]
        if self.color == 'b':
            from_x, from_y = self.crd[chr(ord('a') + ord('h') - ord(move[0])) + str(ord('9') - ord(move[1]))]
            to_x, to_y = self.crd[chr(ord('a') + ord('h') - ord(move[2])) + str(ord('9') - ord(move[3]))]
        from_x += random.randint(-noise_coordinates, noise_coordinates)
        from_y += random.randint(-noise_coordinates, noise_coordinates)
        to_x += random.randint(-noise_coordinates, noise_coordinates)
        to_y += random.randint(-noise_coordinates, noise_coordinates)
        start_pos = pyautogui.position()
        # if random.randint(0, 1):
        #     pyautogui.click()
        if slow_mode:
            self.move_mouse_to(from_x, from_y, mouse_speed_range)
            pyautogui.mouseDown()
            self.move_mouse_to(to_x, to_y, mouse_speed_range)
            pyautogui.mouseUp()
        else:
            self.move_mouse_to(from_x, from_y, mouse_speed_range)
            self.drag_mouse_to(to_x, to_y, mouse_speed_range)
        if len(move) == 5:
            dy = (self.h8_y - self.a1_y) / 7
            ndy = 0 if move[4] == 'q' else 1 if move[4] == 'n' else 2 if move[4] == 'r' else 3
            self.move_mouse_to(to_x, to_y - dy * ndy)
            pyautogui.click()
        # self.move_mouse_to(start_pos[0], start_pos[1], mouse_speed, mouse_speed_dispersion)
        # pyautogui.click()
