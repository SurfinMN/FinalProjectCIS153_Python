from __future__ import annotations

"""
DraftAnalyzer ties together the core data structures, scoring, and reports.

This class manages the fantasy draft system using:
- PriorityQueue (Heap) for dynamic player rankings
- PlayerDatabase (HashMap) for O(1) player lookups
- Merge Sort for generating comprehensive rankings
"""

from typing import Dict, List, Optional

from data_structures import Player, PlayerDatabase, PriorityQueue, merge_sort


class DraftAnalyzer:
    """
    Main analyzer class that coordinates all data structures and draft operations.
    
    Uses PriorityQueue for real-time best player recommendations and
    PlayerDatabase for efficient player storage and retrieval.
    """
    
    def __init__(self) -> None:
        """Initialize analyzer with empty database and priority queue."""
        self.db = PlayerDatabase()
        self.queue = PriorityQueue()
        self.drafted_players: List[Player] = []  # Track drafted players for team analysis

    # --- Value calculation ---
    @staticmethod
    def value_formula(stats: Dict[str, float]) -> float:
        """
        Calculate composite value score for a player based on statistics.
        
        Uses a weighted formula tailored for NBA fantasy basketball (9-category).
        Weights are calibrated to reflect the relative importance of each stat
        in fantasy basketball. Higher scores indicate better fantasy value.
        
        Formula components:
        - Points: 1.0x weight
        - Rebounds: 1.2x weight
        - Assists: 1.3x weight (higher weight for playmaking)
        - Steals: 3.0x weight (scarcity makes these very valuable)
        - Blocks: 3.0x weight (scarcity makes these very valuable)
        - 3-Pointers: 1.2x weight
        - Field Goal %: 5.0x weight (scaled from 0-1 to 0-5)
        - Free Throw %: 3.0x weight (scaled from 0-1 to 0-3)
        - Turnovers: -1.5x weight (negative impact)
        
        Args:
            stats: Dictionary of statistical categories and values
            
        Returns:
            Composite value score (float, higher is better)
        """
        points = stats.get("pts", 0) * 1.0
        rebounds = stats.get("reb", 0) * 1.2
        assists = stats.get("ast", 0) * 1.3
        steals = stats.get("stl", 0) * 3.0
        blocks = stats.get("blk", 0) * 3.0
        threes = stats.get("tpm", 0) * 1.2
        fg = stats.get("fg_pct", 0) * 5.0  # scaled percent
        ft = stats.get("ft_pct", 0) * 3.0
        turnovers = stats.get("to", 0) * -1.5
        return points + rebounds + assists + steals + blocks + threes + fg + ft + turnovers

    def ingest_player(self, player: Player) -> None:
        """
        Add a player to the system (database and priority queue).
        
        Computes the player's value score, adds to hash map database,
        and inserts into priority queue for efficient best-player retrieval.
        
        Args:
            player: Player object to add
        """
        player.compute_value(self.value_formula)
        self.db.add(player)
        self.queue.push(player)

    def remove_player(self, name: str) -> None:
        """
        Remove a player from availability (marks as drafted).
        
        Removes from database and updates priority queue using lazy deletion.
        
        Args:
            name: Name of player to remove
        """
        self.db.remove(name)
        # PriorityQueue uses lazy deletion; mark entry as removed by updating with dummy
        dummy = Player(name=name, position="", team="", stats={})
        dummy.value_score = float("-inf")
        self.queue.update(dummy)

    def recommend_best(self, position_filter: Optional[str] = None) -> Optional[Player]:
        """
        Get the best available player, optionally filtered by position.
        
        If position filter is provided, uses merge sort on filtered candidates.
        Otherwise, uses priority queue peek for O(log n) retrieval.
        
        Args:
            position_filter: Optional position to filter by (PG, SG, SF, PF, C)
            
        Returns:
            Best available Player, or None if no players match criteria
        """
        if position_filter:
            candidates = self.db.filter_by_position(position_filter)
            if not candidates:
                return None
            # Re-sort filtered list on demand using merge sort
            ranked = merge_sort(candidates, key=lambda p: -p.value_score)
            return ranked[0]
        return self.queue.peek()

    def rankings(self) -> List[Player]:
        """
        Get all available players sorted by value score (descending).
        
        Uses merge sort to generate comprehensive rankings. This provides
        stable, predictable sorting for display in the GUI.
        
        Returns:
            List of Player objects sorted by value_score (highest first)
        """
        players = self.db.all_players()
        sorted_players = merge_sort(players, key=lambda p: -p.value_score)
        return sorted_players

    def draft_player(self, name: str) -> Optional[Player]:
        """
        Simulate drafting: remove from availability and return player.
        
        Args:
            name: Name of player to draft
            
        Returns:
            Player object if successfully drafted, None otherwise
        """
        player = self.db.get(name)
        if not player:
            return None
        self.remove_player(name)
        self.drafted_players.append(player)
        return player
    
    def get_team_composition(self) -> Dict[str, int]:
        """
        Analyze current team composition by position.
        
        Returns:
            Dictionary mapping positions to count of drafted players
        """
        composition: Dict[str, int] = {}
        for player in self.drafted_players:
            composition[player.position] = composition.get(player.position, 0) + 1
        return composition
    
    def get_positional_scarcity(self) -> Dict[str, int]:
        """
        Calculate remaining available players by position.
        
        Returns:
            Dictionary mapping positions to count of available players
        """
        scarcity: Dict[str, int] = {}
        for player in self.db.all_players():
            scarcity[player.position] = scarcity.get(player.position, 0) + 1
        return scarcity
    
    def get_team_value(self) -> float:
        """
        Calculate total value score of drafted team.
        
        Returns:
            Sum of value scores for all drafted players
        """
        return sum(p.value_score for p in self.drafted_players)
    
    def get_available_count(self) -> int:
        """Return count of available (undrafted) players."""
        return len(self.db)
    
    def reset_draft(self) -> None:
        """Reset draft by clearing drafted players list."""
        self.drafted_players.clear()

    def import_players(self, payload: List[Dict]) -> None:
        """Load a list of player dicts; each dict needs name, position, team, stats."""
        for record in payload:
            player = Player(
                name=record["name"],
                position=record["position"],
                team=record["team"],
                stats=record["stats"],
            )
            self.ingest_player(player)

