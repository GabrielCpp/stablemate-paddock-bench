"""What the person of the manual wrote in their own catalog: their monsters, beside the loot and the sites of the program."""

everywhere = ["grass", "swamp", "snow", "lava"]
own_monsters = [
    {"name": "Grumble", "terrains": everywhere, "strength": 40},
    {"name": "Old Nan", "terrains": everywhere, "strength": 180},
]
mistyped_monsters = [
    {"name": "Grumble", "terrains": everywhere, "strength": 40},
    {"name": "Old Nan", "terrains": ["grass", "swamp", "snow", "lavva"], "strength": 180},
]
loot = [
    {"name": "Coin Pouch", "terrains": ["grass", "swamp", "snow", "lava"], "value": 20},
    {"name": "Silver Chalice", "terrains": ["grass", "snow"], "value": 45},
    {"name": "Gem Cluster", "terrains": ["grass", "swamp", "snow", "lava"], "value": 80},
    {"name": "Sunken Chest", "terrains": ["swamp"], "value": 60},
    {"name": "Ancient Idol", "terrains": ["swamp", "lava"], "value": 100},
    {"name": "Frozen Crown", "terrains": ["snow"], "value": 140},
    {"name": "Dragon Hoard", "terrains": ["lava", "snow"], "value": 200},
    {"name": "Ember Relic", "terrains": ["lava"], "value": 70},
    {"name": "Royal Treasury", "terrains": ["grass", "swamp"], "value": 160},
]
sites = [
    {"name": "Farm", "terrains": ["grass"], "role": "economy"},
    {"name": "Mine", "terrains": ["grass", "snow", "lava"], "role": "economy"},
    {"name": "Fishing Hut", "terrains": ["swamp"], "role": "economy"},
    {"name": "Hunter Camp", "terrains": ["snow", "swamp"], "role": "economy"},
    {"name": "Forge", "terrains": ["lava"], "role": "economy"},
    {"name": "Shrine of Dawn", "terrains": ["grass", "snow"], "role": "shrine"},
    {"name": "Witch Altar", "terrains": ["swamp"], "role": "shrine"},
    {"name": "Fire Altar", "terrains": ["lava"], "role": "shrine"},
    {"name": "Wolf Den", "terrains": ["grass", "snow"], "role": "lair"},
    {"name": "Bog Nest", "terrains": ["swamp"], "role": "lair"},
    {"name": "Drake Roost", "terrains": ["lava", "snow"], "role": "lair"},
]
