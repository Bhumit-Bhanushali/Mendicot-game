import random
from enum import Enum
from typing import List, Tuple, Optional, Dict

class Suit(Enum):
    HEARTS = "♥"
    DIAMONDS = "♦"
    CLUBS = "♣"
    SPADES = "♠"

class Card:
    def __init__(self, suit: Suit, value: int):
        self.suit = suit
        self.value = value  # 1=Ace, 11=Jack, 12=Queen, 13=King, 10=Ten

    def __str__(self):
        if self.value == 1:
            return f"A{self.suit.value}"
        elif self.value == 11:
            return f"J{self.suit.value}"
        elif self.value == 12:
            return f"Q{self.suit.value}"
        elif self.value == 13:
            return f"K{self.suit.value}"
        else:
            return f"{self.value}{self.suit.value}"

    def __repr__(self):
        return str(self)

class Player:
    def __init__(self, name: str, team: int):
        self.name = name
        self.team = team
        self.hand = []
        self.tricks_won = 0

    def add_card(self, card: Card):
        self.hand.append(card)

    def remove_card(self, card: Card):
        if card in self.hand:
            self.hand.remove(card)
            return card
        return None

    def has_suit(self, suit: Suit) -> bool:
        return any(card.suit == suit for card in self.hand)

    def get_cards_of_suit(self, suit: Suit) -> List[Card]:
        return [card for card in self.hand if card.suit == suit]

    def __str__(self):
        return f"{self.name} (Team {self.team})"

class MendicotGame:
    def __init__(self):
        self.players = []
        self.deck = []
        self.trump_suit = None
        self.trump_card = None
        self.trump_revealed = False
        self.current_trick = []
        self.tricks_played = 0
        self.team_tens = {1: 0, 2: 0}  # Count of tens captured by each team
        self.team_tricks = {1: 0, 2: 0}  # Count of tricks won by each team
        self.game_over = False
        self.winner = None
        self.win_type = None

    def create_deck(self):
        """Create a standard 52-card deck"""
        self.deck = []
        for suit in Suit:
            for value in range(1, 14):
                self.deck.append(Card(suit, value))
        random.shuffle(self.deck)

    def setup_players(self, names: List[str]):
        """Setup 4 players in 2 teams"""
        if len(names) != 4:
            names = [f"Player {i+1}" for i in range(4)]

        self.players = [
            Player(names[0], 1),  # Team 1
            Player(names[1], 2),  # Team 2
            Player(names[2], 1),  # Team 1
            Player(names[3], 2)   # Team 2
        ]

    def deal_cards(self, dealer_index: int):
        """Deal 13 cards to each player (5 first, then 4, then 4)"""
        self.create_deck()

        # First batch: 5 cards to each player
        for _ in range(5):
            for player in self.players:
                player.add_card(self.deck.pop())

        # Second and third batches: 4 cards each
        for _ in range(2):
            for _ in range(4):
                for player in self.players:
                    player.add_card(self.deck.pop())

    def choose_trump(self, trump_chooser_index: int, card_index: int):
        """Player chooses trump card from their hand"""
        player = self.players[trump_chooser_index]
        if 0 <= card_index < len(player.hand):
            self.trump_card = player.hand[card_index]
            self.trump_suit = self.trump_card.suit
            print(f"{player.name} has chosen trump (hidden)")
            return True
        return False

    def reveal_trump(self):
        """Reveal the trump card and suit"""
        if not self.trump_revealed and self.trump_card:
            self.trump_revealed = True
            print(f"Trump revealed: {self.trump_card} - {self.trump_suit.name} is trump!")
            return True
        return False

    def play_card(self, player_index: int, card_index: int) -> bool:
        """Player plays a card to the current trick"""
        player = self.players[player_index]
        if 0 <= card_index < len(player.hand):
            card = player.hand[card_index]

            # Check if player must follow suit
            if len(self.current_trick) > 0:
                led_suit = self.current_trick[0][1].suit
                if player.has_suit(led_suit) and card.suit != led_suit:
                    print(f"You must follow suit ({led_suit.name})")
                    return False

            played_card = player.remove_card(card)
            self.current_trick.append((player, played_card))
            print(f"{player.name} plays {played_card}")
            return True
        return False

    def evaluate_trick(self) -> Player:
        """Determine winner of current trick"""
        if len(self.current_trick) != 4:
            return None

        led_suit = self.current_trick[0][1].suit
        winner = self.current_trick[0]

        for player, card in self.current_trick:
            # Trump cards beat non-trump cards
            if self.trump_revealed and card.suit == self.trump_suit and winner[1].suit != self.trump_suit:
                winner = (player, card)
            elif self.trump_revealed and card.suit == self.trump_suit and winner[1].suit == self.trump_suit:
                # Both trump cards, higher value wins
                if card.value > winner[1].value:
                    winner = (player, card)
            elif card.suit != self.trump_suit and winner[1].suit != self.trump_suit:
                # No trump cards, follow suit rules
                if card.suit == led_suit and winner[1].suit == led_suit:
                    if card.value > winner[1].value:
                        winner = (player, card)
                elif card.suit == led_suit and winner[1].suit != led_suit:
                    winner = (player, card)

        return winner[0]

    def complete_trick(self):
        """Complete the current trick and update scores"""
        winner = self.evaluate_trick()
        if winner:
            winner.tricks_won += 1
            self.team_tricks[winner.team] += 1

            # Count tens captured
            for _, card in self.current_trick:
                if card.value == 10:
                    self.team_tens[winner.team] += 1

            print(f"{winner.name} wins the trick!")
            print(f"Team scores - Team 1: {self.team_tricks[1]} tricks, {self.team_tens[1]} tens | Team 2: {self.team_tricks[2]} tricks, {self.team_tens[2]} tens")

            self.current_trick = []
            self.tricks_played += 1

            # Check for game end conditions
            if self.tricks_played == 13:
                self.check_game_end()

            return winner
        return None

    def check_game_end(self):
        """Check if game has ended and determine winner"""
        self.game_over = True

        # Check for Whitewash (one team wins all 13 tricks)
        if self.team_tricks[1] == 13:
            self.winner = 1
            self.win_type = "Whitewash"
        elif self.team_tricks[2] == 13:
            self.winner = 2
            self.win_type = "Whitewash"
        # Check for Mendicot (one team gets all 4 tens)
        elif self.team_tens[1] == 4:
            self.winner = 1
            self.win_type = "Mendicot"
        elif self.team_tens[2] == 4:
            self.winner = 2
            self.win_type = "Mendicot"
        # Check for 3+ tens
        elif self.team_tens[1] >= 3:
            self.winner = 1
            self.win_type = "3+ Tens"
        elif self.team_tens[2] >= 3:
            self.winner = 2
            self.win_type = "3+ Tens"
        # Both teams have 2 tens, winner determined by trick majority
        else:
            if self.team_tricks[1] > self.team_tricks[2]:
                self.winner = 1
                self.win_type = "Trick Majority"
            else:
                self.winner = 2
                self.win_type = "Trick Majority"

    def display_hand(self, player_index: int):
        """Display a player's hand"""
        player = self.players[player_index]
        print(f"\n{player.name}'s hand:")
        for i, card in enumerate(player.hand):
            print(f"{i}: {card}")

    def display_game_state(self):
        """Display current game state"""
        print(f"\nTricks played: {self.tricks_played}/13")
        print(f"Team 1: {self.team_tricks[1]} tricks, {self.team_tens[1]} tens")
        print(f"Team 2: {self.team_tricks[2]} tricks, {self.team_tens[2]} tens")
        if self.trump_revealed:
            print(f"Trump suit: {self.trump_suit.name}")
        else:
            print("Trump suit: Hidden")

    def get_valid_cards(self, player_index: int) -> List[int]:
        """Get list of valid card indices a player can play"""
        player = self.players[player_index]
        valid_indices = []

        if len(self.current_trick) == 0:
            # Can play any card if leading
            return list(range(len(player.hand)))

        led_suit = self.current_trick[0][1].suit

        for i, card in enumerate(player.hand):
            if card.suit == led_suit:
                valid_indices.append(i)

        # If no cards of led suit, can play any card
        if not valid_indices:
            valid_indices = list(range(len(player.hand)))

        return valid_indices

def play_mendicot():
    """Main game loop"""
    game = MendicotGame()

    print("=== WELCOME TO MENDICOT ===")
    print("A 4-player trick-taking card game")
    print("Teams: Player 1 & Player 3 vs Player 2 & Player 4")

    # Setup players
    player_names = []
    for i in range(4):
        name = input(f"Enter name for Player {i+1} (or press Enter for default): ").strip()
        if not name:
            name = f"Player {i+1}"
        player_names.append(name)

    game.setup_players(player_names)

    # Deal cards (dealer is player 0, trump chooser is player 1 - to the right of dealer)
    dealer_index = 0
    trump_chooser_index = 1

    game.deal_cards(dealer_index)
    print(f"\n{game.players[dealer_index].name} is the dealer.")
    print(f"{game.players[trump_chooser_index].name} will choose trump.")

    # Trump selection
    game.display_hand(trump_chooser_index)
    while True:
        try:
            trump_card_index = int(input("Choose trump card index: "))
            if game.choose_trump(trump_chooser_index, trump_card_index):
                break
            else:
                print("Invalid card index!")
        except ValueError:
            print("Please enter a valid number!")

    # Game play
    current_player = trump_chooser_index  # Trump chooser starts

    while not game.game_over:
        print(f"\n{'='*50}")
        game.display_game_state()

        if len(game.current_trick) == 0:
            print(f"\nTrick {game.tricks_played + 1}")

        print(f"\nCurrent trick: {[f'{p.name}:{c}' for p, c in game.current_trick]}")
        print(f"\n{game.players[current_player].name}'s turn")

        game.display_hand(current_player)
        valid_cards = game.get_valid_cards(current_player)
        print(f"Valid cards: {valid_cards}")

        # Option to reveal trump
        if not game.trump_revealed:
            reveal = input("Reveal trump? (y/n): ").lower().strip()
            if reveal == 'y':
                game.reveal_trump()

        # Play card
        while True:
            try:
                card_index = int(input("Choose card index to play: "))
                if card_index in valid_cards:
                    if game.play_card(current_player, card_index):
                        break
                else:
                    print(f"Invalid choice! Valid options: {valid_cards}")
            except ValueError:
                print("Please enter a valid number!")

        # Move to next player
        current_player = (current_player + 1) % 4

        # Complete trick when all 4 cards played
        if len(game.current_trick) == 4:
            trick_winner = game.complete_trick()
            if trick_winner and not game.game_over:
                current_player = game.players.index(trick_winner)
                input("Press Enter to continue to next trick...")

    # Game end
    print(f"\n{'='*50}")
    print("GAME OVER!")
    print(f"Winner: Team {game.winner} ({game.win_type})")
    print(f"Final Score:")
    print(f"Team 1: {game.team_tricks[1]} tricks, {game.team_tens[1]} tens")
    print(f"Team 2: {game.team_tricks[2]} tricks, {game.team_tens[2]} tens")

    team1_players = [p.name for p in game.players if p.team == 1]
    team2_players = [p.name for p in game.players if p.team == 2]

    if game.winner == 1:
        print(f"Congratulations to {' and '.join(team1_players)}!")
    else:
        print(f"Congratulations to {' and '.join(team2_players)}!")

if __name__ == "__main__":
    play_mendicot()