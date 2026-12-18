import chess
import chess.syzygy


class EndgameAgent:

    def __init__(self, tablebasePath: str, maxPieces: int = 7):
        if not 2 <= maxPieces <= 7:
            # That is the range the syzygy end game tablebase
            raise ValueError("maxPieces must be between 2 and 7")

        self.tablebase = chess.syzygy.open_tablebase(tablebasePath)
        self.maxPieces = maxPieces

    def getMove(self, board: chess.Board) -> chess.Move | None:

        if (board.is_game_over()
                or not board.is_valid()
                or board.uci_variant != "chess"
                or chess.popcount(board.occupied) > self.maxPieces
                or board.has_castling_rights(chess.WHITE)
                or board.has_castling_rights(chess.BLACK)):
            return None

        bestMove = None
        bestScore = None
        missingData = False

        # saving moves because pushing changes what our legal moves are.
        for move in list(board.legal_moves):
            zeroing = board.is_zeroing(move)
            board.push(move)

            try:
                if board.is_checkmate():
                    return move

                if board.is_game_over():
                    score = (0, 0)
                else:
                    # It is now the opponent's turn, so negate WDL.
                    wdl = -self.tablebase.probe_wdl(board)
                    dtz = abs(self.tablebase.probe_dtz(board))

                    # Include the candidate move itself in the distance.
                    distance = 1 if zeroing else dtz + 1

                    if wdl > 0:
                        # Winning: make progress toward a pawn move/capture.
                        score = (wdl, -distance)
                    elif wdl < 0:
                        # Losing: delay the opponent's next zeroing move.
                        score = (wdl, distance)
                    else:
                        score = (0, 0)

                if bestScore is None or score > bestScore:
                    bestScore = score
                    bestMove = move

            except KeyError:
                # Some required WDL/DTZ tables are missing.
                missingData = True

            finally:
                board.pop()

        # If any move could not be evaluated, the MCTS/MCGS agent will take over.
        return None if missingData else bestMove

    def close(self):
        self.tablebase.close()
