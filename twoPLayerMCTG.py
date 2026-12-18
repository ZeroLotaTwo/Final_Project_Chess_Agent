from Typing import *
from random import randint
from math import sqrt, log, tanh
from chessEvalFun import evaluate
from ChessWithGameInterface import ChessGame
from EndGameAgent import EndgameAgent


def _scoreToUtility(score: int) -> float:
    """Map centipawn scores smoothly to UCT's bounded [0, 1] rewards."""
    return 0.5 + 0.5 * tanh(score / 800.0)


class MCST:
    """Depth-limited chess MCTS with optional tablebase endgame handoff."""

    def __init__(
        self,
        gameDepth: int,
        numberOfIterations: int,
        endgameAgent: EndgameAgent | None = None,
    ) -> None:
        self._depth = gameDepth
        self._numIter = numberOfIterations
        self._endgameAgent = endgameAgent

    def _getEndgameMove(self, game: ChessGame) -> Move | None:
        if self._endgameAgent is None:
            return None
        return self._endgameAgent.getMove(game.board)

    def UCTSelection(
        self,
        game: ChessGame,
        tree: dict[State, list[float | int]],
        edgeStats: dict[tuple[State, Move], list[float | int]],
    ) -> bool:
        '''
        edgeStats is the dict that stores ((position), (move)) -> [(total utility), (total visit count)]
        '''
        if game.isDraw():
            return False
        legalMoves: list[Move] = game.legalMoves()
        if not legalMoves:
            return False

        parentState = game.state()
        parentVisits = tree[parentState][1]
        selectedMove = self._getEndgameMove(game)
        if selectedMove is not None:
            if selectedMove not in legalMoves:
                raise ValueError("endgame agent returned an illegal move")
        else:
            unvisitedMoves: list[Move] = []
            scoredMoves: list[tuple[Move, float]] = []
            for move in legalMoves:
                edge = edgeStats.get((parentState, move))
                if edge is None or edge[1] == 0:
                    unvisitedMoves.append(move)
                else:
                    edgeValueSum, edgeVisits = edge
                    exploitation = edgeValueSum / edgeVisits
                    exploration = sqrt(
                        2 * log(max(parentVisits, 1)) / edgeVisits
                    )
                    scoredMoves.append((move, exploitation + exploration))

            if unvisitedMoves:
                selectedMove = unvisitedMoves[
                    randint(0, len(unvisitedMoves) - 1)
                ]
            else:
                highestScore = max(score for _, score in scoredMoves)
                bestMoves = [
                    move for move, score in scoredMoves
                    if score == highestScore
                ]
                selectedMove = bestMoves[randint(0, len(bestMoves) - 1)]

        game.push(selectedMove)
        try:
            childState = game.state()
            tree.setdefault(childState, [0.0, 0])
            edgeStats.setdefault((parentState, selectedMove), [0.0, 0])
        except BaseException:
            game.pop()
            raise
        return True

    def _evalLeafNode(
        self,
        game: ChessGame,
        tree: dict[State, list[float | int]],
    ) -> float:
        curState: State = game.state()
        curPlayer: Player = game.curPlayer()
        score = 0 if game.isDraw() else evaluate(curState, color=(curPlayer == 0))
        utility = _scoreToUtility(score)
        stateInfo = tree[curState]
        stateInfo[0] += utility
        stateInfo[1] += 1
        return utility

    def _backPropOne(
        self,
        game: ChessGame,
        tree: dict[State, list[float | int]],
        edgeStats: dict[tuple[State, Move], list[float | int]],
        childResult: float,
    ) -> float:
        '''
        Back up this rollout's value, reversing the perspective to the opponent.
        '''
        lastMove: Move = game.pop()
        stateToUpdate = game.state()
        toUpdate = tree[stateToUpdate]
        parentResult = 1.0 - childResult
        edge = edgeStats[(stateToUpdate, lastMove)]
        edge[0] += parentResult
        edge[1] += 1
        toUpdate[1] += 1
        toUpdate[0] += parentResult
        return parentResult



    def findBestMove(
        self,
        game: ChessGame,
    ) -> Move | None:
        """Return the root move with the highest average evaluation."""

        def rootMoveScore(move: Move) -> tuple[int, float]:
            edge = edgeStats.get((rootState, move))
            if edge is None or edge[1] == 0:
                return 0, float("-inf")
            return edge[1], edge[0] / edge[1]

        if self._depth < 1:
            raise ValueError("gameDepth must be at least 1")
        if self._numIter < 1:
            raise ValueError("numberOfIterations must be at least 1")

        legalMoves = game.legalMoves()
        if game.isDraw() or not legalMoves:
            # No point in doing the search because there are no available moves
            return None

        endgameMove = self._getEndgameMove(game)
        if endgameMove is not None:
            if endgameMove not in legalMoves:
                raise ValueError("endgame agent returned an illegal move")
            return endgameMove
        
        # State and edge stats store cumulative utility and visit count.
        rootState = game.state()
        tree: dict[State, list[float | int]] = {rootState: [0.0, 0]}
        edgeStats: dict[tuple[State, Move], list[float | int]] = {}
        for _ in range(self._numIter):
            movesPushed = 0
            try:
                for _ in range(self._depth):
                    if not self.UCTSelection(game, tree, edgeStats):
                        break
                    movesPushed += 1
                rolloutResult = self._evalLeafNode(game, tree)
            except BaseException:
                # Discard failed rollout and restore the board.
                for _ in range(movesPushed):
                    game.pop()
                raise
            for _ in range(movesPushed):
                rolloutResult = self._backPropOne(
                    game, tree, edgeStats, rolloutResult
                )

        legalMoves: list[Move] = game.legalMoves()

        return max(legalMoves, key=rootMoveScore)
