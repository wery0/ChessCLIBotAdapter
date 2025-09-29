import requests
import time
import Logger


def request(url):
    while True:
        try:
            res = requests.get(url, timeout=3)
            return res
        except requests.exceptions.Timeout:
            print("Request timed out, retrying")


def get_data_from_text(t):
    data = {}
    for key in {'Result', 'Termination'}:
        pos = t.find(key)
        assert pos != -1
        p1 = t.find(';', pos)
        p2 = t.find('&', p1)
        value = t[p1 + 1: p2]
        data[key] = value
    assert data['Termination'] in {'Unterminated', 'Normal', 'Abandoned', 'Time forfeit'}
    return data


def get_data_from_url(url):
    return get_data_from_text(request(url).text)


def get_pgn_moves(url):
    raw_response = request(url).text
    t = raw_response
    # Logger.write('PgnGetter.py', 'raw response: ' + str(raw_response.encode('utf-8')) + '\n')
    pos = t.find("*</div></div>")
    if pos == -1:
        return ['END'], raw_response, get_data_from_text(raw_response)
    pnl = t.rfind('\n')
    assert (pnl != -1)
    t = t[pnl + 1: pos]
    # Logger.write('PgnGetter.py', F'raw moves: {t}\n')
    moves = []
    t = t.strip()
    # Logger.write('PgnGetter.py', str(t.split(' ')))
    for i, token in enumerate(t.split(' ')):
        if token == '': assert (i + 1 == len(t.split(' ')))
        if i % 3: moves.append(token)
    # Logger.write('PgnGetter.py', 'moves: ' + str(moves))
    return moves, raw_response, get_data_from_text(raw_response)
