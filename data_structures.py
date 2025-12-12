from __future__ import annotations

"""
Core data structures for the fantasy draft assistant.

Includes:
- Player data model
- PriorityQueue (max-heap) with key updates
- Simple HashMap wrapper for player storage with indices
- Merge sort implementation
"""

from dataclasses import dataclass, field
from heapq import heappop, heappush
from typing import Callable, Dict, List, Optional, Tuple


# --- Player model ---


@dataclass
class Player:
    """
    Player data model representing a fantasy basketball player.
    
    Attributes:
        name: Player's full name (used as unique identifier)
        position: Player's position (PG, SG, SF, PF, C)
        team: Team abbreviation (e.g., "LAL", "BOS")
        stats: Dictionary of statistical categories and values
        value_score: Computed composite value score for ranking (calculated, not set in init)
    """
    
    name: str
    position: str
    team: str
    stats: Dict[str, float]
    value_score: float = field(init=False, default=0.0)

    def compute_value(self, calculator: Callable[[Dict[str, float]], float]) -> None:
        """
        Compute and cache a composite value score for ranking.
        
        Args:
            calculator: Function that takes stats dict and returns a float value score
        """
        self.value_score = calculator(self.stats)


# --- Priority queue (max-heap) ---


class PriorityQueue:
    """
    Max-heap priority queue implementation using Python's heapq module.
    
    This data structure maintains players in a max-heap based on their value_score,
    allowing O(log n) insertion, extraction, and priority updates. Used for
    efficiently retrieving the best available player at any time during a draft.
    
    Implementation uses a lazy deletion strategy: when updating or removing,
    old entries are marked as removed rather than immediately deleted from the heap.
    This maintains heap invariants while allowing efficient updates.
    """

    def __init__(self) -> None:
        """
        Initialize an empty priority queue.
        
        _heap: List storing heap entries as (negative_priority, name, player) tuples.
               Negative priority is used because heapq is a min-heap by default.
        _entry_map: Dictionary mapping player names to their current heap entries.
        _REMOVED: Sentinel value marking entries that have been removed.
        """
        self._heap: List[Tuple[float, str, Player]] = []
        self._entry_map: Dict[str, Tuple[float, str, Player]] = {}
        self._REMOVED = "<removed>"

    def push(self, player: Player) -> None:
        """
        Add a player to the priority queue.
        
        Time Complexity: O(log n) where n is the number of players in the queue.
        
        Args:
            player: Player object to add to the queue
        """
        # Use negative to turn heapq (min-heap) into a max-heap
        entry = (-player.value_score, player.name, player)
        self._entry_map[player.name] = entry
        heappush(self._heap, entry)

    def pop(self) -> Optional[Player]:
        """
        Remove and return the player with the highest value score.
        
        Time Complexity: O(log n) amortized due to lazy deletion cleanup.
        
        Returns:
            Player with highest value_score, or None if queue is empty
        """
        while self._heap:
            priority, name, player = heappop(self._heap)
            # Skip entries marked as removed
            if name == self._REMOVED:
                continue
            # Verify this entry is still current (not updated/removed)
            if self._entry_map.get(name) == (priority, name, player):
                del self._entry_map[name]
                return player
        return None

    def update(self, player: Player) -> None:
        """
        Update a player's priority in the queue.
        
        Uses lazy deletion: marks old entry as removed and adds new entry.
        This is more efficient than searching and removing the old entry.
        
        Time Complexity: O(log n)
        
        Args:
            player: Player object with updated value_score
        """
        old = self._entry_map.get(player.name)
        if old:
            # Mark old entry as removed (lazy deletion)
            removed_entry = (old[0], self._REMOVED, old[2])
            self._entry_map[player.name] = removed_entry
        self.push(player)

    def __len__(self) -> int:
        """
        Return the number of active (non-removed) players in the queue.
        
        Returns:
            Count of players currently in the queue
        """
        return len(self._entry_map)

    def peek(self) -> Optional[Player]:
        """
        Return the player with highest value score without removing them.
        
        Time Complexity: O(log n) amortized due to lazy deletion cleanup.
        
        Returns:
            Player with highest value_score, or None if queue is empty
        """
        while self._heap:
            priority, name, player = self._heap[0]
            # Clean up removed entries at the top
            if name == self._REMOVED:
                heappop(self._heap)
                continue
            return player
        return None


# --- Hash map wrapper ---


class PlayerDatabase:
    """
    Hash map-based player database with O(1) average-case lookup time.
    
    This data structure uses Python's built-in dictionary (hash map) to store
    players by name, providing efficient insertion, retrieval, and deletion.
    Additionally maintains a position index for fast filtering by position.
    
    Key operations:
    - add: O(1) average case
    - get: O(1) average case
    - remove: O(1) average case
    - filter_by_position: O(k) where k is number of players at that position
    """

    def __init__(self) -> None:
        """
        Initialize an empty player database.
        
        _players: Dictionary mapping player names to Player objects (hash map)
        _by_position: Dictionary mapping positions to lists of player names (index)
        """
        self._players: Dict[str, Player] = {}
        self._by_position: Dict[str, List[str]] = {}

    def add(self, player: Player) -> None:
        """
        Add a player to the database.
        
        Time Complexity: O(1) average case
        
        Args:
            player: Player object to add
        """
        self._players[player.name] = player
        # Maintain position index for fast filtering
        self._by_position.setdefault(player.position, []).append(player.name)

    def remove(self, name: str) -> None:
        """
        Remove a player from the database.
        
        Time Complexity: O(1) average case
        
        Args:
            name: Name of player to remove
        """
        player = self._players.pop(name, None)
        if not player:
            return
        # Update position index
        if player.position in self._by_position:
            self._by_position[player.position] = [
                n for n in self._by_position[player.position] if n != name
            ]

    def get(self, name: str) -> Optional[Player]:
        """
        Retrieve a player by name.
        
        Time Complexity: O(1) average case
        
        Args:
            name: Name of player to retrieve
            
        Returns:
            Player object if found, None otherwise
        """
        return self._players.get(name)

    def all_players(self) -> List[Player]:
        """
        Get all players in the database.
        
        Time Complexity: O(n) where n is number of players
        
        Returns:
            List of all Player objects
        """
        return list(self._players.values())

    def filter_by_position(self, position: str) -> List[Player]:
        """
        Get all players at a specific position.
        
        Time Complexity: O(k) where k is number of players at that position
        
        Args:
            position: Position to filter by (PG, SG, SF, PF, C)
            
        Returns:
            List of Player objects at the specified position
        """
        names = self._by_position.get(position, [])
        return [self._players[n] for n in names]
    
    def __len__(self) -> int:
        """
        Return the number of players in the database.
        
        Returns:
            Count of players
        """
        return len(self._players)


# --- Merge sort implementation ---


def merge_sort(players: List[Player], key: Callable[[Player], float]) -> List[Player]:
    """
    Stable merge sort algorithm implemented from scratch.
    
    This sorting algorithm is used to generate comprehensive player rankings
    across multiple statistical categories. Merge sort provides:
    - O(n log n) time complexity in all cases
    - Stable sorting (maintains relative order of equal elements)
    - Predictable performance for large datasets
    
    Args:
        players: List of Player objects to sort
        key: Function that extracts the sort key from a Player (returns float)
        
    Returns:
        New sorted list of Player objects (original list is not modified)
    """
    # Base case: list of 0 or 1 elements is already sorted
    if len(players) <= 1:
        return players[:]

    # Divide: split list into two halves
    mid = len(players) // 2
    left = merge_sort(players[:mid], key)
    right = merge_sort(players[mid:], key)
    
    # Conquer: merge the two sorted halves
    return _merge(left, right, key)


def _merge(left: List[Player], right: List[Player], key: Callable[[Player], float]) -> List[Player]:
    """
    Merge two sorted lists into a single sorted list.
    
    This is the core operation of merge sort. It combines two already-sorted
    lists by comparing elements and placing them in order.
    
    Args:
        left: First sorted list of Player objects
        right: Second sorted list of Player objects
        key: Function that extracts the sort key from a Player
        
    Returns:
        Merged sorted list containing all players from left and right
    """
    merged: List[Player] = []
    i = j = 0
    
    # Compare elements from both lists and merge in sorted order
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    
    # Append remaining elements from whichever list wasn't exhausted
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged

