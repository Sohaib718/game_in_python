"""
I acknowledge the use of ChatGPT (OpenAI, https://chat.openai.com/) 
to help create the initial text adventure game structure and core mechanics.
"""

import random
import time
import os

class TextAdventure:
    def __init__(self):
        self.player = {
            "name": "",
            "health": 100,
            "max_health": 100,
            "inventory": [],
            "location": "forest_entrance",
            "score": 0
        }
        
        # Game world layout
        self.locations = {
            "forest_entrance": {
                "description": "You stand at the entrance of a dark forest. Tall trees loom overhead, and a narrow path leads deeper into the woods.",
                "exits": {"north": "deep_forest", "east": "river_bank"},
                "items": ["stick"]
            },
            "deep_forest": {
                "description": "You're in the heart of the forest. The canopy blocks most sunlight, creating an eerie atmosphere.",
                "exits": {"south": "forest_entrance", "west": "abandoned_cabin"},
                "items": ["berries"]
            },
            "river_bank": {
                "description": "A clear river flows gently beside you. The water looks clean and drinkable.",
                "exits": {"west": "forest_entrance", "north": "waterfall"},
                "items": ["fishing_rod"]
            },
            "abandoned_cabin": {
                "description": "A small, weathered cabin stands before you. The door hangs slightly open.",
                "exits": {"east": "deep_forest"},
                "items": ["rusty_key"]
            },
            "waterfall": {
                "description": "A magnificent waterfall cascades into a crystal-clear pool. Behind the waterfall, you spot a dark opening.",
                "exits": {"south": "river_bank", "hidden": "secret_cave"},
                "items": ["shiny_pebble"]
            },
            "secret_cave": {
                "description": "You're in a hidden cave behind the waterfall. Ancient markings cover the walls.",
                "exits": {"back": "waterfall"},
                "items": ["treasure_chest"]
            }
        }
        
        self.game_running = True
        
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_header(self):
        """Display game header"""
        print("=" * 50)
        print("          TEXT ADVENTURE GAME")
        print("=" * 50)
        print(f"Health: {self.player['health']}/{self.player['max_health']} | Score: {self.player['score']}")
        print(f"Location: {self.player['location'].replace('_', ' ').title()}")
        print("-" * 50)
    
    def get_player_name(self):
        """Get player's name at game start"""
        self.clear_screen()
        print("Welcome to the Text Adventure Game!")
        print("Your journey begins in a mysterious forest...")
        print()
        self.player["name"] = input("What is your name, adventurer? ").strip()
        if not self.player["name"]:
            self.player["name"] = "Brave Adventurer"
    
    def describe_location(self):
        """Display current location description"""
        location = self.locations[self.player["location"]]
        print(location["description"])
        print()
        
        # Show items in location
        if location["items"]:
            print("You see: " + ", ".join(location["items"]))
        
        # Show exits
        exits = list(location["exits"].keys())
        print("Exits: " + ", ".join(exits))
        print()
    
    def get_command(self):
        """Get and process player command"""
        command = input("What would you like to do? ").lower().strip()
        return command.split()
    
    def process_command(self, words):
        """Process player command"""
        if not words:
            return
        
        verb = words[0]
        
        if verb in ["go", "move", "walk"]:
            self.move_player(words[1] if len(words) > 1 else "")
        elif verb in ["get", "take", "grab"]:
            self.take_item(words[1] if len(words) > 1 else "")
        elif verb in ["look", "examine"]:
            self.look_around()
        elif verb in ["inventory", "inv", "i"]:
            self.show_inventory()
        elif verb in ["quit", "exit"]:
            self.game_running = False
        elif verb in ["help", "h"]:
            self.show_help()
        else:
            print("I don't understand that command. Type 'help' for available commands.")
    
    def move_player(self, direction):
        """Move player to new location"""
        current_location = self.locations[self.player["location"]]
        
        if not direction:
            print("Go where?")
            return
        
        if direction in current_location["exits"]:
            new_location = current_location["exits"][direction]
            self.player["location"] = new_location
            print(f"You move {direction}.")
            time.sleep(1)
        else:
            print(f"You can't go {direction} from here.")
    
    def take_item(self, item_name):
        """Take item from current location"""
        if not item_name:
            print("Take what?")
            return
        
        location = self.locations[self.player["location"]]
        
        if item_name in location["items"]:
            location["items"].remove(item_name)
            self.player["inventory"].append(item_name)
            self.player["score"] += 10
            print(f"You take the {item_name}.")
        else:
            print(f"You don't see a {item_name} here.")
    
    def look_around(self):
        """Re-describe current location"""
        self.describe_location()
    
    def show_inventory(self):
        """Display player inventory"""
        if self.player["inventory"]:
            print("Inventory: " + ", ".join(self.player["inventory"]))
        else:
            print("Your inventory is empty.")
        print()
    
    def show_help(self):
        """Display available commands"""
        print("Available commands:")
        print("  go [direction] - Move in specified direction")
        print("  take [item] - Pick up an item")
        print("  look - Look around current location")
        print("  inventory - Show your inventory")
        print("  help - Show this help message")
        print("  quit - Exit the game")
        print()
    
    def game_loop(self):
        """Main game loop"""
        self.get_player_name()
        
        while self.game_running:
            self.clear_screen()
            self.display_header()
            self.describe_location()
            
            command_words = self.get_command()
            self.process_command(command_words)
            
            # Small delay for better gameplay flow
            time.sleep(0.5)
        
        print("Thanks for playing!")
    
    def run(self):
        """Start the game"""
        try:
            self.game_loop()
        except KeyboardInterrupt:
            print("\n\nGame interrupted. Thanks for playing!")

if __name__ == "__main__":
    game = TextAdventure()
    game.run()