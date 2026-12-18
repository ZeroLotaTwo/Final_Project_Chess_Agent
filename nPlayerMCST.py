# This is incomplete so DON'T USE
# Unless you want to finish it

import Game
from Typing import *
from random import randint

# This should be more efficient and considers depth than aima-python's Monte Carlo Search Tree
# They use recursion for their tree which that could be expensive and they also use nodes which can be scattered which could potentially has bad caching behaviors.
class MCST:
    """
    This is a Monte Carlo Search Tree agent.
    That will output the best move in a given board state
    This works for any general game, but the game will need to have
    1. game.push(arg) "And you would have the move as the argument and then change the board according to the move."
    2. game.pop() "This will return the board to the previous move state. And so push("move") and pop() should do nothing."
    3. game.legalMoves() "This returns a iterable of legal move that the Monte Carlo Tree can move through

    Evaluates the board states and does not care about the order of moves if that is important.
    """
    def __init__(self, gameDepth: int, numberOfIterations: int) -> None:
        self._depth = gameDepth
        self._numIter = numberOfIterations

    def _pushOneRandMove(self, game: Game, tree: dict[State, list[int, int]]) -> None:
        '''
        Helper function for adding a move into the MCTS.
        The idea is this does is it just adds a random move into the large tree collection
        that represents our MCTS and also increases the total of simulations down that route
        '''
        legalMoves: list[Move] = game.legalMoves()
        randMoveInd: int = randint(0, len(legalMoves()))
        randMove: Move = game.legalMoves[randMoveInd]
        game.push(randMove)
        randState: State = game.state()
        toUpdate = tree.get(tree[randState], [0, 0])
        # tree[randState] = toUpdate[1] + 1
        tree = toUpdate

    def _evalLeafNode(self, game: Game, tree: dict[State, list[int, int]], evalFuncs: dict[Player, Callable[[State], float]]):
        curState: State = game.state()
        curPlayer: Player = game.curPlayer()
        pointForAdvantage = 1 / len(evalFuncs)
        # For the MCS this is saying if we are either winning or drawing we consider it a win in the graph.
        toAdd: int = 1 if(evalFuncs[curPlayer](curState) >= pointForAdvantage) else 0
        stateInfo: list[int, int] = tree[curState]
        stateInfo[0] += toAdd 
        stateInfo[1] += 1

    def _backPropOne(self, game: Game, tree: dict[State, list[int, int]]) -> None:
        game.pop()
        



    def findBestMove(self, game: Game, evalFuncs: dict[Player, Callable[[State], float]]) -> Move:
        '''The game parameter should be the Game itself and inherit from the Game abstract class interface.
        Each player will have their own evalFunction to determine how good a state is for them.
        And each function should return a number between [0,1] (Interval notation) with 0 representing that this move is terrible for the current player.
        With 1 representing this is a winning move for the player. And if you sum up the evalFunction for all players it should sum up to 1.
        (Important) The function will return None if there are no moves.
        '''
        if self._depth < 1:
            # This should not happen but would break our algorithm
            # if this was true
            raise "The MCTS needs a depth >= 1"

        if len(game.legalMoves() < 1):
            # No point in doing the search because there are no available moves
            return None
        
        # A given state for the key
        # They for the values it is a list of 
        #  "How many times the curPlayer given the state has won",
        #  "How many simulations we have done down this path"]
        tree: dict[State, list[int, int]] = {game.state()}
        for _ in range(self._numIter):
            for _ in range(self.depth):
                self._pushOneRandMove(game, tree,)
            # From above this will be a leaf node which store what our evaluation function gave.
            self._evalLeafNode(game, tree, evalFuncs)
            for _ in range(self._depth):
                # This the game back to the initial state.
                # This also handles backpropagation for the MCTS.
                # Here we don't have to check because the were added above.
                self._backPropOne(game, tree)

        # This next section determines its best move by choosing the move
        # that has the highest probability of winning.
        # (Note) something that has to be true when we are here
        # is the game is at its orginal state when we are here in the code. 
        legalMoves: list[Move] = game.legalMoves()
        # Above we ensure there is at least one move
        bestMove: Move = legalMoves[0]
        for move in legalMoves[1:]:
            game.push(move)
            

            
                


        
                                                                                                                                                                       

        


