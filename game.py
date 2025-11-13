"""
I acknowledge the use of ChatGPT (OpenAI, https://chat.openai.com/) 
to help create the initial text adventure game structure and core mechanics.
"""

import random
import time
import os
import json
import pickle
from datetime import datetime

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
            "defense": 5,
            "level": 1,
            "experience": 0
        }
        
        # Add quest items and progression
        self.locations = {
            "forest_entrance": {
                "description": "You stand at the entrance of a dark forest. Tall trees loom overhead, and a narrow path leads deeper into the woods. A faded sign reads: 'Beware of wolves'.",
                "exits": {"north": "deep_forest", "east": "river_bank"},
                "items": ["stick"],
                "enemy": None
            },
            "deep_forest": {
                "description": "You're in the heart of the forest. The canopy blocks most sunlight, creating an eerie atmosphere. You hear distant howls.",
                "exits": {"south": "forest_entrance", "west": "abandoned_cabin"},
                "items": ["berries"],
                "enemy": {"name": "Angry Wolf", "health": 30, "attack": 8, "defense": 3, "exp_reward": 15}
            },
            "river_bank": {
                "description": "A clear river flows gently beside you. The water looks clean and drinkable. There's an old fishing rod leaning against a tree.",
                "exits": {"west": "forest_entrance", "north": "waterfall"},
                "items": ["fishing_rod"],
                "enemy": None
            },
            "abandoned_cabin": {
                "description": "A small, weathered cabin stands before you. The door hangs slightly open. Something scuttles inside...",
                "exits": {"east": "deep_forest"},
                "items": ["rusty_key", "old_journal"],
                "enemy": {"name": "Giant Spider", "health": 40, "attack": 12, "defense": 5, "exp_reward": 25}
            },
            "waterfall": {
                "description": "A magnificent waterfall cascades into a crystal-clear pool. Behind the waterfall, you spot a dark opening. The ground shudders occasionally.",
                "exits": {"south": "river_bank", "hidden": "secret_cave"},
                "items": ["shiny_pebble"],
                "enemy": None
            },
            "secret_cave": {
                "description": "You're in a hidden cave behind the waterfall. Ancient markings cover the walls. A massive shape moves in the shadows...",
                "exits": {"back": "waterfall"},
                "items": ["treasure_chest", "ancient_blade"],
                "enemy": {"name": "Cave Troll", "health": 60, "attack": 15, "defense": 8, "exp_reward": 50}
            }
        }
        
        # Enhanced weapon stats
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
        
        # Quest system
        self.quests = {
            "find_treasure": {
                "name": "Find the Hidden Treasure",
                "description": "Rumors speak of a hidden treasure behind the waterfall. Find it and become rich!",
                "completed": False,
                "requirements": {"items": ["treasure_chest"]},
                "reward": {"score": 100, "exp": 50}
            },
            "defeat_troll": {
                "name": "Defeat the Cave Troll",
                "description": "A fearsome troll guards the secret cave. Defeat it to claim the treasure!",
                "completed": False,
                "requirements": {"enemies": ["Cave Troll"]},
                "reward": {"score": 75, "exp": 40}
            },
            "explore_forest": {
                "name": "Explore the Dark Forest",
                "description": "Explore all locations in the forest to uncover its secrets.",
                "completed": False,
                "requirements": {"locations": ["forest_entrance", "deep_forest", "river_bank", "abandoned_cabin", "waterfall", "secret_cave"]},
                "reward": {"score": 50, "exp": 30}
            }
        }
        
        # Track visited locations
        self.visited_locations = set()
        self.defeated_enemies = set()
        
        # Crafting recipes
        self.crafting_recipes = {
            "health_potion": {
                "ingredients": ["berries", "shiny_pebble"],
                "result": "health_potion",
                "description": "Craft a health potion from berries and a shiny pebble"
            },
            "improved_sword": {
                "ingredients": ["stick", "rusty_key", "shiny_pebble"],
                "result": "rusty_sword",
                "description": "Craft a rusty sword from a stick, rusty key, and shiny pebble"
            }
        }
        
        # Special events and triggers
        self.events = {
            "found_journal": False,
            "discovered_cave": False,
            "troll_awake": True
        }
        
        # Time system
        self.game_time = 0
        self.time_of_day = ["Morning", "Afternoon", "Evening", "Night"]
        
        # Weather system
        self.weather_states = ["Clear", "Cloudy", "Foggy", "Rainy"]
        self.current_weather = "Clear"
        
        # Game settings
        self.settings = {
            "auto_save": True,
            "text_speed": "normal",
            "color_enabled": True,
            "sound_enabled": False  # Placeholder for future expansion
        }
        
        # Text speeds (delay in seconds)
        self.text_speeds = {
            "fast": 0.1,
            "normal": 0.3,
            "slow": 0.6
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
        try:
            self.player["name"] = input("What is your name, adventurer? ").strip()
            if not self.player["name"]:
                self.player["name"] = "Brave Adventurer"
        except (EOFError, KeyboardInterrupt):
            self.player["name"] = "Brave Adventurer"
    
    def describe_location(self):
        """Display current location description"""
        location = self.locations[self.player["location"]]
        
        # Get current time and weather
        time_period = self.time_of_day[self.game_time % len(self.time_of_day)]
        
        print(f"[{time_period}, {self.current_weather}]")
        print(location["description"])
        print()
        
        # Time/weather specific descriptions
        if time_period == "Night":
            print("The darkness makes it harder to see...")
        elif self.current_weather == "Rainy":
            print("Rain falls softly around you...")
        elif self.current_weather == "Foggy":
            print("A thick fog limits your visibility...")
        print()
        
        # Show enemy if present
        if location["enemy"]:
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
        try:
            command = input("What would you like to do? ").lower().strip()
            return command.split()
        except (EOFError, KeyboardInterrupt):
            return ["quit"]
    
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
        elif verb in ["craft", "make"]:
            self.craft_item(words[1] if len(words) > 1 else "")
        elif verb in ["recipes"]:
            self.show_recipes()
        elif verb in ["wait", "rest"]:
            self.wait()
        elif verb in ["flee", "run"]:
            self.flee_combat()
        elif verb in ["quests", "q"]:
            self.show_quests()
        elif verb in ["stats"]:
            self.show_stats()
        elif verb in ["read"]:
            self.read_item(words[1] if len(words) > 1 else "")
        elif verb in ["save"]:
            self.save_game()
        elif verb in ["load"]:
            self.show_save_menu()
        elif verb in ["settings", "options"]:
            self.show_settings()
        elif verb in ["quit", "exit"]:
            if self.settings.get("auto_save"):
                # create an autosave file
                self.save_game("autosave.sav")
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
            self.visited_locations.add(new_location)
            print(f"You move {direction}.")
            self.check_quest_progress()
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
        print("  read [item] - Read a readable item")
        print("  craft [recipe] - Craft an item from ingredients")
        print("  recipes - Show available crafting recipes")
        print("  wait - Rest and advance time")
        print("  attack - Fight enemy in current location")
        print("  flee - Attempt to escape from combat")
        print("  look - Look around current location")
        print("  inventory - Show your inventory")
        print("  quests - Show your active quests")
        print("  stats - Show your character statistics")
        print("  save - Save your game progress")
        print("  load - Load a saved game")
        print("  settings - Adjust game settings")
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
            # Grant experience
            if "exp_reward" in enemy:
                self.gain_experience(enemy["exp_reward"])
            self.defeated_enemies.add(enemy["name"])
            location["enemy"] = None
            self.check_quest_progress()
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

    def craft_item(self, item_name):
        """Craft items from ingredients"""
        recipe_name = item_name
        if not recipe_name:
            print("Craft what? Type 'recipes' to see available recipes.")
            return

        if recipe_name not in self.crafting_recipes:
            print(f"Unknown recipe: {recipe_name}")
            return

        recipe = self.crafting_recipes[recipe_name]

        # Check if player has all ingredients
        missing_ingredients = []
        for ingredient in recipe["ingredients"]:
            if ingredient not in self.player["inventory"]:
                missing_ingredients.append(ingredient)

        if missing_ingredients:
            print(f"Missing ingredients: {', '.join(missing_ingredients)}")
            return

        # Remove ingredients and add result
        for ingredient in recipe["ingredients"]:
            try:
                self.player["inventory"].remove(ingredient)
            except ValueError:
                pass

        self.player["inventory"].append(recipe["result"])
        self.player["score"] += 15

        print(f"You successfully craft a {recipe['result']}!")
        print(f"Used: {', '.join(recipe['ingredients'])}")

    def show_recipes(self):
        """Display available crafting recipes"""
        print("=== CRAFTING RECIPES ===")
        if not self.crafting_recipes:
            print("No recipes discovered yet.")
            return

        for recipe_name, recipe in self.crafting_recipes.items():
            # Check if player has discovered this recipe
            has_ingredients = all(ingredient in self.player["inventory"] 
                                for ingredient in recipe["ingredients"])
            
            status = "✓" if has_ingredients else " "
            print(f"{status} {recipe_name}: {recipe['description']}")
            print(f"  Ingredients: {', '.join(recipe['ingredients'])}")
            print(f"  Result: {recipe['result']}")
            print()

    def wait(self):
        """Wait to advance time"""
        self.game_time += 1
        time_period = self.time_of_day[self.game_time % len(self.time_of_day)]
        
        # Random weather change
        if random.random() < 0.3:
            self.current_weather = random.choice(self.weather_states)
        
        print(f"You rest for a while...")
        print(f"Time is now {time_period}")
        print(f"Weather: {self.current_weather}")
        
        # Healing while resting
        if time_period == "Night":
            heal_amount = 20
            self.player["health"] = min(self.player["max_health"], 
                                      self.player["health"] + heal_amount)
            print(f"You feel rested and heal {heal_amount} health.")
        
        input("Press Enter to continue...")
    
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
    
    def gain_experience(self, exp):
        """Grant experience and handle level ups"""
        self.player["experience"] += exp
        print(f"You gained {exp} experience points!")
        
        # Check for level up (simple system: 100 exp per level)
        if self.player["experience"] >= self.player["level"] * 100:
            self.player["level"] += 1
            self.player["max_health"] += 10
            self.player["health"] = self.player["max_health"]
            self.player["attack"] += 2
            self.player["defense"] += 1
            print(f"🎉 Level up! You are now level {self.player['level']}!")
            print("Your health, attack, and defense have increased!")

    def check_quest_progress(self):
        """Check and update quest completion status"""
        for quest_id, quest in self.quests.items():
            if quest["completed"]:
                continue
            
            requirements_met = True
            
            # Check item requirements
            if "items" in quest["requirements"]:
                for item in quest["requirements"]["items"]:
                    if item not in self.player["inventory"]:
                        requirements_met = False
                        break
            
            # Check enemy requirements
            if "enemies" in quest["requirements"]:
                for enemy in quest["requirements"]["enemies"]:
                    if enemy not in self.defeated_enemies:
                        requirements_met = False
                        break
            
            # Check location requirements
            if "locations" in quest["requirements"]:
                for location in quest["requirements"]["locations"]:
                    if location not in self.visited_locations:
                        requirements_met = False
                        break
            
            if requirements_met:
                self.complete_quest(quest_id)

    def complete_quest(self, quest_id):
        """Complete a quest and grant rewards"""
        quest = self.quests[quest_id]
        quest["completed"] = True
        
        reward = quest["reward"]
        self.player["score"] += reward.get("score", 0)
        
        if "exp" in reward:
            self.gain_experience(reward["exp"])
        
        print("🎉 Quest Completed!")
        print(f"Quest: {quest['name']}")
        print(f"Reward: {reward.get('score', 0)} points" + 
              (f", {reward['exp']} EXP" if "exp" in reward else ""))
        print()

    def show_quests(self):
        """Display current quests"""
        print("=== ACTIVE QUESTS ===")
        has_active_quests = False
        
        for quest_id, quest in self.quests.items():
            if not quest["completed"]:
                has_active_quests = True
                print(f"• {quest['name']}")
                print(f"  {quest['description']}")
                print(f"  Progress: {self.get_quest_progress(quest_id)}")
                print()
        
        if not has_active_quests:
            print("No active quests. Explore to find new adventures!")
        print()

    def get_quest_progress(self, quest_id):
        """Get progress text for a quest"""
        quest = self.quests[quest_id]
        requirements = quest["requirements"]
        
        if "items" in requirements:
            collected = [item for item in requirements["items"] if item in self.player["inventory"]]
            return f"Items: {len(collected)}/{len(requirements['items'])} collected"
        
        elif "enemies" in requirements:
            defeated = [enemy for enemy in requirements["enemies"] if enemy in self.defeated_enemies]
            return f"Enemies: {len(defeated)}/{len(requirements['enemies'])} defeated"
        
        elif "locations" in requirements:
            visited = [loc for loc in requirements["locations"] if loc in self.visited_locations]
            return f"Locations: {len(visited)}/{len(requirements['locations'])} explored"
        
        return "In progress"

    def show_stats(self):
        """Display player statistics"""
        print("=== PLAYER STATISTICS ===")
        print(f"Name: {self.player['name']}")
        print(f"Level: {self.player['level']}")
        print(f"Experience: {self.player['experience']}/{self.player['level'] * 100}")
        print(f"Health: {self.player['health']}/{self.player['max_health']}")
        print(f"Attack: {self.player['attack']}")
        print(f"Defense: {self.player['defense']}")
        print(f"Score: {self.player['score']}")
        print(f"Locations visited: {len(self.visited_locations)}")
        print(f"Enemies defeated: {len(self.defeated_enemies)}")
        print()

    def update_game_world(self):
        """Update dynamic game world elements"""
        # Change weather occasionally
        if random.random() < 0.1:
            self.current_weather = random.choice(self.weather_states)
        
        # Regenerate enemies occasionally
        if random.random() < 0.05:
            self.regenerate_enemies()
        
        # Special events based on player progress
        if "old_journal" in self.player["inventory"] and not self.events["found_journal"]:
            self.events["found_journal"] = True
            print("📖 The journal mentions a hidden cave behind the waterfall!")
            print("Maybe you should check there...")
            time.sleep(2)

    def regenerate_enemies(self):
        """Regenerate defeated enemies occasionally"""
        locations_to_regenerate = ["deep_forest", "abandoned_cabin"]
        
        for location_name in locations_to_regenerate:
            location = self.locations[location_name]
            if location["enemy"] is None and random.random() < 0.3:
                # Recreate the original enemy for this location
                if location_name == "deep_forest":
                    location["enemy"] = {"name": "Angry Wolf", "health": 30, "attack": 8, "defense": 3, "exp_reward": 15}
                elif location_name == "abandoned_cabin":
                    location["enemy"] = {"name": "Giant Spider", "health": 40, "attack": 12, "defense": 5, "exp_reward": 25}

    def read_item(self, item_name):
        """Read special items like journals"""
        if not item_name:
            print("Read what?")
            return
        
        if item_name not in self.player["inventory"]:
            print(f"You don't have {item_name} in your inventory.")
            return
        
        if item_name == "old_journal":
            print("You read the old journal:")
            print("'Day 23: The cave behind the waterfall holds great treasure,")
            print("but it is guarded by a fearsome troll. I barely escaped with my life.'")
            print("'I've hidden the key to the treasure in my old cabin.'")
            print()
            # This could trigger a new quest or provide hints

    def save_game(self, filename=None):
        """Save game state to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"save_{timestamp}.sav"
        
        save_data = {
            "player": self.player,
            "locations": self.locations,
            "quests": self.quests,
            "visited_locations": list(self.visited_locations),
            "defeated_enemies": list(self.defeated_enemies),
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            with open(filename, 'w') as f:
                json.dump(save_data, f, indent=2)
            print(f"Game saved successfully as '{filename}'")
            return True
        except Exception as e:
            print(f"Error saving game: {e}")
            return False

    def load_game(self, filename):
        """Load game state from file"""
        try:
            with open(filename, 'r') as f:
                save_data = json.load(f)
            
            # Restore game state
            self.player = save_data["player"]
            self.locations = save_data["locations"]
            self.quests = save_data["quests"]
            self.visited_locations = set(save_data["visited_locations"])
            self.defeated_enemies = set(save_data["defeated_enemies"])
            
            print(f"Game loaded successfully from '{filename}'")
            print(f"Saved on: {save_data['timestamp']}")
            return True
        except Exception as e:
            print(f"Error loading game: {e}")
            return False

    def list_save_files(self):
        """List all available save files"""
        save_files = []
        for file in os.listdir("."):
            if file.startswith("save_") and file.endswith(".sav"):
                save_files.append(file)
        
        return sorted(save_files)

    def show_save_menu(self):
        """Display save/load menu"""
        while True:
            self.clear_screen()
            print("=== SAVE/LOAD MENU ===")
            print("1. Save Game")
            print("2. Load Game")
            print("3. Delete Save")
            print("4. Back to Game")
            print()
            
            choice = input("Choose an option: ").strip()
            
            if choice == "1":
                filename = input("Save as (leave blank for auto-name): ").strip()
                self.save_game(filename if filename else None)
                input("Press Enter to continue...")
            elif choice == "2":
                saves = self.list_save_files()
                if not saves:
                    print("No save files found.")
                    input("Press Enter to continue...")
                    continue
                
                print("Available saves:")
                for i, save in enumerate(saves, 1):
                    print(f"{i}. {save}")
                print()
                
                try:
                    choice = int(input("Select save to load: ")) - 1
                    if 0 <= choice < len(saves):
                        if self.load_game(saves[choice]):
                            input("Press Enter to continue...")
                            return True  # Signal that game was loaded
                    else:
                        print("Invalid selection.")
                except ValueError:
                    print("Please enter a number.")
                input("Press Enter to continue...")
            elif choice == "3":
                saves = self.list_save_files()
                if not saves:
                    print("No save files found.")
                    input("Press Enter to continue...")
                    continue
                
                print("Available saves:")
                for i, save in enumerate(saves, 1):
                    print(f"{i}. {save}")
                print()
                
                try:
                    choice = int(input("Select save to delete: ")) - 1
                    if 0 <= choice < len(saves):
                        os.remove(saves[choice])
                        print("Save file deleted.")
                    else:
                        print("Invalid selection.")
                except ValueError:
                    print("Please enter a number.")
                input("Press Enter to continue...")
            elif choice == "4":
                return False
            else:
                print("Invalid option.")
                input("Press Enter to continue...")

    def print_slow(self, text, speed=None):
        """Print text with typewriter effect"""
        if speed is None:
            speed = self.text_speeds.get(self.settings.get("text_speed", "normal"), 0.3)
        
        if self.settings.get("text_speed") == "fast":
            print(text)
            return
        
        for char in text:
            print(char, end='', flush=True)
            time.sleep(speed)
        print()

    def show_settings(self):
        """Display and modify game settings"""
        while True:
            self.clear_screen()
            print("=== GAME SETTINGS ===")
            print(f"1. Auto-save: {'ON' if self.settings['auto_save'] else 'OFF'}")
            print(f"2. Text speed: {self.settings['text_speed'].upper()}")
            print(f"3. Color display: {'ON' if self.settings['color_enabled'] else 'OFF'}")
            print("4. Back to Game")
            print()
            
            choice = input("Choose an option: ").strip()
            
            if choice == "1":
                self.settings["auto_save"] = not self.settings["auto_save"]
                print(f"Auto-save turned {'ON' if self.settings['auto_save'] else 'OFF'}")
                input("Press Enter to continue...")
            elif choice == "2":
                speeds = list(self.text_speeds.keys())
                current_index = speeds.index(self.settings["text_speed"]) if self.settings["text_speed"] in speeds else 0
                next_index = (current_index + 1) % len(speeds)
                self.settings["text_speed"] = speeds[next_index]
                print(f"Text speed set to {self.settings['text_speed'].upper()}")
                input("Press Enter to continue...")
            elif choice == "3":
                self.settings["color_enabled"] = not self.settings["color_enabled"]
                print(f"Color display turned {'ON' if self.settings['color_enabled'] else 'OFF'}")
                input("Press Enter to continue...")
            elif choice == "4":
                return
            else:
                print("Invalid option.")
                input("Press Enter to continue...")

    def game_loop(self):
        """Main game loop"""
        self.get_player_name()
        
        # Auto-load if available
        if os.path.exists("autosave.sav"):
            response = input("Found autosave. Load it? (y/n): ").lower().strip()
            if response in ['y', 'yes']:
                self.load_game("autosave.sav")
        
        while self.game_running:
            self.clear_screen()
            self.display_header()
            self.describe_location()
            
            command_words = self.get_command()
            self.process_command(command_words)
            
            # Update game world after each command
            self.update_game_world()
            
            # Auto-save periodically
            if self.settings["auto_save"] and random.random() < 0.1:
                self.save_game("autosave.sav")
            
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