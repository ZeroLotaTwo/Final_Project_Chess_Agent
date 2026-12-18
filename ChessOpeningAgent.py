import csv
import io
import random
from pathlib import Path

import chess
import chess.pgn


FILES = ("a.tsv", "b.tsv", "c.tsv", "d.tsv", "e.tsv")
class OpeningAgent:
    """Choose moves from a local opening repertoire"""

    def __init__(
        self,
        maxMoves: int = 10,
        bookDir: str | Path | None = None,
    ):
        if maxMoves < 1:
            raise ValueError("maxMoves must be at least S1")

        self.maxMoves = maxMoves
        self.bookDir = (
            Path(bookDir)
            if bookDir is not None
            else Path(__file__).resolve().parent / "opening_book_data"
        )
        self.book: dict[str, dict[chess.Move, int]] = {}
        self._loadBook()

    def _positionKey(self, board: chess.Board) -> str:
        return " ".join(board.fen().split()[:4])

    def _loadBook(self) -> None:
        missingFiles = [
            filename for filename in FILES
            if not (self.bookDir / filename).is_file()
        ]
        if missingFiles:
            raise FileNotFoundError(
                f"Opening data missing from {self.bookDir}. "
                "Download it with: git clone --depth 1 "
                "https://github.com/lichess-org/chess-openings.git "
                f"{self.bookDir}"
            )

        for filename in FILES:
            path = self.bookDir / filename
            with path.open(encoding="utf-8", newline="") as file:
                reader = csv.DictReader(file, delimiter="\t")
                if not reader.fieldnames or "pgn" not in reader.fieldnames:
                    raise ValueError(f"{path} does not contain a pgn column")

                for lineNumber, row in enumerate(reader, start=2):
                    pgn = row.get("pgn", "")
                    if not pgn:
                        continue

                    game = chess.pgn.read_game(io.StringIO(pgn))
                    if game is None or game.errors:
                        errors = game.errors if game is not None else []
                        detail = errors[0] if errors else "empty PGN"
                        raise ValueError(
                            f"Invalid PGN in {path}:{lineNumber}: {detail}"
                        )

                    board = game.board()
                    for move in game.mainline_moves():
                        key = self._positionKey(board)
                        moves = self.book.setdefault(key, {})
                        moves[move] = moves.get(move, 0) + 1
                        board.push(move)

    def getMove(self, board: chess.Board) -> chess.Move | None:
        if board.fullmove_number > self.maxMoves or board.is_game_over():
            return None

        bookMoves = self.book.get(self._positionKey(board), {})
        legalMoves = [
            (move, weight)
            for move, weight in bookMoves.items()
            if move in board.legal_moves
        ]
        if not legalMoves:
            return None

        moves, weights = zip(*legalMoves)
        return random.choices(moves, weights=weights, k=1)[0]
