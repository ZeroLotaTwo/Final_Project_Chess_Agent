import argparse
import sys

import chess
import chess.engine

from FinishedChessAgent import ChessAgent
from twoPLayerMCTG import MCST
from ChessOpeningAgent import OpeningAgent

class NoOpeningAgent:
    def getMove(self, board: chess.Board):
        return None


def playGame(
    engine: chess.engine.SimpleEngine,
    finishedAgent: ChessAgent,
    finishedPlaysWhite: bool,
    engineTimeSeconds: float,
    maxMoves: int,
) -> float:
    board = chess.Board()

    for _ in range(maxMoves):
        if board.is_game_over(claim_draw=True):
            break

        finishedTurn = board.turn == chess.WHITE
        finishedTurn = finishedTurn if finishedPlaysWhite else not finishedTurn

        if finishedTurn:
            move = finishedAgent.getMove(board)
            if move is None or move not in board.legal_moves:
                raise RuntimeError("FinishedChessAgent returned no legal move")
        else:
            result = engine.play(
                board,
                chess.engine.Limit(time=engineTimeSeconds),
            )
            move = result.move
            if move is None:
                raise RuntimeError("Stockfish returned no move")

        board.push(move)

    if board.is_checkmate():
        if finishedPlaysWhite:
            finishedWon = board.turn == chess.BLACK
        else:
            finishedWon = board.turn == chess.WHITE
        return 1.0 if finishedWon else 0.0

    return 0.5


def expectedScore(performanceElo: float, opponentElo: float) -> float:
    return 1.0 / (1.0 + 10.0 ** ((opponentElo - performanceElo) / 400.0))


def estimatePerformanceElo(scores: list[float], opponentElos: list[float]) -> float:
    low = 0.0
    high = 4000.0

    for _ in range(40):
        midpoint = (low + high) / 2.0
        predicted = sum(expectedScore(midpoint, elo) for elo in opponentElos)
        actual = sum(scores)
        if predicted < actual:
            low = midpoint
        else:
            high = midpoint

    return (low + high) / 2.0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Estimate FinishedChessAgent Elo against a limited-strength Stockfish."
    )
    parser.add_argument("--engine", default="stockfish",
                        help="Path or name of the Stockfish executable")
    parser.add_argument("--elo", type=int, default=1320,
                        help="Fixed Stockfish Elo for every game")
    parser.add_argument("--games", type=int, default=10,
                        help="Number of games; alternate colors")
    parser.add_argument("--engine-time", dest="engineTime", type=float, default=0.1,
                        help="Seconds Stockfish gets per move")
    parser.add_argument("--max-moves", dest="maxMoves", type=int, default=300,
                        help="Maximum moves before a draw")
    args = parser.parse_args()

    if args.games < 1:
        parser.error("--games must be at least 1")
    if args.elo < 1320 or args.elo > 3190:
        parser.error("--elo must be between 1320 and 3190")

    try:
        engine = chess.engine.SimpleEngine.popen_uci(args.engine)
    except (chess.engine.EngineTerminatedError, FileNotFoundError) as error:
        print(f"Could not start Stockfish: {error}", file=sys.stderr)
        print(
            "Install Stockfish or pass its executable with --engine=/path/to/stockfish",
            file=sys.stderr,
        )
        return 1

    # finishedAgent = ChessAgent(NoOpeningAgent(), MCST)
    finishedAgent = ChessAgent(OpeningAgent(), MCST)
    try:
        engine.configure({
            "UCI_LimitStrength": True,
            "UCI_Elo": args.elo,
        })

        scores: list[float] = []
        for gameNumber in range(args.games):
            finishedPlaysWhite = gameNumber % 2 == 0
            score = playGame(
                engine,
                finishedAgent,
                finishedPlaysWhite,
                args.engineTime,
                args.maxMoves,
            )
            scores.append(score)
            color = "White" if finishedPlaysWhite else "Black"
            print(f"Game {gameNumber + 1}: {score:.1f} "
                  f"(FinishedChessAgent as {color})")
    finally:
        engine.quit()

    averageScore = sum(scores) / len(scores)
    performanceElo = estimatePerformanceElo(
        scores,
        [args.elo] * len(scores),
    )

    if averageScore <= 0.0 or averageScore >= 1.0:
        performanceNote = "(win-only/draw-only estimate; add more games)"
    else:
        performanceNote = ""

    print(f"\nGames: {len(scores)}")
    print(f"Stockfish Elo: {args.elo}")
    print(f"Score: {sum(scores):g}/{len(scores)} "
          f"({averageScore:.1%})")
    print(f"Estimated FinishedChessAgent Elo: {performanceElo:.0f} "
          f"{performanceNote}")

    return 0


if __name__ == "__main__":
    # Note you run this file in the command line 
    # Example
    # PATH/estimate_elo.py --engine=/usr/games/stockfish --games=10

    raise SystemExit(main())

