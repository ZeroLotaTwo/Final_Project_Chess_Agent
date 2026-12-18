import chess
from ChessOpeningAgent import OpeningAgent
from twoPLayerMCTG import MCST
import EndGameAgent
from pathlib import Path
from ChessWithGameInterface import ChessGame

# depth 5 200 iterations it loses every game
# depth 5 2000 iterations still loses most games

class ChessAgent:

    def __init__(self, openingAgent, mctsAgent):
        self.openingAgent = openingAgent
        tableBaseDir = Path(__file__).resolve().parent / "tablebase"
        endgameAgent = EndGameAgent.EndgameAgent(str(tableBaseDir), maxPieces=7)
        self.mctsAgent = mctsAgent(7, 3000, endgameAgent)

    def getMove(self, board: chess.Board) -> chess.Move:

        move = self.openingAgent.getMove(board)

        if move is not None:
            return move

        curPlayer = 0 if board.turn == chess.WHITE else 1
        game = ChessGame(board, curPlayer)
        return self.mctsAgent.findBestMove(game)