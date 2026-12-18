import Game
import chess


class ChessGame(Game.Game):
    def __init__(self, chessGameStart: chess.Board, curPlayer: int):
        '''
        for curPlayer
        0 = white
        1 = black
        '''
        self._game: chess.Board = chessGameStart
        self._curPlayer: int = curPlayer

    @property
    def board(self) -> chess.Board:
        return self._game

    def push(self, move: Game.Move) -> None:
        """
        This will be how you execute the next move in the game.
        (note) push and pop should cancel each other out
        """
        self._curPlayer ^= 1
        self._game.push(move)
    
    def pop(self) -> Game.Move:
        """
        This will be how you cancel the last move and go to the previous board state.
        (note) push and pop should cancel each other out
        """
        self._curPlayer ^= 1
        return self._game.pop()

    def isDraw(self) -> bool:
        """Use the live board because four-field FEN omits clocks and history."""
        outcome = self._game.outcome(claim_draw=False)
        return outcome is not None and outcome.winner is None

    def legalMoves(self) -> list[Game.Move]:
        """
        This should return a list of valid moves you can make in the game state and who's turn it is.
        """
        lstOfLegalMoves = []
        for move in self._game.legal_moves:
            lstOfLegalMoves.append(move)
        return lstOfLegalMoves

    def curPlayer(self) -> Game.Player:
        """Returns whose turn it is"""
        return self._curPlayer
    
    def isWin(self) -> Game.Player | None:
        """
        Returns None if there is no winning state and it returns the Player who won if the state is a winning state.
        """
        if self._game.is_checkmate():
            return self._curPlayer ^ 1
        else:
            return None


    def state(self) -> Game.State:
        """
        Whatever you use to represent your State is has to support it has to have __eq__ implimented.
        """
        fen = self._game.fen()
        # Removes the halfmove clock and fullmove number
        return fen.rsplit(" ", 2)[0]
    
