"""
Unit tests for Fantasy Draft Assistant application.

Tests cover:
- PriorityQueue (Heap) data structure operations
- PlayerDatabase (HashMap) operations
- Merge Sort algorithm
- DraftAnalyzer functionality
- Player value calculations
"""

import unittest
from typing import Dict, List

from data_structures import Player, PriorityQueue, PlayerDatabase, merge_sort
from analyzer import DraftAnalyzer


class TestPlayer(unittest.TestCase):
    """Test cases for Player data model."""
    
    def test_player_creation(self):
        """Test creating a player with all required fields."""
        stats = {"pts": 25.0, "reb": 8.0, "ast": 6.0, "stl": 1.5, "blk": 0.8,
                "tpm": 2.5, "fg_pct": 0.500, "ft_pct": 0.850, "to": 2.5}
        player = Player(name="Test Player", position="PG", team="LAL", stats=stats)
        
        self.assertEqual(player.name, "Test Player")
        self.assertEqual(player.position, "PG")
        self.assertEqual(player.team, "LAL")
        self.assertEqual(player.stats, stats)
        self.assertEqual(player.value_score, 0.0)  # Not computed yet
    
    def test_compute_value(self):
        """Test value score computation."""
        stats = {"pts": 20.0, "reb": 5.0, "ast": 5.0, "stl": 1.0, "blk": 0.5,
                "tpm": 2.0, "fg_pct": 0.450, "ft_pct": 0.750, "to": 2.0}
        player = Player(name="Test", position="PG", team="LAL", stats=stats)
        
        def simple_calc(s: Dict[str, float]) -> float:
            return s.get("pts", 0) * 2.0
        
        player.compute_value(simple_calc)
        self.assertEqual(player.value_score, 40.0)


class TestPriorityQueue(unittest.TestCase):
    """Test cases for PriorityQueue (Heap) data structure."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.queue = PriorityQueue()
        # Create players and set value scores manually for testing
        p1 = Player("Player A", "PG", "LAL", {"pts": 20.0})
        p1.value_score = 20.0
        p2 = Player("Player B", "SG", "BOS", {"pts": 25.0})
        p2.value_score = 25.0
        p3 = Player("Player C", "SF", "GSW", {"pts": 15.0})
        p3.value_score = 15.0
        self.players = [p1, p2, p3]
    
    def test_empty_queue(self):
        """Test operations on empty queue."""
        self.assertEqual(len(self.queue), 0)
        self.assertIsNone(self.queue.pop())
        self.assertIsNone(self.queue.peek())
    
    def test_push(self):
        """Test adding players to queue."""
        self.queue.push(self.players[0])
        self.assertEqual(len(self.queue), 1)
        
        self.queue.push(self.players[1])
        self.assertEqual(len(self.queue), 2)
    
    def test_peek(self):
        """Test peeking at top player without removal."""
        self.queue.push(self.players[0])  # value 20
        self.queue.push(self.players[1])  # value 25 (should be top)
        self.queue.push(self.players[2])  # value 15
        
        top = self.queue.peek()
        self.assertIsNotNone(top)
        self.assertEqual(top.value_score, 25.0)  # Highest value
        self.assertEqual(len(self.queue), 3)  # Still has all players
    
    def test_pop(self):
        """Test removing and returning top player."""
        self.queue.push(self.players[0])  # value 20
        self.queue.push(self.players[1])  # value 25
        self.queue.push(self.players[2])  # value 15
        
        # Should return highest value first
        top1 = self.queue.pop()
        self.assertEqual(top1.value_score, 25.0)
        self.assertEqual(len(self.queue), 2)
        
        top2 = self.queue.pop()
        self.assertEqual(top2.value_score, 20.0)
        self.assertEqual(len(self.queue), 1)
        
        top3 = self.queue.pop()
        self.assertEqual(top3.value_score, 15.0)
        self.assertEqual(len(self.queue), 0)
    
    def test_update_priority(self):
        """Test updating a player's priority."""
        player = self.players[0]
        self.queue.push(player)
        
        # Update player's value
        player.value_score = 30.0
        self.queue.update(player)
        
        top = self.queue.peek()
        self.assertEqual(top.value_score, 30.0)
        self.assertEqual(len(self.queue), 1)
    
    def test_multiple_updates(self):
        """Test multiple priority updates."""
        player = self.players[0]
        self.queue.push(player)
        
        player.value_score = 30.0
        self.queue.update(player)
        
        player.value_score = 10.0
        self.queue.update(player)
        
        top = self.queue.peek()
        self.assertEqual(top.value_score, 10.0)


class TestPlayerDatabase(unittest.TestCase):
    """Test cases for PlayerDatabase (HashMap) data structure."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.db = PlayerDatabase()
        self.players = [
            Player("Player A", "PG", "LAL", {"pts": 20.0}),
            Player("Player B", "SG", "BOS", {"pts": 25.0}),
            Player("Player C", "PG", "GSW", {"pts": 15.0}),
        ]
    
    def test_empty_database(self):
        """Test operations on empty database."""
        self.assertEqual(len(self.db), 0)
        self.assertIsNone(self.db.get("Nonexistent"))
        self.assertEqual(self.db.all_players(), [])
        self.assertEqual(self.db.filter_by_position("PG"), [])
    
    def test_add(self):
        """Test adding players to database."""
        self.db.add(self.players[0])
        self.assertEqual(len(self.db), 1)
        
        self.db.add(self.players[1])
        self.assertEqual(len(self.db), 2)
    
    def test_get(self):
        """Test retrieving players by name."""
        self.db.add(self.players[0])
        self.db.add(self.players[1])
        
        player = self.db.get("Player A")
        self.assertIsNotNone(player)
        self.assertEqual(player.name, "Player A")
        
        self.assertIsNone(self.db.get("Nonexistent"))
    
    def test_remove(self):
        """Test removing players from database."""
        self.db.add(self.players[0])
        self.db.add(self.players[1])
        self.assertEqual(len(self.db), 2)
        
        self.db.remove("Player A")
        self.assertEqual(len(self.db), 1)
        self.assertIsNone(self.db.get("Player A"))
        
        # Removing non-existent player should not error
        self.db.remove("Nonexistent")
        self.assertEqual(len(self.db), 1)
    
    def test_all_players(self):
        """Test retrieving all players."""
        for player in self.players:
            self.db.add(player)
        
        all_players = self.db.all_players()
        self.assertEqual(len(all_players), 3)
        self.assertIn(self.players[0], all_players)
        self.assertIn(self.players[1], all_players)
        self.assertIn(self.players[2], all_players)
    
    def test_filter_by_position(self):
        """Test filtering players by position."""
        for player in self.players:
            self.db.add(player)
        
        pg_players = self.db.filter_by_position("PG")
        self.assertEqual(len(pg_players), 2)
        self.assertTrue(all(p.position == "PG" for p in pg_players))
        
        sg_players = self.db.filter_by_position("SG")
        self.assertEqual(len(sg_players), 1)
        self.assertEqual(sg_players[0].name, "Player B")
        
        # Test empty position
        c_players = self.db.filter_by_position("C")
        self.assertEqual(len(c_players), 0)
    
    def test_position_index_maintenance(self):
        """Test that position index is maintained correctly."""
        self.db.add(self.players[0])  # PG
        self.db.add(self.players[2])  # PG
        
        pg_players = self.db.filter_by_position("PG")
        self.assertEqual(len(pg_players), 2)
        
        self.db.remove("Player A")
        pg_players = self.db.filter_by_position("PG")
        self.assertEqual(len(pg_players), 1)
        self.assertEqual(pg_players[0].name, "Player C")


class TestMergeSort(unittest.TestCase):
    """Test cases for Merge Sort algorithm."""
    
    def test_empty_list(self):
        """Test sorting empty list."""
        result = merge_sort([], key=lambda p: p.value_score)
        self.assertEqual(result, [])
    
    def test_single_element(self):
        """Test sorting list with one element."""
        player = Player("Test", "PG", "LAL", {})
        player.value_score = 10.0
        result = merge_sort([player], key=lambda p: p.value_score)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], player)
    
    def test_sorted_list(self):
        """Test sorting already sorted list."""
        p1 = Player("A", "PG", "LAL", {})
        p1.value_score = 10.0
        p2 = Player("B", "SG", "BOS", {})
        p2.value_score = 20.0
        p3 = Player("C", "SF", "GSW", {})
        p3.value_score = 30.0
        players = [p1, p2, p3]
        result = merge_sort(players, key=lambda p: p.value_score)
        self.assertEqual([p.value_score for p in result], [10.0, 20.0, 30.0])
    
    def test_reverse_sorted_list(self):
        """Test sorting reverse-sorted list."""
        p1 = Player("A", "PG", "LAL", {})
        p1.value_score = 30.0
        p2 = Player("B", "SG", "BOS", {})
        p2.value_score = 20.0
        p3 = Player("C", "SF", "GSW", {})
        p3.value_score = 10.0
        players = [p1, p2, p3]
        result = merge_sort(players, key=lambda p: p.value_score)
        self.assertEqual([p.value_score for p in result], [10.0, 20.0, 30.0])
    
    def test_unsorted_list(self):
        """Test sorting unsorted list."""
        p1 = Player("A", "PG", "LAL", {})
        p1.value_score = 25.0
        p2 = Player("B", "SG", "BOS", {})
        p2.value_score = 10.0
        p3 = Player("C", "SF", "GSW", {})
        p3.value_score = 30.0
        p4 = Player("D", "PF", "MIA", {})
        p4.value_score = 15.0
        players = [p1, p2, p3, p4]
        result = merge_sort(players, key=lambda p: p.value_score)
        self.assertEqual([p.value_score for p in result], [10.0, 15.0, 25.0, 30.0])
    
    def test_descending_sort(self):
        """Test sorting in descending order."""
        p1 = Player("A", "PG", "LAL", {})
        p1.value_score = 10.0
        p2 = Player("B", "SG", "BOS", {})
        p2.value_score = 30.0
        p3 = Player("C", "SF", "GSW", {})
        p3.value_score = 20.0
        players = [p1, p2, p3]
        result = merge_sort(players, key=lambda p: -p.value_score)  # Negative for descending
        self.assertEqual([p.value_score for p in result], [30.0, 20.0, 10.0])
    
    def test_stability(self):
        """Test that merge sort is stable (maintains order of equal elements)."""
        p1 = Player("A", "PG", "LAL", {})
        p1.value_score = 10.0
        p2 = Player("B", "SG", "BOS", {})
        p2.value_score = 10.0
        p3 = Player("C", "SF", "GSW", {})
        p3.value_score = 10.0
        players = [p1, p2, p3]
        result = merge_sort(players, key=lambda p: p.value_score)
        # Should maintain original order for equal values
        self.assertEqual([p.name for p in result], ["A", "B", "C"])
    
    def test_large_list(self):
        """Test sorting large list."""
        players = []
        for i in range(50):
            p = Player(f"Player {i}", "PG", "LAL", {})
            p.value_score = float(100 - i)
            players.append(p)
        result = merge_sort(players, key=lambda p: p.value_score)
        self.assertEqual(len(result), 50)
        # First element should be 100 - 49 = 51.0 (lowest value)
        self.assertEqual(result[0].value_score, 51.0)
        # Last element should be 100 - 0 = 100.0 (highest value)
        self.assertEqual(result[49].value_score, 100.0)


class TestDraftAnalyzer(unittest.TestCase):
    """Test cases for DraftAnalyzer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.analyzer = DraftAnalyzer()
        self.sample_players = [
            {
                "name": "Player A",
                "position": "PG",
                "team": "LAL",
                "stats": {"pts": 25.0, "reb": 5.0, "ast": 8.0, "stl": 1.5,
                         "blk": 0.3, "tpm": 3.0, "fg_pct": 0.480, "ft_pct": 0.850, "to": 2.5},
            },
            {
                "name": "Player B",
                "position": "SG",
                "team": "BOS",
                "stats": {"pts": 20.0, "reb": 4.0, "ast": 5.0, "stl": 1.0,
                         "blk": 0.2, "tpm": 2.5, "fg_pct": 0.450, "ft_pct": 0.800, "to": 2.0},
            },
            {
                "name": "Player C",
                "position": "C",
                "team": "GSW",
                "stats": {"pts": 18.0, "reb": 12.0, "ast": 2.0, "stl": 0.8,
                         "blk": 2.0, "tpm": 0.5, "fg_pct": 0.550, "ft_pct": 0.750, "to": 2.2},
            },
        ]
    
    def test_import_players(self):
        """Test importing players from list."""
        self.analyzer.import_players(self.sample_players)
        self.assertEqual(self.analyzer.get_available_count(), 3)
    
    def test_value_formula(self):
        """Test value score calculation."""
        stats = {"pts": 20.0, "reb": 5.0, "ast": 5.0, "stl": 1.0, "blk": 0.5,
                "tpm": 2.0, "fg_pct": 0.450, "ft_pct": 0.750, "to": 2.0}
        value = DraftAnalyzer.value_formula(stats)
        # Should be positive value
        self.assertGreater(value, 0)
    
    def test_recommend_best_overall(self):
        """Test getting best overall player."""
        self.analyzer.import_players(self.sample_players)
        best = self.analyzer.recommend_best()
        self.assertIsNotNone(best)
        self.assertIn(best.name, ["Player A", "Player B", "Player C"])
    
    def test_recommend_best_by_position(self):
        """Test getting best player by position."""
        self.analyzer.import_players(self.sample_players)
        
        best_pg = self.analyzer.recommend_best(position_filter="PG")
        self.assertIsNotNone(best_pg)
        self.assertEqual(best_pg.position, "PG")
        
        best_c = self.analyzer.recommend_best(position_filter="C")
        self.assertIsNotNone(best_c)
        self.assertEqual(best_c.position, "C")
        
        # Test non-existent position
        best_sf = self.analyzer.recommend_best(position_filter="SF")
        self.assertIsNone(best_sf)
    
    def test_rankings(self):
        """Test getting sorted rankings."""
        self.analyzer.import_players(self.sample_players)
        rankings = self.analyzer.rankings()
        
        self.assertEqual(len(rankings), 3)
        # Should be sorted descending by value
        for i in range(len(rankings) - 1):
            self.assertGreaterEqual(rankings[i].value_score, rankings[i + 1].value_score)
    
    def test_draft_player(self):
        """Test drafting a player."""
        self.analyzer.import_players(self.sample_players)
        initial_count = self.analyzer.get_available_count()
        
        drafted = self.analyzer.draft_player("Player A")
        self.assertIsNotNone(drafted)
        self.assertEqual(drafted.name, "Player A")
        self.assertEqual(self.analyzer.get_available_count(), initial_count - 1)
        
        # Player should no longer be available
        self.assertIsNone(self.analyzer.db.get("Player A"))
    
    def test_draft_nonexistent_player(self):
        """Test drafting a player that doesn't exist."""
        self.analyzer.import_players(self.sample_players)
        drafted = self.analyzer.draft_player("Nonexistent")
        self.assertIsNone(drafted)
    
    def test_team_composition(self):
        """Test getting team composition."""
        self.analyzer.import_players(self.sample_players)
        self.analyzer.draft_player("Player A")  # PG
        self.analyzer.draft_player("Player C")  # C
        
        composition = self.analyzer.get_team_composition()
        self.assertEqual(composition.get("PG", 0), 1)
        self.assertEqual(composition.get("C", 0), 1)
        self.assertEqual(composition.get("SG", 0), 0)
    
    def test_positional_scarcity(self):
        """Test getting positional scarcity."""
        self.analyzer.import_players(self.sample_players)
        scarcity = self.analyzer.get_positional_scarcity()
        
        self.assertEqual(scarcity.get("PG", 0), 1)
        self.assertEqual(scarcity.get("SG", 0), 1)
        self.assertEqual(scarcity.get("C", 0), 1)
    
    def test_team_value(self):
        """Test calculating team value."""
        self.analyzer.import_players(self.sample_players)
        self.analyzer.draft_player("Player A")
        self.analyzer.draft_player("Player B")
        
        team_value = self.analyzer.get_team_value()
        self.assertGreater(team_value, 0)
    
    def test_reset_draft(self):
        """Test resetting the draft."""
        self.analyzer.import_players(self.sample_players)
        self.analyzer.draft_player("Player A")
        self.assertEqual(len(self.analyzer.drafted_players), 1)
        
        self.analyzer.reset_draft()
        self.assertEqual(len(self.analyzer.drafted_players), 0)


class TestIntegration(unittest.TestCase):
    """Integration tests for complete workflow."""
    
    def test_full_draft_workflow(self):
        """Test complete draft workflow."""
        analyzer = DraftAnalyzer()
        
        # Import players
        players = [
            {
                "name": "Star Player",
                "position": "PG",
                "team": "LAL",
                "stats": {"pts": 30.0, "reb": 5.0, "ast": 8.0, "stl": 1.5,
                         "blk": 0.3, "tpm": 3.5, "fg_pct": 0.500, "ft_pct": 0.900, "to": 2.0},
            },
            {
                "name": "Role Player",
                "position": "SG",
                "team": "BOS",
                "stats": {"pts": 15.0, "reb": 4.0, "ast": 3.0, "stl": 0.8,
                         "blk": 0.2, "tpm": 2.0, "fg_pct": 0.450, "ft_pct": 0.800, "to": 1.5},
            },
        ]
        analyzer.import_players(players)
        
        # Get rankings
        rankings = analyzer.rankings()
        self.assertEqual(len(rankings), 2)
        
        # Draft best player
        best = analyzer.recommend_best()
        self.assertIsNotNone(best)
        drafted = analyzer.draft_player(best.name)
        self.assertIsNotNone(drafted)
        
        # Check team composition
        composition = analyzer.get_team_composition()
        self.assertEqual(len(composition), 1)
        
        # Check remaining players
        remaining = analyzer.get_available_count()
        self.assertEqual(remaining, 1)


if __name__ == "__main__":
    # Run all tests
    unittest.main(verbosity=2)

