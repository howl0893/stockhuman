"""Logical input only. Standard chess mainlines, including custom starting FEN."""

import chess
import chess.pgn

OPENINGS = {
    "Italian Game": "e4 e5 Nf3 Nc6 Bc4 Bc5 O-O",
    "Ruy López": "e4 e5 Nf3 Nc6 Bb5 a6 Bxc6",
    "Queen’s Gambit": "d4 d5 c4 dxc4",
    "Sicilian Defense": "e4 c5 Nf3 d6 d4 cxd4",
    "King’s Indian Defense": "d4 Nf6 c4 g6 Nc3 Bg7 e4 d6",
}


def line(text, fen=chess.STARTING_FEN):
    board = chess.Board(fen)
    if not board.is_valid():
        raise ValueError("Invalid starting board")
    moves = []
    for san in text.split():
        move = board.parse_san(san)
        if not move:
            raise ValueError("Null move")
        moves.append(move)
        board.push(move)
    return chess.Board(fen), moves


def read(path):
    with path.open(encoding="utf-8-sig") as stream:
        game = chess.pgn.read_game(stream)
    if (
        not game
        or game.errors
        or type(game.board()) is not chess.Board
        or game.board().chess960
    ):
        raise ValueError("Expected one valid standard chess game")
    return (game.board(), list(game.mainline_moves()))
