"""Standard chess evaluation in centipawns. Handle history-based draws in the game loop."""
from functools import lru_cache

import chess

MATE = 100000

# Indexed by piece type in chess modulbe
# Goes from pawn through king. Checkmate is handled separately.
VALUE = (0, 100, 320, 330, 500, 900, 0)


def _static(board: chess.Board) -> int:
    """Score material and position from the side to move's perspective."""
    score = 0
    endgame = not board.queens and board.occupied.bit_count() <= 12
    for square, piece in board.piece_map().items():
        kind = piece.piece_type
        value = VALUE[kind]
        file = chess.square_file(square)
        rank = chess.square_rank(square)
        advance = rank if piece.color == chess.WHITE else 7 - rank
        # Centrality ranges from 0 in a corner to 6 in the center.
        centrality = min(file, 7 - file) + min(rank, 7 - rank)

        if kind == chess.PAWN:
            value += (10 if endgame else 4) * (advance - 1)
            if square in (chess.D4, chess.E4, chess.D5, chess.E5):
                value += 15
        elif kind in (chess.KNIGHT, chess.BISHOP):
            value += 5 * centrality
        elif kind == chess.KING:
            if endgame:
                value += 10 * centrality
            elif advance == 0 and file in (2, 6):
                value += 30  # King on a typical castled square.

        score += value if piece.color == board.turn else -value
    return score


def _search(board, depth, alpha, beta, ply=0):
    """Search exchanges, promotions and check evasions using simplified minimax."""
    if board.is_insufficient_material():
        return 0
    checked = board.is_check()
    if not any(board.legal_moves):
        return -MATE + ply if checked else 0
    if depth == 0:
        return _static(board)

    moves = board.legal_moves
    if checked:
        best = -MATE  # Every legal reply must get out of check.
    else:
        best = _static(board)  # The player can decline an exchange.
        if best >= beta:
            return best
        alpha = max(alpha, best)
        moves = [m for m in moves if m.promotion or board.is_capture(m)]

    for move in moves:
        board.push(move)
        try:
            score = -_search(board, depth - 1, -beta, -alpha, ply + 1)
        finally:
            board.pop()
        best = max(best, score)
        alpha = max(alpha, best)
        if alpha >= beta:
            break
    return best


def evaluateBoard(board: chess.Board, color: chess.Color = chess.WHITE, *, depth: int = 2) -> int:
    """+ favors color. Depth counts half-moves. 
    IMPORTANT: The board is restored."""
    if type(depth) is not int or not 0 <= depth <= 8:
        # To stop easy simple mistakes
        raise ValueError("depth must be an integer from 0 to 8")
    if type(color) is not bool:
        # To stop easy simple mistakes
        raise ValueError("Use chess.WHITE or chess.BLACK")
    score = _search(board, depth, -MATE, MATE)
    return score if board.turn == color else -score


@lru_cache(maxsize=32768, typed=True)
def _cachedScore(fen: str, depth: int) -> int:
    board = chess.Board(fen + " 0 1")
    if not board.is_valid():
        # To stop easy simple mistakes
        raise ValueError("Invalid standard chess position")
    return evaluateBoard(board, depth=depth)


def evaluate(fen: str, color: chess.Color = chess.WHITE, *, depth: int = 2) -> int:
    """Evaluate the four FEN fields for placement, turn, castling and en passant."""
    fields = fen.split()
    if len(fields) != 4:
        raise ValueError("Expected four FEN fields")
    if type(color) is not bool:
        # To stop easy simple mistakes
        raise ValueError("Use chess.WHITE or chess.BLACK")
    score = _cachedScore(" ".join(fields), depth)
    return score if color == chess.WHITE else -score
