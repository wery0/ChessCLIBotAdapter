import random
import time

import pyautogui
import os

import PgnGetter as pgngetter
import pgnToFen.pgnToFen as pgntofen
from EngineAdapter import EngineAdapter
from MoveMaker import MoveMaker
import Logger
import pyperclip


class EngineConfig:

    def __init__(self):
        self.cfg = {}
        self.cfg['time_to_think_range'] = (10, 90)
        self.cfg['threads'] = 8
        self.cfg['elo'] = 3200
        self.cfg['skill'] = 20
        self.cfg['MultiPV'] = 1

    def __setitem__(self, key, value):
        self.cfg[key] = value

    def __getitem__(self, key):
        return self.cfg[key]

    def print(self):
        print('\nvvvvvvv EngineConfig vvvvvvv')
        for key, value in self.cfg.items():
            print(F'{key} = {value}')
        print()


class MoveMakerConfig:
    def __init__(self):
        self.cfg = {}
        self.cfg['mouse_speed_range'] = (0, 0)
        self.cfg['move_delay_range'] = (0, 0)
        self.cfg['ld_coordinates'] = (600, 840)
        self.cfg['ru_coordinates'] = (1240, 220)
        self.cfg['do_alt_tab'] = False

    def __setitem__(self, key, value):
        self.cfg[key] = value

    def __getitem__(self, key):
        return self.cfg[key]

    def print(self):
        print('\nvvvvvvv MoveMakerConfig vvvvvvv')
        for key, value in self.cfg.items():
            print(F'{key} = {value}')
        print()


engine = EngineAdapter()
engine_cfg = EngineConfig()
movemaker_cfg = MoveMakerConfig()


def print_cfgs():
    engine_cfg.print()
    movemaker_cfg.print()


def init_engine():
    global engine
    engine = EngineAdapter()
    engine.set_threads(engine_cfg['threads'])
    engine.set_elo(engine_cfg['elo'])
    engine.set_skill(engine_cfg['skill'])
    engine.set_MultiPV(engine_cfg['MultiPV'])


def setup_cmd_window():
    x, y = movemaker_cfg['ld_coordinates']
    W, H = x - 40, 700
    import win32gui
    hwnd = win32gui.GetForegroundWindow()
    win32gui.MoveWindow(hwnd, -7, 0, W, H, True)
    os.system('cls')


def read_color():
    print("Enter color: ", end='')
    col = input().lower()
    if col != 'w' and col != 'b':
        return read_color()
    return col


def url_getter_f6():
    pyautogui.hotkey("alt", "tab")
    time.sleep(0.1)
    pyautogui.press("f6")
    time.sleep(0.05)
    pyautogui.hotkey("ctrl", "c")
    time.sleep(0.05)
    pyautogui.hotkey("alt", "tab")
    return pyperclip.paste()


def read_url_and_color():
    while 1:
        print("Enter url: ", end='\n')
        line = input()
        for var, shortcut in {('time_to_think', 'tts'), ('mouse_speed', 'ms'), ('move_delay', 'md')}:
            if line != shortcut: continue
            print(F"Input {var} range: ", end='')
            var_range = tuple(map(int, input().split()))
            if not var_range[0] <= var_range[1]:
                print("Range should be non-empty, try again")
                continue
            if shortcut == 'tts' and var_range[0] < 1:
                print(F"Bad range for {var}: first value should be > 0")
                continue
            print(F"{var} range:", var_range)
            if shortcut == 'tts':
                engine_cfg[var + '_range'] = var_range
            else:
                movemaker_cfg[var + '_range'] = var_range
        if line == 'alttab':
            print("Enable alt tab? (0 / 1)")
            movemaker_cfg['do_alt_tab'] = int(input())
            print(F"Alt-tabbing is {'enabled' if movemaker_cfg['do_alt_tab'] else 'disabled'}")
            continue
        if line == 'thr':
            print("Input threads: ", end='')
            engine_cfg['threads'] = min(8, int(input()))
            engine.set_threads(engine_cfg['threads'])
            print("Engine threads:", engine_cfg['threads'])
            continue
        if line == 'elo':
            print("Input elo: ", end='')
            engine_cfg['elo'] = min(3200, int(input()))
            engine.set_elo(engine_cfg['elo'])
            print("Engine elo:", engine_cfg['elo'])
            continue
        if line == 'skill':
            print("Input skill level: ", end='')
            engine_cfg['skill'] = min(20, int(input()))
            engine.set_skill(engine_cfg['skill'])
            print("Engine skill level:", engine_cfg['skill'])
            continue
        if line == 'mpv':
            print("Input MultiPV: ", end='')
            engine_cfg['MultiPV'] = min(500, int(input()))
            engine.set_MultiPV(engine_cfg['MultiPV'])
            print("Engine MultiPV:", engine_cfg['MultiPV'])
            continue
        if line == 'crt':
            print("Input coordinates of LD square: ")
            movemaker_cfg['ld_coordinates'] = tuple(map(int, input().split()))
            print("Input coordinates of RU square: ")
            movemaker_cfg['ru_coordinates'] = tuple(map(int, input().split()))
            setup_cmd_window()
            continue
        if line == 'cfg':
            print_cfgs()
            continue
        if line == 'q': exit(0)
        if line == 't':
            line = url_getter_f6()
        else:
            for c in {'w', 'b'}:
                if line == 't' + c:
                    line = url_getter_f6()
                    if 'lichess' in line:
                        print('\nurl:', line)
                        print('col:', c, '\n')
                        return line, c
        if "lichess" not in line:
            continue
        col = read_color()
        print('\nurl:', line)
        print('col:', col, '\n')
        return line, col
    assert 0
    return 0


def crt_show():
    while True:
        print(pyautogui.position())
        time.sleep(1)


def is_long_move(move: str):
    return MoveMaker.check_move(move)


def get_piece_color(piece: str):
    return 'b' if piece.islower() else 'w'


def play_game(url, my_color, move_maker):
    move_maker.set_color(my_color)
    # if my_color != 'w' and my_color != 'b':
    #     my_color = get_my_color()
    my_color_num = 1 if my_color == 'b' else 0 if my_color == 'w' else 2
    assert my_color_num != 2
    opponents_color = 'b' if my_color == 'w' else 'b'
    opponents_color_num = 2 - my_color_num
    prev_eval = 0
    was_mate_on_prev_move = 0
    prev_long_moves = ['no']
    ponder, ponder_response = 'no', 'no'
    moves_made = 0
    while True:
        pgn, long_moves = [], []
        terminate = 0
        was_printed = 0
        iter_move_getting = 0
        ts_before_opponents_move = time.time_ns()
        while True:
            if not was_printed:
                print("\nOpponents move, waiting")
                was_printed = 1
            iter_move_getting += 1
            if iter_move_getting > 1:
                print("\r", end="")
            print(F"Getting pgn {iter_move_getting} ", end="", flush=True)
            pgn_moves, raw, data = pgngetter.get_pgn_moves(url)
            print(F"Got pgn {iter_move_getting}", end="", flush=True)
            Logger.write('AssDestroyer.py', str(raw.encode('utf-8')))

            if pgn_moves == ["END"] or data['Termination'] != 'Unterminated':
                print()
                terminate = 1
                break
            long_moves = pgntofen.PgnToFen().pgnToFen(pgn_moves).getLongMoves()
            if len(pgn_moves) % 2 == my_color_num:  # our turn
                print()
                break
            # time.sleep(0.1)
        if terminate: break
        ts_after_opponents_move = time.time_ns()
        time_opponents_move = (ts_after_opponents_move - ts_before_opponents_move) / 10 ** 9
        print(F"Time opponents move: ~{time_opponents_move}s")
        engine.set_position_moves(long_moves)
        if len(long_moves): print("Opponent played:", long_moves[-1])
        Logger.write('AddDestroyer.py LongMoves:', long_moves)
        do_premove = 0
        if len(long_moves) and long_moves[-1] == ponder and MoveMaker.check_move(ponder_response):
            ponderhit = 1
            print("Ponderhit")
            print("Best move found earlier:", ponder_response)
            pv_eval = prev_eval + (1 if prev_eval < 10 ** 9 else -1) if was_mate_on_prev_move else prev_eval
            move, ponder, ponder_response = ponder_response, 'no', 'no'
        else:
            ponderhit = 0
            tts = random.randint(10, 20) if len(long_moves) < 12 else random.randint(*engine_cfg['time_to_think_range'])
            assert tts > 0
            pvs = engine.go(tts)
            pv, pv_eval = pvs[0]
            move, ponder = pv[0], pv[1]
            ponder_response = pv[2] if len(pv) > 2 else 'no'
            # print("Current fen:", engine.get_fen())
            print("Best found move:", move)
            print("             PV:", ' '.join(pv[:min(4, len(pv))]))
            if is_long_move(ponder_response):
                to = ponder_response[2:4]
                piece = engine.get_piece_on_square(to)
                if piece == engine.NO_PIECE and move[2:4] == to: piece = engine.get_piece_on_square(move[0:2])
                if piece != engine.NO_PIECE and my_color == get_piece_color(piece):
                    do_premove = 1
            # if ponder == 'die':
            #     ponder, ponder_response = 'no', 'no'
        # print("Do premove:", do_premove)
        is_mate = pv_eval > 10 ** 8
        prev_eval = pv_eval
        was_mate_on_prev_move = is_mate
        if is_mate:
            pv_eval -= 10 ** 9
            who_mates = my_color if pv_eval > 0 else opponents_color
            who_mates = 'White' if who_mates == 'w' else 'Black'
            pv_eval = abs(pv_eval)
        print("Eval:", (F'{who_mates} mates in {pv_eval}' if is_mate else pv_eval * (
            -1 if color == 'b' else 1) / 100.0), '\n')
        if not ponderhit:
            time.sleep(random.randint(*movemaker_cfg['move_delay_range']) / 1000)
        else:
            time.sleep(random.randint(*engine_cfg['time_to_think_range']) / random.randint(1500, 2500))
        if long_moves == prev_long_moves:
            print("ALARM! Move was not made!")
        move_maker.make_move(move, movemaker_cfg['mouse_speed_range'], moves_made == 0 or long_moves == prev_long_moves)
        moves_made += 1
        # if do_premove:
        #     move_maker.make_move(ponder_response, movemaker_cfg['mouse_speed_range'])
        prev_long_moves = long_moves
        if movemaker_cfg["do_alt_tab"]: pyautogui.hotkey("alt", "tab")
        # time.sleep(random.randint(100, 300) / 1000)


print("LD corner:", movemaker_cfg["ld_coordinates"])
print("RU corner:", movemaker_cfg["ru_coordinates"], '\n')
move_maker = MoveMaker(movemaker_cfg["ld_coordinates"][0], movemaker_cfg["ld_coordinates"][1],
                       movemaker_cfg["ru_coordinates"][0], movemaker_cfg["ru_coordinates"][1], 'w')
setup_cmd_window()
print_cfgs()
while 1:
    init_engine()
    url, color = read_url_and_color()
    try:
        play_game(url, color, move_maker)
    except KeyboardInterrupt:
        pass

    print('Game finished\n')
