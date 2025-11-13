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
            "score": 0,
            "attack": 10,
            "defense": 5
        }
        
        # Game world layout with enemies
        self.locations = {
            "forest_entrance": {
                "description": "You stand at the entrance of a dark forest. Tall trees loom overhead, and a narrow path leads deeper into the woods.",
                "exits": {"north": "deep_forest", "east": "river_bank"},
                "items": ["stick"],
                "enemy": None
            },
            "deep_forest": {
                "description": "You're in the heart of the forest. The canopy blocks most sunlight, creating an eerie atmosphere.",
                "exits": {"south": "forest_entrance", "west": "abandoned_cabin"},
                "items": ["berries"],
                "enemy": {"name": "Angry Wolf", "health": 30, "attack": 8, "defense": 3}
            },
            "river_bank": {
                "description": "A clear river flows gently beside you. The water looks clean and drinkable.",
                "exits": {"west": "forest_entrance", "north": "waterfall"},
                "items": ["fishing_rod"],
                "enemy": None
            },
            "abandoned_cabin": {
                "description": "A small, weathered cabin stands before you. The door hangs slightly open.",
                "exits": {"east": "deep_forest"},
                "items": ["rusty_key"],
                "enemy": {"name": "Giant Spider", "health": 40, "attack": 12, "defense": 5}
            },
            "waterfall": {
                "description": "A magnificent waterfall cascades into a crystal-clear pool. Behind the waterfall, you spot a dark opening.",
                "exits": {"south": "river_bank", "hidden": "secret_cave"},
                "items": ["shiny_pebble"],
                "enemy": None
            },
            "secret_cave": {
                "description": "You're in a hidden cave behind the waterfall. Ancient markings cover the walls.",
                "exits": {"back": "waterfall"},
                "items": ["treasure_chest"],
                "enemy": {"name": "Cave Troll", "health": 60, "attack": 15, "defense": 8}
            }
        }
        
        # Weapon stats
        self.weapons = {
            "stick": {"attack_bonus": 2},
            "rusty_sword": {"attack_bonus": 5},
            "ancient_blade": {"attack_bonus": 10}
        }
        
        # Healing items
        self.healing_items = {
            "berries": {"heal_amount": 10},
            "health_potion": {"heal_amount": 30}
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
        
        # Show enemy if present
        if location.get("enemy"):
            enemy = location["enemy"]
            print(f"⚠️  A {enemy['name']} is here! (Health: {enemy['health']})")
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
        elif verb in ["attack", "fight"]:
            self.combat(words[1] if len(words) > 1 else "")
        elif verb in ["use"]:
            self.use_item(words[1] if len(words) > 1 else "")
        elif verb in ["flee", "run"]:
            self.flee_combat()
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
        print("  use [item] - Use an item from inventory")
        print("  attack - Fight enemy in current location")
        print("  flee - Attempt to escape from combat")
        print("  look - Look around current location")
        print("  inventory - Show your inventory")
        print("  help - Show this help message")
        print("  quit - Exit the game")
        print()
    
    def combat(self, target):
        """Handle combat with enemy in current location"""
        location = self.locations[self.player["location"]]
        
        if not location["enemy"]:
            print("There's nothing to fight here.")
            return
        
        enemy = location["enemy"]
        print(f"You attack the {enemy['name']}!")
        time.sleep(1)
        
        # Player attacks
        player_damage = max(1, self.player["attack"] - enemy["defense"] // 2)
        enemy["health"] -= player_damage
        print(f"You hit the {enemy['name']} for {player_damage} damage!")
        
        if enemy["health"] <= 0:
            print(f"You defeated the {enemy['name']}!")
            self.player["score"] += 20
            location["enemy"] = None
            return
        
        # Enemy attacks back
        print(f"The {enemy['name']} attacks you!")
        time.sleep(1)
        enemy_damage = max(1, enemy["attack"] - self.player["defense"] // 2)
        self.player["health"] -= enemy_damage
        print(f"The {enemy['name']} hits you for {enemy_damage} damage!")
        
        if self.player["health"] <= 0:
            print("You have been defeated! Game Over.")
            self.game_running = False
    
    def use_item(self, item_name):
        """Use item from inventory"""
        if not item_name:
            print("Use what?")
            return
        
        if item_name not in self.player["inventory"]:
            print(f"You don't have {item_name} in your inventory.")
            return
        
        # Check if it's a healing item
        if item_name in self.healing_items:
            heal_amount = self.healing_items[item_name]["heal_amount"]
            self.player["health"] = min(self.player["max_health"], self.player["health"] + heal_amount)
            self.player["inventory"].remove(item_name)
            print(f"You use the {item_name} and heal {heal_amount} health!")
            print(f"Health: {self.player['health']}/{self.player['max_health']}")
        
        # Check if it's a weapon (equip it)
        elif item_name in self.weapons:
            # Remove any previous weapon bonus
            for weapon in self.weapons:
                if weapon in self.player["inventory"]:
                    self.player["attack"] -= self.weapons[weapon]["attack_bonus"]
            
            # Add new weapon bonus
            self.player["attack"] += self.weapons[item_name]["attack_bonus"]
            print(f"You equip the {item_name}. Attack increased!")
        
        else:
            print(f"You can't use the {item_name} right now.")
    
    def flee_combat(self):
        """Attempt to flee from combat"""
        location = self.locations[self.player["location"]]
        
        if not location["enemy"]:
            print("There's nothing to flee from!")
            return
        
        # 50% chance to flee successfully
        if random.random() < 0.5:
            print("You successfully flee from combat!")
            # Move player back to previous location (simplified)
            if self.player["location"] == "deep_forest":
                self.player["location"] = "forest_entrance"
            elif self.player["location"] == "abandoned_cabin":
                self.player["location"] = "deep_forest"
            elif self.player["location"] == "secret_cave":
                self.player["location"] = "waterfall"
        else:
            print("You failed to flee!")
            # Enemy gets a free attack
            enemy = location["enemy"]
            enemy_damage = max(1, enemy["attack"] - self.player["defense"] // 2)
            self.player["health"] -= enemy_damage
            print(f"The {enemy['name']} hits you for {enemy_damage} damage as you try to run!")
            
            if self.player["health"] <= 0:
                print("You have been defeated! Game Over.")
                self.game_running = False
    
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