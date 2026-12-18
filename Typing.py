from abc import ABC, abstractmethod
from collections.abc import Iterable
from typing import Any
from collections.abc import Callable  # Or from typing import Callable

# This is any move the player can make in the game
type Move = Any

# This is supposed to represent the whole board state
type State = Any

type Player = Any