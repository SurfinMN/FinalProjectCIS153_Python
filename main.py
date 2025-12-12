"""
Fantasy Draft Assistant - NBA
Main GUI application for managing fantasy basketball drafts.

This application provides:
- Dynamic player rankings using Priority Queue (Heap)
- O(1) player lookups using HashMap
- Comprehensive sorting using Merge Sort
- Real-time draft simulation and team analysis
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, List, Optional

from analyzer import DraftAnalyzer


# --- Sample seed data with top NBA stars ---
def sample_players() -> List[Dict]:
    """
    Initialize application with sample NBA player data.
    
    Returns:
        List of player dictionaries with name, position, team, and stats
    """
    return [
        {
            "name": "Nikola Jokic",
            "position": "C",
            "team": "DEN",
            "stats": {
                "pts": 26.4,
                "reb": 12.4,
                "ast": 9.0,
                "stl": 1.4,
                "blk": 0.9,
                "tpm": 1.1,
                "fg_pct": 0.582,
                "ft_pct": 0.816,
                "to": 3.1,
            },
        },
        {
            "name": "Luka Doncic",
            "position": "PG",
            "team": "DAL",
            "stats": {
                "pts": 33.9,
                "reb": 9.2,
                "ast": 9.8,
                "stl": 1.4,
                "blk": 0.5,
                "tpm": 4.1,
                "fg_pct": 0.498,
                "ft_pct": 0.788,
                "to": 4.2,
            },
        },
        {
            "name": "Shai Gilgeous-Alexander",
            "position": "PG",
            "team": "OKC",
            "stats": {
                "pts": 30.1,
                "reb": 5.5,
                "ast": 6.2,
                "stl": 2.0,
                "blk": 0.9,
                "tpm": 1.1,
                "fg_pct": 0.538,
                "ft_pct": 0.869,
                "to": 2.3,
            },
        },
        {
            "name": "Giannis Antetokounmpo",
            "position": "PF",
            "team": "MIL",
            "stats": {
                "pts": 30.8,
                "reb": 11.5,
                "ast": 6.5,
                "stl": 1.2,
                "blk": 1.2,
                "tpm": 0.4,
                "fg_pct": 0.616,
                "ft_pct": 0.653,
                "to": 3.4,
            },
        },
        {
            "name": "Jayson Tatum",
            "position": "SF",
            "team": "BOS",
            "stats": {
                "pts": 27.1,
                "reb": 8.1,
                "ast": 4.8,
                "stl": 1.0,
                "blk": 0.7,
                "tpm": 3.1,
                "fg_pct": 0.476,
                "ft_pct": 0.833,
                "to": 2.7,
            },
        },
        {
            "name": "Joel Embiid",
            "position": "C",
            "team": "PHI",
            "stats": {
                "pts": 34.7,
                "reb": 11.0,
                "ast": 5.6,
                "stl": 1.2,
                "blk": 1.7,
                "tpm": 1.2,
                "fg_pct": 0.529,
                "ft_pct": 0.887,
                "to": 3.5,
            },
        },
        {
            "name": "Stephen Curry",
            "position": "PG",
            "team": "GSW",
            "stats": {
                "pts": 26.4,
                "reb": 4.5,
                "ast": 5.1,
                "stl": 0.7,
                "blk": 0.4,
                "tpm": 4.8,
                "fg_pct": 0.453,
                "ft_pct": 0.926,
                "to": 3.0,
            },
        },
        {
            "name": "Kevin Durant",
            "position": "PF",
            "team": "PHX",
            "stats": {
                "pts": 27.1,
                "reb": 6.7,
                "ast": 5.0,
                "stl": 0.9,
                "blk": 1.2,
                "tpm": 2.1,
                "fg_pct": 0.523,
                "ft_pct": 0.885,
                "to": 3.1,
            },
        },
        {
            "name": "Anthony Edwards",
            "position": "SG",
            "team": "MIN",
            "stats": {
                "pts": 25.9,
                "reb": 5.4,
                "ast": 5.1,
                "stl": 1.3,
                "blk": 0.5,
                "tpm": 2.6,
                "fg_pct": 0.461,
                "ft_pct": 0.836,
                "to": 3.1,
            },
        },
        {
            "name": "Devin Booker",
            "position": "SG",
            "team": "PHX",
            "stats": {
                "pts": 27.1,
                "reb": 4.5,
                "ast": 6.9,
                "stl": 0.9,
                "blk": 0.3,
                "tpm": 2.1,
                "fg_pct": 0.492,
                "ft_pct": 0.881,
                "to": 3.4,
            },
        },
    ]


class DraftApp:
    """
    Main application class for the Fantasy Draft Assistant GUI.
    
    Provides a comprehensive interface for:
    - Viewing and managing player rankings
    - Drafting players and tracking team composition
    - Analyzing team strength and positional balance
    - Adding and managing player data
    """
    
    def __init__(self, root: tk.Tk) -> None:
        """
        Initialize the application.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("Fantasy Draft Assistant - NBA")
        self.root.geometry("1400x800")
        
        # Initialize analyzer with data structures
        self.analyzer = DraftAnalyzer()
        self.analyzer.import_players(sample_players())
        
        # Current filter state
        self.current_position_filter: Optional[str] = None
        self.search_text: str = ""
        
        self._build_layout()
        self.refresh_all_displays()

    # --- UI Construction ---
    
    def _build_layout(self) -> None:
        """Build the complete GUI layout with tabbed interface."""
        # Configure root grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Create tabs
        self._build_draft_tab()
        self._build_player_details_tab()
        self._build_team_analysis_tab()
        self._build_add_player_tab()
        
        # Status bar
        self.status_bar = ttk.Label(
            self.root, text="Ready | Available Players: 0 | Drafted: 0", relief=tk.SUNKEN
        )
        self.status_bar.grid(row=1, column=0, sticky="ew")

    def _build_draft_tab(self) -> None:
        """Build the main draft board tab with rankings and controls."""
        draft_frame = ttk.Frame(self.notebook)
        self.notebook.add(draft_frame, text="Draft Board")
        draft_frame.columnconfigure(0, weight=3)
        draft_frame.columnconfigure(1, weight=2)
        draft_frame.rowconfigure(0, weight=1)
        
        # Left panel: Rankings table
        table_container = ttk.LabelFrame(draft_frame, text="Player Rankings")
        table_container.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        table_container.columnconfigure(0, weight=1)
        table_container.rowconfigure(1, weight=1)
        
        # Filter controls
        filter_frame = ttk.Frame(table_container)
        filter_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        ttk.Label(filter_frame, text="Filter:").pack(side=tk.LEFT, padx=5)
        self.position_filter = ttk.Combobox(
            filter_frame,
            values=["All", "PG", "SG", "SF", "PF", "C"],
            state="readonly",
            width=10,
        )
        self.position_filter.set("All")
        self.position_filter.pack(side=tk.LEFT, padx=5)
        self.position_filter.bind("<<ComboboxSelected>>", self._on_filter_change)
        
        ttk.Label(filter_frame, text="Search:").pack(side=tk.LEFT, padx=(10, 5))
        self.search_entry = ttk.Entry(filter_frame, width=20)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind("<KeyRelease>", self._on_search_change)
        
        ttk.Button(filter_frame, text="Clear", command=self._clear_filters).pack(side=tk.LEFT, padx=5)
        
        # Rankings table
        columns = ("rank", "name", "pos", "team", "pts", "reb", "ast", "value")
        self.tree = ttk.Treeview(
            table_container, columns=columns, show="headings", selectmode="browse", height=20
        )
        
        # Configure columns
        col_configs = [
            ("rank", "Rank", 50),
            ("name", "Player", 200),
            ("pos", "Pos", 50),
            ("team", "Team", 60),
            ("pts", "PTS", 60),
            ("reb", "REB", 60),
            ("ast", "AST", 60),
            ("value", "Value", 80),
        ]
        for col, heading, width in col_configs:
            self.tree.heading(col, text=heading, command=lambda c=col: self._sort_by_column(c))
            self.tree.column(col, width=width, anchor=tk.CENTER)
        
        # Scrollbars
        v_scroll = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        h_scroll = ttk.Scrollbar(table_container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.tree.grid(row=1, column=0, sticky="nsew")
        v_scroll.grid(row=1, column=1, sticky="ns")
        h_scroll.grid(row=2, column=0, sticky="ew")
        
        # Right panel: Controls and recommendations
        controls_panel = ttk.LabelFrame(draft_frame, text="Draft Controls")
        controls_panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        controls_panel.columnconfigure(0, weight=1)
        
        # Recommendation display
        rec_frame = ttk.LabelFrame(controls_panel, text="Recommendations")
        rec_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        rec_frame.columnconfigure(0, weight=1)
        
        self.recommend_label = ttk.Label(
            rec_frame, text="Best Available: None", wraplength=250, justify=tk.LEFT
        )
        self.recommend_label.grid(row=0, column=0, sticky="w", padx=5, pady=5)
        
        # Position-specific recommendations
        pos_frame = ttk.Frame(rec_frame)
        pos_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        
        positions = ["PG", "SG", "SF", "PF", "C"]
        for i, pos in enumerate(positions):
            btn = ttk.Button(
                pos_frame,
                text=f"Best {pos}",
                command=lambda p=pos: self._show_position_recommendation(p),
                width=10,
            )
            btn.grid(row=i // 3, column=i % 3, padx=2, pady=2, sticky="ew")
        
        # Draft actions
        action_frame = ttk.LabelFrame(controls_panel, text="Actions")
        action_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        action_frame.columnconfigure(0, weight=1)
        
        ttk.Button(
            action_frame, text="Draft Selected Player", command=self.handle_draft
        ).grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        ttk.Button(
            action_frame, text="Draft Best Available", command=self._draft_best_available
        ).grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        
        ttk.Button(
            action_frame, text="Reset Draft", command=self._reset_draft
        ).grid(row=2, column=0, sticky="ew", padx=5, pady=5)
        
        # Drafted players list
        drafted_frame = ttk.LabelFrame(controls_panel, text="Drafted Players")
        drafted_frame.grid(row=2, column=0, sticky="nsew", padx=5, pady=5)
        drafted_frame.columnconfigure(0, weight=1)
        drafted_frame.rowconfigure(0, weight=1)
        
        self.draft_list = tk.Listbox(drafted_frame, height=8)
        self.draft_list.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        draft_scroll = ttk.Scrollbar(drafted_frame, orient="vertical", command=self.draft_list.yview)
        self.draft_list.configure(yscrollcommand=draft_scroll.set)
        draft_scroll.grid(row=0, column=1, sticky="ns")
        
        # Update best recommendation
        self._update_best_recommendation()

    def _build_player_details_tab(self) -> None:
        """Build tab showing detailed player information."""
        details_frame = ttk.Frame(self.notebook)
        self.notebook.add(details_frame, text="Player Details")
        details_frame.columnconfigure(0, weight=1)
        details_frame.rowconfigure(1, weight=1)
        
        # Player selection
        select_frame = ttk.Frame(details_frame)
        select_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        ttk.Label(select_frame, text="Select Player:").pack(side=tk.LEFT, padx=5)
        self.player_select = ttk.Combobox(select_frame, state="readonly", width=30)
        self.player_select.pack(side=tk.LEFT, padx=5)
        self.player_select.bind("<<ComboboxSelected>>", self._on_player_select)
        
        ttk.Button(select_frame, text="Refresh", command=self._refresh_player_list).pack(
            side=tk.LEFT, padx=5
        )
        
        # Details display
        self.details_text = tk.Text(details_frame, wrap=tk.WORD, height=25, font=("Courier", 10))
        self.details_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
        details_scroll = ttk.Scrollbar(details_frame, orient="vertical", command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=details_scroll.set)
        details_scroll.grid(row=1, column=1, sticky="ns")
        
        self._refresh_player_list()

    def _build_team_analysis_tab(self) -> None:
        """Build tab showing team composition and analytics."""
        analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(analysis_frame, text="Team Analysis")
        analysis_frame.columnconfigure(0, weight=1)
        analysis_frame.rowconfigure(0, weight=1)
        
        # Create scrollable frame
        canvas = tk.Canvas(analysis_frame)
        scrollbar = ttk.Scrollbar(analysis_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Team composition
        comp_frame = ttk.LabelFrame(scrollable_frame, text="Team Composition")
        comp_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        comp_frame.columnconfigure(0, weight=1)
        
        self.composition_text = tk.Text(comp_frame, height=8, wrap=tk.WORD)
        self.composition_text.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        # Positional scarcity
        scarcity_frame = ttk.LabelFrame(scrollable_frame, text="Positional Scarcity (Available)")
        scarcity_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=10)
        scarcity_frame.columnconfigure(0, weight=1)
        
        self.scarcity_text = tk.Text(scarcity_frame, height=8, wrap=tk.WORD)
        self.scarcity_text.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        # Team value
        value_frame = ttk.LabelFrame(scrollable_frame, text="Team Value Analysis")
        value_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
        value_frame.columnconfigure(0, weight=1)
        
        self.value_text = tk.Text(value_frame, height=6, wrap=tk.WORD)
        self.value_text.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def _build_add_player_tab(self) -> None:
        """Build tab for adding new players with comprehensive form."""
        add_frame = ttk.Frame(self.notebook)
        self.notebook.add(add_frame, text="Add Player")
        add_frame.columnconfigure(1, weight=1)
        
        # Player information
        info_frame = ttk.LabelFrame(add_frame, text="Player Information")
        info_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=10)
        info_frame.columnconfigure(1, weight=1)
        
        row = 0
        ttk.Label(info_frame, text="Name *:").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        self.name_entry = ttk.Entry(info_frame)
        self.name_entry.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        
        row += 1
        ttk.Label(info_frame, text="Position *:").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        self.position_entry = ttk.Combobox(
            info_frame, values=["PG", "SG", "SF", "PF", "C"], state="readonly", width=10
        )
        self.position_entry.grid(row=row, column=1, sticky="w", padx=5, pady=5)
        
        row += 1
        ttk.Label(info_frame, text="Team *:").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        self.team_entry = ttk.Entry(info_frame, width=10)
        self.team_entry.grid(row=row, column=1, sticky="w", padx=5, pady=5)
        
        # Statistics
        stats_frame = ttk.LabelFrame(add_frame, text="Statistics (per game averages)")
        stats_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=10)
        stats_frame.columnconfigure(1, weight=1)
        
        self.stat_entries: Dict[str, ttk.Entry] = {}
        stats_labels = [
            ("pts", "Points (PTS) *:"),
            ("reb", "Rebounds (REB) *:"),
            ("ast", "Assists (AST) *:"),
            ("stl", "Steals (STL) *:"),
            ("blk", "Blocks (BLK) *:"),
            ("tpm", "3-Pointers Made (TPM) *:"),
            ("fg_pct", "Field Goal % (0.0-1.0) *:"),
            ("ft_pct", "Free Throw % (0.0-1.0) *:"),
            ("to", "Turnovers (TO) *:"),
        ]
        
        for idx, (key, label) in enumerate(stats_labels):
            ttk.Label(stats_frame, text=label).grid(
                row=idx, column=0, sticky="w", padx=5, pady=2
            )
            entry = ttk.Entry(stats_frame)
            entry.grid(row=idx, column=1, sticky="ew", padx=5, pady=2)
            self.stat_entries[key] = entry
        
        # Buttons
        button_frame = ttk.Frame(add_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Add Player", command=self.handle_add_player).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(button_frame, text="Clear Form", command=self._clear_form).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Load from File", command=self._load_from_file).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(button_frame, text="Export to File", command=self._export_to_file).pack(
            side=tk.LEFT, padx=5
        )

    # --- Event Handlers ---
    
    def _on_filter_change(self, event: Optional[tk.Event] = None) -> None:
        """Handle position filter change."""
        filter_val = self.position_filter.get()
        self.current_position_filter = None if filter_val == "All" else filter_val
        self.refresh_rankings()
    
    def _on_search_change(self, event: Optional[tk.Event] = None) -> None:
        """Handle search text change."""
        self.search_text = self.search_entry.get().lower()
        self.refresh_rankings()
    
    def _clear_filters(self) -> None:
        """Clear all filters and search."""
        self.position_filter.set("All")
        self.current_position_filter = None
        self.search_entry.delete(0, tk.END)
        self.search_text = ""
        self.refresh_rankings()
    
    def _sort_by_column(self, column: str) -> None:
        """Sort table by selected column (placeholder for future enhancement)."""
        # This would require additional sorting logic
        pass
    
    def _show_position_recommendation(self, position: str) -> None:
        """Show recommendation for specific position."""
        player = self.analyzer.recommend_best(position_filter=position)
        if player:
            text = f"Best {position}: {player.name} ({player.team}) - Value: {player.value_score:.2f}"
            self.recommend_label.config(text=text)
        else:
            self.recommend_label.config(text=f"No {position} players available")
    
    def _update_best_recommendation(self) -> None:
        """Update best overall recommendation."""
        player = self.analyzer.recommend_best()
        if player:
            text = f"Best Available: {player.name} ({player.position}, {player.team}) - Value: {player.value_score:.2f}"
            self.recommend_label.config(text=text)
        else:
            self.recommend_label.config(text="No players available")
    
    def _draft_best_available(self) -> None:
        """Draft the best available player automatically."""
        player = self.analyzer.recommend_best()
        if player:
            self.analyzer.draft_player(player.name)
            self.refresh_all_displays()
            messagebox.showinfo("Draft", f"Drafted {player.name}!")
        else:
            messagebox.showwarning("Draft", "No players available to draft")
    
    def _reset_draft(self) -> None:
        """Reset the draft and reload all players."""
        if messagebox.askyesno("Reset Draft", "Reset draft and reload all players?"):
            # Reload all players
            drafted = self.analyzer.drafted_players.copy()
            self.analyzer.reset_draft()
            
            # Re-add drafted players to available pool
            for player in drafted:
                self.analyzer.ingest_player(player)
            
            self.refresh_all_displays()
            messagebox.showinfo("Reset", "Draft has been reset")
    
    def _on_player_select(self, event: Optional[tk.Event] = None) -> None:
        """Display details for selected player."""
        name = self.player_select.get()
        if not name:
            return
        
        player = self.analyzer.db.get(name)
        if not player:
            return
        
        # Format player details
        details = f"PLAYER DETAILS\n{'='*50}\n\n"
        details += f"Name: {player.name}\n"
        details += f"Position: {player.position}\n"
        details += f"Team: {player.team}\n"
        details += f"Value Score: {player.value_score:.2f}\n\n"
        details += f"STATISTICS (Per Game)\n{'-'*50}\n"
        details += f"Points: {player.stats.get('pts', 0):.1f}\n"
        details += f"Rebounds: {player.stats.get('reb', 0):.1f}\n"
        details += f"Assists: {player.stats.get('ast', 0):.1f}\n"
        details += f"Steals: {player.stats.get('stl', 0):.1f}\n"
        details += f"Blocks: {player.stats.get('blk', 0):.1f}\n"
        details += f"3-Pointers Made: {player.stats.get('tpm', 0):.1f}\n"
        details += f"Field Goal %: {player.stats.get('fg_pct', 0):.3f}\n"
        details += f"Free Throw %: {player.stats.get('ft_pct', 0):.3f}\n"
        details += f"Turnovers: {player.stats.get('to', 0):.1f}\n"
        
        self.details_text.delete(1.0, tk.END)
        self.details_text.insert(1.0, details)
    
    def _refresh_player_list(self) -> None:
        """Refresh player selection dropdown."""
        players = self.analyzer.rankings()
        names = [p.name for p in players]
        self.player_select["values"] = names
        if names:
            self.player_select.set(names[0])
            self._on_player_select()
    
    def _clear_form(self) -> None:
        """Clear the add player form."""
        self.name_entry.delete(0, tk.END)
        self.position_entry.set("")
        self.team_entry.delete(0, tk.END)
        for entry in self.stat_entries.values():
            entry.delete(0, tk.END)
    
    def _load_from_file(self) -> None:
        """Load players from JSON file."""
        filepath = filedialog.askopenfilename(
            title="Load Players", filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            try:
                import json
                with open(filepath, "r") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self.analyzer.import_players(data)
                    self.refresh_all_displays()
                    messagebox.showinfo("Success", f"Loaded {len(data)} players from file")
                else:
                    messagebox.showerror("Error", "Invalid file format")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {str(e)}")
    
    def _export_to_file(self) -> None:
        """Export players to JSON file."""
        filepath = filedialog.asksaveasfilename(
            title="Export Players",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if filepath:
            try:
                import json
                players = self.analyzer.rankings()
                data = []
                for player in players:
                    data.append(
                        {
                            "name": player.name,
                            "position": player.position,
                            "team": player.team,
                            "stats": player.stats,
                        }
                    )
                with open(filepath, "w") as f:
                    json.dump(data, f, indent=2)
                messagebox.showinfo("Success", f"Exported {len(data)} players to file")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export file: {str(e)}")

    # --- Core Actions ---
    
    def refresh_rankings(self) -> None:
        """Refresh the rankings table with current filters."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get and filter players
        players = self.analyzer.rankings()
        
        # Apply position filter
        if self.current_position_filter:
            players = [p for p in players if p.position == self.current_position_filter]
        
        # Apply search filter
        if self.search_text:
            players = [
                p
                for p in players
                if self.search_text in p.name.lower()
                or self.search_text in p.team.lower()
                or self.search_text in p.position.lower()
            ]
        
        # Populate table
        for rank, player in enumerate(players, 1):
            self.tree.insert(
                "",
                tk.END,
                iid=player.name,
                values=(
                    rank,
                    player.name,
                    player.position,
                    player.team,
                    f"{player.stats.get('pts', 0):.1f}",
                    f"{player.stats.get('reb', 0):.1f}",
                    f"{player.stats.get('ast', 0):.1f}",
                    f"{player.value_score:.2f}",
                ),
            )
        
        self._update_status_bar()
    
    def refresh_all_displays(self) -> None:
        """Refresh all UI displays."""
        self.refresh_rankings()
        self._update_best_recommendation()
        self._refresh_draft_list()
        self._refresh_team_analysis()
        self._refresh_player_list()
    
    def _refresh_draft_list(self) -> None:
        """Refresh the drafted players list."""
        self.draft_list.delete(0, tk.END)
        for player in self.analyzer.drafted_players:
            self.draft_list.insert(
                tk.END, f"{player.name} ({player.position}, {player.team}) - Value: {player.value_score:.2f}"
            )
    
    def _refresh_team_analysis(self) -> None:
        """Refresh team analysis displays."""
        # Team composition
        composition = self.analyzer.get_team_composition()
        comp_text = "Position Breakdown:\n\n"
        if composition:
            for pos, count in sorted(composition.items()):
                comp_text += f"{pos}: {count} player(s)\n"
        else:
            comp_text += "No players drafted yet.\n"
        self.composition_text.delete(1.0, tk.END)
        self.composition_text.insert(1.0, comp_text)
        
        # Positional scarcity
        scarcity = self.analyzer.get_positional_scarcity()
        scarcity_text = "Available Players by Position:\n\n"
        positions = ["PG", "SG", "SF", "PF", "C"]
        for pos in positions:
            count = scarcity.get(pos, 0)
            scarcity_text += f"{pos}: {count} available\n"
        self.scarcity_text.delete(1.0, tk.END)
        self.scarcity_text.insert(1.0, scarcity_text)
        
        # Team value
        team_value = self.analyzer.get_team_value()
        value_text = f"Total Team Value: {team_value:.2f}\n\n"
        value_text += f"Drafted Players: {len(self.analyzer.drafted_players)}\n"
        value_text += f"Available Players: {self.analyzer.get_available_count()}\n"
        if len(self.analyzer.drafted_players) > 0:
            avg_value = team_value / len(self.analyzer.drafted_players)
            value_text += f"Average Player Value: {avg_value:.2f}\n"
        self.value_text.delete(1.0, tk.END)
        self.value_text.insert(1.0, value_text)
    
    def _update_status_bar(self) -> None:
        """Update the status bar with current counts."""
        available = self.analyzer.get_available_count()
        drafted = len(self.analyzer.drafted_players)
        self.status_bar.config(
            text=f"Ready | Available Players: {available} | Drafted: {drafted}"
        )
    
    def handle_add_player(self) -> None:
        """
        Handle adding a new player with comprehensive input validation.
        
        Validates all required fields and statistics before adding player.
        """
        # Validate name
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Validation Error", "Player name is required.")
            return
        
        # Check for duplicate
        if self.analyzer.db.get(name):
            if not messagebox.askyesno(
                "Duplicate Player", f"Player '{name}' already exists. Overwrite?"
            ):
                return
        
        # Validate position
        position = self.position_entry.get().strip().upper()
        valid_positions = ["PG", "SG", "SF", "PF", "C"]
        if position not in valid_positions:
            messagebox.showerror(
                "Validation Error", f"Position must be one of: {', '.join(valid_positions)}"
            )
            return
        
        # Validate team
        team = self.team_entry.get().strip().upper()
        if not team:
            messagebox.showerror("Validation Error", "Team is required.")
            return
        if len(team) > 3:
            messagebox.showerror("Validation Error", "Team abbreviation must be 3 characters or less.")
            return
        
        # Validate and parse statistics
        stats: Dict[str, float] = {}
        stat_keys = ["pts", "reb", "ast", "stl", "blk", "tpm", "fg_pct", "ft_pct", "to"]
        
        for key in stat_keys:
            entry = self.stat_entries[key]
            value_str = entry.get().strip()
            
            if not value_str:
                messagebox.showerror("Validation Error", f"All statistics are required. Missing: {key}")
                return
            
            try:
                value = float(value_str)
            except ValueError:
                messagebox.showerror("Validation Error", f"Invalid number for {key}: {value_str}")
                return
            
            # Validate percentage fields
            if key in ["fg_pct", "ft_pct"]:
                if value < 0.0 or value > 1.0:
                    messagebox.showerror(
                        "Validation Error",
                        f"{key} must be between 0.0 and 1.0 (got {value})",
                    )
                    return
            
            # Validate non-negative fields
            if key in ["pts", "reb", "ast", "stl", "blk", "tpm"] and value < 0:
                messagebox.showerror("Validation Error", f"{key} cannot be negative (got {value})")
                return
            
            stats[key] = value
        
        # Create and add player
        player_data = {"name": name, "position": position, "team": team, "stats": stats}
        
        try:
            self.analyzer.import_players([player_data])
            self.refresh_all_displays()
            self._clear_form()
            messagebox.showinfo("Success", f"Player {name} added successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add player: {str(e)}")
    
    def handle_draft(self) -> None:
        """
        Handle drafting the selected player with validation.
        
        Validates that a player is selected and available before drafting.
        """
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Draft", "Please select a player from the rankings table.")
            return
        
        name = selection[0]
        
        # Verify player still exists
        player = self.analyzer.db.get(name)
        if not player:
            messagebox.showerror("Draft Error", f"Player '{name}' is no longer available.")
            self.refresh_rankings()
            return
        
        # Draft the player
        drafted = self.analyzer.draft_player(name)
        if drafted:
            self.refresh_all_displays()
            messagebox.showinfo("Draft", f"Successfully drafted {drafted.name}!")
        else:
            messagebox.showerror("Draft Error", f"Unable to draft {name}.")


def main() -> None:
    """
    Main entry point for the Fantasy Draft Assistant application.
    
    Initializes and runs the Tkinter GUI application.
    """
    root = tk.Tk()
    app = DraftApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
