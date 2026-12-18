from Typing import *

class Game(ABC):
    """
    Game interface for the Monte Carlo Search Tree Search
    """
    @abstractmethod
    def push(self, move: Move) -> None:
        """
        This will be how you execute the next move in the game.
        (note) push and pop should cancel each other out
        """
        pass

    @abstractmethod
    def pop(self) -> Move:
        """
        This will be how you cancel the last move and go to the previous board state.
        (note) push and pop should cancel each other out
        """
        pass

    @abstractmethod
    def legalMoves(self) -> list[Move]:
        """
        This should return a list of valid moves you can make in the game state and who's turn it is.
        """
        pass

    @abstractmethod
    def curPlayer(self) -> Player:
        """Returns whose turn it is"""
    
    def isDraw(self) -> bool:
        """Override for games with automatic draw conditions."""
        return False

    @abstractmethod
    def isWin(self) -> Player | None:
        """
        Returns None if there is no winning state and it returns the Player who won if the state is a winning state.
        """
        pass


    @abstractmethod
    def state(self) -> State:
        """
        Whatever you use to represent your State is has to support it has to have __eq__ implimented.
        """
        pass
