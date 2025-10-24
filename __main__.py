import random


class Player:
    def __init__(self):
        self.shield = False

    def reset(self):
        self.shield = False

    def give_shield(self):
        self.shield = True

    def vote(self, players):
        """Return a random vote from the list of players (excluding self)"""
        eligible = [p for p in players if p != self]
        return random.choice(eligible) if eligible else None


class TrueRandomTraitor(Player):
    def __init__(self):
        super().__init__()
        self.faithful = False

    def vote(self, players):
        """Select randomly including themselves"""
        return random.choice(players)


class TrueRandomFaithful(Player):
    def __init__(self):
        super().__init__()
        self.faithful = True

    def vote(self, players):
        """Select randomly including themselves"""
        return random.choice(players)


class Game:
    def __init__(self, shields=2):
        self.players = []
        self.num_shields = shields
        self.eliminated = []  # List of dicts: {'player': Player, 'method': 'Murdered'/'Banished'}

    def add_player(self, player: Player):
        self.players.append(player)

    def _reset_shields(self):
        """Reset all shields"""
        for player in self.players:
            player.reset()

    def _assign_shields(self):
        """Randomly assign shields to players"""
        if len(self.players) >= self.num_shields:
            shielded = random.sample(self.players, self.num_shields)
            for player in shielded:
                player.give_shield()

    def _traitor_murder(self):
        """Traitors murder a faithful without a shield"""
        # Get all faithfuls without shields
        vulnerable = [p for p in self.players if p.faithful and not p.shield]
        
        if vulnerable:
            victim = random.choice(vulnerable)
            self.players.remove(victim)
            self.eliminated.append({'player': victim, 'method': 'Murdered'})
            return victim
        return None

    def _conduct_vote(self, eligible_players=None):
        """Conduct a vote among players, returns the player with most votes"""
        if eligible_players is None:
            eligible_players = self.players
        
        # Collect votes
        votes = {}
        for voter in self.players:
            vote = voter.vote(eligible_players)
            if vote:
                votes[vote] = votes.get(vote, 0) + 1
        
        if not votes:
            return None
        
        # Find max votes
        max_votes = max(votes.values())
        tied_players = [p for p, v in votes.items() if v == max_votes]
        
        # If tie, vote again among tied players
        if len(tied_players) > 1:
            return self._conduct_vote(tied_players)
        
        return tied_players[0]

    def _check_game_over(self):
        """Check if game is over, return True if over"""
        num_traitors = sum(1 for p in self.players if not p.faithful)
        num_faithfuls = sum(1 for p in self.players if p.faithful)
        
        # Faithfuls win if all traitors eliminated
        if num_traitors == 0:
            return True
        
        # Traitors win if they equal or outnumber faithfuls
        if num_faithfuls <= num_traitors:
            return True
        
        return False

    def _step(self):
        """Execute one round of the game"""
        # Night phase: shields and murder
        self._reset_shields()
        self._assign_shields()
        self._traitor_murder()
        
        # Check if game over after murder
        if self._check_game_over():
            return True
        
        # Day phase: voting
        voted_player = self._conduct_vote()
        if voted_player:
            self.players.remove(voted_player)
            self.eliminated.append({'player': voted_player, 'method': 'Banished'})
        
        # Check if game over after vote
        return self._check_game_over()

    def run(self):
        """Run the game until completion"""
        while not self._check_game_over():
            game_over = self._step()
            if game_over:
                break
        
        return self.get_result()

    def get_result(self):
        """Return the game result"""
        num_traitors = sum(1 for p in self.players if not p.faithful)
        num_faithfuls = sum(1 for p in self.players if p.faithful)
        
        return {
            'faithfuls_won': num_traitors == 0,
            'traitors_won': num_faithfuls <= num_traitors,
            'remaining_faithfuls': num_faithfuls,
            'remaining_traitors': num_traitors,
            'eliminated': self.eliminated
        }


def monte_carlo_simulation(num_simulations=10000, num_faithfuls=15, num_traitors=3, shields=2):
    """Run Monte Carlo simulation of the game"""
    faithfuls_wins = 0
    traitors_wins = 0
    
    for i in range(num_simulations):
        game = Game(shields=shields)
        
        # Add players
        for _ in range(num_faithfuls):
            game.add_player(TrueRandomFaithful())
        for _ in range(num_traitors):
            game.add_player(TrueRandomTraitor())
        
        result = game.run()
        
        if result['faithfuls_won']:
            faithfuls_wins += 1
        if result['traitors_won']:
            traitors_wins += 1
        
        # Progress indicator
        if (i + 1) % 1000 == 0:
            print(f"Completed {i + 1}/{num_simulations} simulations...")
    
    return {
        'total_simulations': num_simulations,
        'faithfuls_wins': faithfuls_wins,
        'traitors_wins': traitors_wins,
        'faithfuls_win_rate': faithfuls_wins / num_simulations,
        'traitors_win_rate': traitors_wins / num_simulations
    }


# Run Monte Carlo simulation
if __name__ == "__main__":
    print("Running Monte Carlo simulation...")
    print("=" * 50)
    
    results = monte_carlo_simulation(num_simulations=10000, num_faithfuls=15, num_traitors=3, shields=2)
    
    print("\n" + "=" * 50)
    print("SIMULATION RESULTS")
    print("=" * 50)
    print(f"Total simulations: {results['total_simulations']}")
    print(f"\nFaithfuls wins: {results['faithfuls_wins']} ({results['faithfuls_win_rate']:.2%})")
    print(f"Traitors wins: {results['traitors_wins']} ({results['traitors_win_rate']:.2%})")
    print("=" * 50)