import sys
import random
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLineEdit, QPushButton, QFrame, QLabel, QProgressBar, QListWidget

class Game(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("The Tower Of Python!")
        self.resize(1100, 700)
        
        # Setting up values
        self.tower_height = 30
        
        self.weapons = ["Sword", "Axe", "Dagger", "Hammer"]
        self.armor = ["Chestplate", "Boots", "Shield"]
        self.potions = ["Small Potion", "Potion", "Mega Potion"]

        self.prefixes = ["Royal", "Cursed","Holy", "Enchanted", "Damned"]
        self.suffixes = ["of Power", "of Fury", "of Light","of Doom", "of Justice"]

        self.potion_values = {"Small Potion": 20, "Potion": 40, "Mega Potion": 80}

        self.defense_values = {
            "Chestplate": (8, 12), "Boots": (2, 5), "Shield": (6, 10)
        }
        self.attack_values = {
            "Sword": (10, 20), "Axe": (12, 25), "Dagger": (5, 12), "Hammer": (15, 30)
        }

        self.colors = {
            'WHITE' : '#ffffff', 'GREY' : '#888888', 'SRED': '#e57373', 'DRED': "#ff0000", 'YELLOW': '#ffd700', 'GREEN': "#81c784", 'BLUE': "#4fc3f7"
        }

        # QSS Stylesheet
        self.setStyleSheet("""
            QWidget {
                           background-color: #1e1e1e; 
                           color: #dcdcdc; 
                           font-family: "Courier New", monospace;
                           font-size: 14px;
                    }
            QFrame {
                           border: 1px solid #444444; 
                           border-radius: 4px;
                    }
            QLineEdit, QTextEdit, QListWidget {
                           background-color: #252526; 
                           border: 1px solid #444444; 
                           padding: 5px;
                    }
            QPushButton {
                           background-color: #333333; 
                           border: 1px solid #555555; 
                           padding: 8px; 
                           font-weight: bold;
                    }
            QPushButton:hover {
                           background-color: #444444; 
                           border-color: #888888;
                    }
            QProgressBar {
                           border: 1px solid #555555; 
                           text-align: center;
                    }
            QProgressBar::chunk {
                           background-color: #4caf50;
                    }
            QLabel {
                           font-weight: bold; 
                           color: #aaaaaa;
                    }
        """)

        # Creating the sections of the app
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QHBoxLayout(main_widget)

        # Creating the left panel for the map and reset button
        left_panel = QFrame()
        left_panel.setFixedWidth(300)
        left_layout = QVBoxLayout(left_panel)
        
        left_layout.addWidget(QLabel("TOWER MAP"))
        self.map = QTextEdit()
        self.map.setReadOnly(True)
        left_layout.addWidget(self.map)
        
        self.reset_button = QPushButton("RESET TOWER")
        self.reset_button.clicked.connect(self.reset_game)
        self.reset_button.setStyleSheet("color: #ff6b6b;")
        left_layout.addWidget(self.reset_button)
        
        layout.addWidget(left_panel)

        # Creating the center panel for the log and the input bar
        center_panel = QWidget()
        center_layout = QVBoxLayout(center_panel)
        
        self.console_log = QTextEdit()
        self.console_log.setReadOnly(True)
        center_layout.addWidget(self.console_log)
        
        self.command_box = QLineEdit()
        self.command_box.setPlaceholderText("Write your command (Type HELP for a list of commands)...")
        self.command_box.returnPressed.connect(self.command_system)
        center_layout.addWidget(self.command_box)
        
        layout.addWidget(center_panel)

        # Creating the right panel for the healthbar, armor, weapon, inventory
        right_panel = QFrame()
        right_panel.setFixedWidth(280)
        right_layout = QVBoxLayout(right_panel)
        
        right_layout.addWidget(QLabel("HEALTH"))

        self.hp_bar = QProgressBar()
        right_layout.addWidget(self.hp_bar)
        
        right_layout.addSpacing(10)
        right_layout.addWidget(QLabel("EQUIPPED ITEMS"))
        
        self.armor_display = QLineEdit()
        self.armor_display.setReadOnly(True)
        self.armor_display.setPlaceholderText("No Armor Equipped")
        right_layout.addWidget(self.armor_display)
        
        self.weapon_display = QLineEdit()
        self.weapon_display.setReadOnly(True)
        self.weapon_display.setPlaceholderText("Fists (3 DMG)")
        right_layout.addWidget(self.weapon_display)

        right_layout.addSpacing(10)
        right_layout.addWidget(QLabel("INVENTORY"))
        self.inventory_widget = QListWidget()
        right_layout.addWidget(self.inventory_widget)
        
        layout.addWidget(right_panel)

        # Start Game
        self.reset_game()

    # Resettin the game, making the loot that drops, dealing with player input and translating the input into an output

    def reset_game(self):
        # Setting all the values back to their original amounts
        self.current_floor = 0
        self.player_hp = 100
        self.in_combat = False
        self.enemy_hp = 0
        self.inventory = []
        self.equipped_armor = None
        self.equipped_weapon = None
        
        # Re-enabling the input box otherwise it doesn't work??? 
        self.command_box.setDisabled(False)
        self.command_box.setFocus()
        
        # Creating the map itself
        self.tower_map = ["Safe Zone"]
        options = ["Enemy", "Healing", "Empty", "Trap"]
        for _ in range(self.tower_height - 2):
            self.tower_map.append(random.choice(options))
        self.tower_map.append("BOSS")
        
        # Refreshing the entire window, including refresh_UI which refrshes the map, inventory, health widgets etc.
        self.console_log.clear()
        self.log("You're at the bottom of the tower. The climb begins.", self.colors['WHITE'])
        self.refresh_UI()

    def generate_loot(self):
        category = random.choice(["weapon", "heal", "armor"])

        item = {}

        if category == "weapon":
            base = random.choice(self.weapons)
            prefix = random.choice(self.prefixes)
            suffix = random.choice(self.suffixes)
            name = f"{prefix} {base} {suffix}"

            
            minattack, maxattack = self.attack_values[base]
            base_damage = random.randint(minattack, maxattack)
            damage = int(base_damage * random.randint(1,3))

            item = {"name": name, "type": "weapon", "val": damage}

        elif category == "heal":
            name = random.choice(self.potions)
            heal_amount = int(self.potion_values[name] * random.randint(1,3))
            item = {"name": name, "type": "heal", "val": heal_amount}

        else: # Armor
            base = random.choice(self.armor)
            prefix = random.choice(self.prefixes)
            suffix = random.choice(self.suffixes)
            name = f"{prefix} {base} {suffix}"

            mindefense, maxdefense = self.defense_values[base]
            basedefense = random.randint(mindefense, maxdefense)
            defense = int(basedefense * random.randint(1,3))

            item = {"name": name, "type": "armor", "val": defense}

        return item

    def command_system(self):
        text = self.command_box.text().strip()
        self.command_box.clear()
        if not text: 
            return

        try:
            parts = text.split()
            cmd = parts[0].lower()
            self.log(f"> {text.upper()}", self.colors['GREY'])

            if cmd == "help":
                self.log("COMMANDS: CLIMB, ATTACK, USE <#>",self.colors['WHITE'])

            elif cmd == "climb":
                self.climb()

            elif cmd == "attack":
                self.attack()

            elif cmd == "use":
                if len(parts) > 1 and parts[1].isdigit():
                    self.use(int(parts[1]))

            else:
                self.log("Unknown command. Type HELP.", self.colors['SRED'])

        except Exception as e:
            print(f"ERROR: {e}")

    # Commands like climbing up a floor, attacking, using an item etc.
    def climb(self):
        if self.in_combat:
            self.log("You cannot escape! You're in combat!", self.colors['SRED'])
            return
        
        if self.current_floor >= len(self.tower_map) - 1:
            self.log("You have reached the top of the tower! You've won!", self.colors['YELLOW'])
            return

        self.current_floor += 1
        room = self.tower_map[self.current_floor]
        self.log(f"Climbing up to floor {self.current_floor}...", self.colors['WHITE'])

        if room == "Enemy" or room == "BOSS":
            self.in_combat = True
            self.enemy_hp = 150 if room == "BOSS" else random.randint(25, 50)
            self.log(f"COMBAT: {room} detected! HP: {self.enemy_hp}", self.colors['SRED'])
        
        elif room == "Trap":
            dmg = random.randint(5, 15)
            self.player_hp -= dmg
            self.log(f"You ran into a trap! You took {dmg} damage.", self.colors['YELLOW'])
        
        elif room == "Healing":
            self.shrine_health = random.randrange(10,26,5)
            self.player_hp = min(100, self.player_hp + self.shrine_health)
            self.log(f"You have stumbled upon a mysterious shrine! You have recovered {self.shrine_health} HP.", self.colors['GREEN'])

        elif room == "Empty":
            self.log("The room is empty. The climb must continue.", self.colors['GREY'])

        self.check_health()
        self.refresh_UI()

    def attack(self):
        critflag = False
        if not self.in_combat:
            self.log("You are not in combat!.", self.colors['GREY'])
            return

        # Player attack
        if not self.equipped_weapon:
            dmg = 3
        else:
            dmg = self.equipped_weapon['val']
        if random.random() < 0.2:
            dmg *= 2
            self.log(f"CRITICAL HIT! You dealt {dmg} damage.", self.colors['YELLOW'])
            critflag = True
        else:
            self.log(f"You dealt {dmg} damage.", self.colors['WHITE'])
        
        self.enemy_hp -= dmg

        # Checking if the user killed the enemy
        if self.enemy_hp <= 0:
            self.in_combat = False
            self.log("You killed the enemy!", self.colors['GREEN'])
            
            # Creating the loot
            dropped_item = self.generate_loot()
            self.inventory.append(dropped_item)
            self.log(f"The enemy dropped: {dropped_item['name']}", self.colors['BLUE'])
            
            self.refresh_UI()
            return

        # Enemy attacks if it's not been killed
        enemy_dmg = random.randint(5, 12)
        defense = 0 if not self.equipped_armor else self.equipped_armor['val']
        if critflag:
            dmg_taken = 0
        else:
            dmg_taken = max(0, enemy_dmg - defense)
        
        self.player_hp -= dmg_taken
        self.log(f"Enemy attacks for {enemy_dmg} (Blocked {defense}). You took {dmg_taken} damage.", self.colors['SRED'])
        
        self.check_health()
        self.refresh_UI()

    def use(self, idx):
        if idx not in range(0,len(self.inventory)):
            self.log("No item in this slot.", self.colors['SRED'])
            return

        item = self.inventory[idx]
        
        if item['type'] == 'heal':
            self.player_hp = min(100, self.player_hp + item['val'])
            self.log(f"You have consumed {item['name']}. HP increased by {item['val']}.", self.colors['GREEN'])
            self.inventory.pop(idx)
        
        elif item['type'] == 'weapon':
            if self.equipped_weapon: self.inventory.append(self.equipped_weapon)
            self.equipped_weapon = item
            self.inventory.pop(idx)
            self.log(f"You have equipped {item['name']}", self.colors['BLUE'])
        
        elif item['type'] == 'armor':
            if self.equipped_armor: 
                self.inventory.append(self.equipped_armor)
            self.equipped_armor = item
            self.inventory.pop(idx)
            self.log(f"You have equipped {item['name']}", self.colors['BLUE'])

        self.refresh_UI()

    # checking for the players health, adding messages to the log and refreshing the UI
    
    def check_health(self):
        if self.player_hp <= 0:
            self.player_hp = 0
            self.log("You died!", self.colors['DRED'])
            self.command_box.setDisabled(True)

    def log(self, msg, color_hex):
        self.console_log.append(f"<span style='color:{color_hex}'>{msg}</span>")
        scrollbar = self.console_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def refresh_UI(self):
        # Health
        self.hp_bar.setValue(int(self.player_hp))
        
        # Weapons and armor
        if self.equipped_armor:
            self.armor_display.setText(f"{self.equipped_armor['name']} [DEF: {self.equipped_armor['val']}]")
        else:
            self.armor_display.setText("No Armor [DEF: 0]")
            
        if self.equipped_weapon:
            self.weapon_display.setText(f"{self.equipped_weapon['name']} [DMG: {self.equipped_weapon['val']}]")
        else:
            self.weapon_display.setText("Fists [DMG: 3]")

        # Inventory List
        self.inventory_widget.clear()
        for i, item in zip(range(len(self.inventory)), self.inventory):
            if item['type'] == 'heal':
                info = f"[{i}] {item['name']} (Heals {item['val']})"
            elif item['type'] == 'weapon':
                info = f"[{i}] {item['name']} (Dmg {item['val']})"
            else:
                info = f"[{i}] {item['name']} (Def {item['val']})"
            
            self.inventory_widget.addItem(info)
        
        # Map
        floors = []
        for i in range(len(self.tower_map)-1, -1, -1):
            if i == self.current_floor:
                cursor = " < YOU" 
            else:
                cursor = ""
            floors.append(f"[FLOOR {i:02}] {self.tower_map[i]}{cursor}")
        self.map.setText("\n".join(floors))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Game()
    window.show()
    sys.exit(app.exec())