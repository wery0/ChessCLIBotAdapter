import subprocess
import os
import time
import Logger

engine_path = R'C:\Users\wery0\Desktop\Common\shockfish\stockfish-windows-x86-64.exe'


class EngineAdapter:
    NO_PIECE = '.'

    def __init__(self):
        self.p = subprocess.Popen([engine_path],
                                  stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE,
                                  )

    def __del__(self):
        self.do_command("quit")
        self.p.terminate()
        self.p.kill()

    def do_command(self, command):
        self.p.stdin.write(bytes(command + "\n", 'utf-8'))
        self.p.stdin.flush()

    def set_threads(self, threads):
        self.do_command(F'setoption name Threads value {threads}')

    def set_elo(self, elo):
        if elo > 3190:
            self.do_command(F"setoption name UCI_LimitStrength value false")
        else:
            self.do_command(F"setoption name UCI_LimitStrength value true")
            self.do_command(F"setoption name UCI_Elo value {elo}")

    def set_skill(self, skill):
        self.do_command(F"setoption name Skill Level value {skill}")

    def set_MultiPV(self, MultiPV):
        self.do_command(F"setoption name MultiPV value {MultiPV}")

    def get_position_info(self):
        self.do_command("d")
        lines = []
        for i in range(10 ** 10):
            line = self.p.stdout.readline().decode('ascii')[:-1]
            lines.append(line)
            if i and self.p.stdout.tell() == 0: break
        # print("FINISHED GETTING POSITION")
        return lines

    def show_position(self):
        for line in self.get_position_info():
            print(line)

    def get_fen(self):
        for line in self.get_position_info():
            if line.startswith("Fen:"):
                return line[5:]
        assert 0
        return ''

    def get_fen_as_board(self):
        fen = self.get_fen().split()[0]
        rows = fen.split('/')
        board = [[self.NO_PIECE] * 8 for i in range(8)]
        for row, fen_row in enumerate(rows):
            col = 0
            for c in fen_row:
                if c.isdigit():
                    c = ord(c) - ord('0')
                    while c:
                        board[row][col] = self.NO_PIECE
                        col += 1
                        c -= 1
                else:
                    board[row][col] = c
                    col += 1
        return board

    def get_piece_on_square(self, position):
        row = ord(position[1]) - ord('1')
        col = ord(position[0]) - ord('a')
        assert 0 <= row < 8
        assert 0 <= col < 8
        return self.get_fen_as_board()[7 - row][col]

    def set_position_moves(self, moves):
        command = 'position startpos moves ' + ' '.join(moves)
        self.do_command(command)
        Logger.write('EngineAdapter.py set_position_moves() command', command)

    def set_position_fen(self, fen, moves=[]):
        command = 'position fen ' + fen
        if len(moves):
            command += ' moves ' + ' '.join(moves)
        # print(command)
        self.do_command(command)
        Logger.write('EngineAdapter.py set_position_fen() command', command)

    @staticmethod
    def lol(line):
        tokens = line.split()
        res = {}
        assert tokens[0] == 'info'
        assert tokens[1] == 'depth'
        assert tokens[3] == 'seldepth'
        assert tokens[5] == 'multipv'
        assert tokens[7] == 'score'
        assert tokens[8] == 'cp' or tokens[8] == 'mate'
        assert tokens[10] == 'nodes' or tokens[10] == 'lowerbound' or tokens[10] == 'upperbound'
        add = 1 if tokens[10] != 'nodes' else 0
        assert tokens[10+add] == 'nodes'
        assert tokens[12+add] == 'nps'
        assert tokens[14+add] == 'hashfull'
        assert tokens[16+add] == 'tbhits'
        assert tokens[18+add] == 'time'
        assert tokens[20+add] == 'pv'
        res['depth'] = int(tokens[2])
        res['seldepth'] = int(tokens[4])
        res['multipv'] = int(tokens[6])
        res['score'] = int(tokens[9]) + (10 ** 9 if tokens[8] == 'mate' else 0)
        res['nodes'] = int(tokens[11+add])
        res['nps'] = int(tokens[13+add])
        res['hashfull'] = int(tokens[15+add])
        res['tbhits'] = int(tokens[17+add])
        res['time'] = int(tokens[19+add])
        res['pv'] = tokens[21+add:]
        return res

    def go(self, time_ms=100):
        self.do_command(F'go movetime {time_ms}')
        line = ''
        best_pvs = []
        while not line.startswith('bestmove'):
            line = self.p.stdout.readline().decode('ascii')[:-1]
            Logger.write('EngineAdapter.py', line)
            assert line.startswith("info") or line.startswith('bestmove')
            if not line.startswith("info depth"):
                continue
            if line.find("currmove") != -1:
                continue
            data = self.lol(line)
            mpv = data['multipv'] - 1
            if mpv >= len(best_pvs):
                assert mpv == len(best_pvs)
                best_pvs.append(([], 0))
            if len(data['pv']) > len(best_pvs[mpv][0]):
                best_pvs[mpv] = (data['pv'], data['score'])
        for (best_pv, evaluation) in best_pvs:
            assert len(best_pv) >= 1
            while len(best_pv) < 2: best_pv.append('die')
        return best_pvs

    def eval(self):
        self.do_command('eval')
        line = ''
        while not line.startswith("Final evaluation"):
            line = self.p.stdout.readline().decode('ascii')[:-1]
        return line
