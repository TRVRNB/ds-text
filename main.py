"""
Don't Starve- Python Edition
this is a text-based "port" of don't starve (mostly singleplayer, might implement some features from DST later though)
mostly an experimental project to see if a turn-based survival game would be fun

todo:

| consider removing the amount of foraged resources from the output when the player types "forage". it could be too much info
| make the forage text different for pine cones, rocks, gold nuggest, birchnuts, tentacles, and spider dens
| add gears, they will act as clockworks when not in the player's inventory
| you have to choose a tile to build a base on; though you can still build on other tiles, this is the most efficient way to play
| make the characters more balanced than solo DS by giving them slight variance in hunger drain and foraging speed
| create one big CHARACTERS dictionary like you did with ITEMS; use this for the stats
| characters:
* Wilson: can grow a beard over time. it takes 18 days to grow a full, bushy beard. it can help out in winter, but should be shaved before summer
* Willow: starts with a lighter that never runs out. she can cook food without a campfire (if the lighter is in your inventory)
* Wolfgang: is mighty when ABOVE (exclusive) 75% hunger. hunger drain is multiplied by 2 when mighty, but he also deals double damage. also loses more sanity from monsters and dark
* Wendy: has a dead twin sister named abigail who can attack multiple enemies at once, doing low damage, but still being helpful in combat. she does less damage to single targets, but abigail almost makes up for this in terms of single-target dps
* Wickerbottom: cannot sleep. can craft a few books (applied horticulture: instantly regrows resources in an area, birds of the world: summons many birds, on tentacles: summons tentacles that can help in combat, sleepytime stories: puts all nearby enemies to sleep), she also gets sick when eating stale food
* WX-78: takes damage from rain, can eat stale/spoiled food without penalty, can eat gears to permanently* increase stats, will heal to full hp and run faster for a day after getting struck by lightning.
* Woody: can chop 2 trees at once, can turn into a were-beaver by eating logs, were-beavers can survive the dark and chop even more trees at once.
*(should i even add this?) Maxwell: can summon shadow servants and shadow warriors; shadow servants will gather resources in the area for the next 3 ticks, while shadow warriors will help you in combat (can only be summoned mid-battle, despawn afterwards). he only has 75 max hp
* Wigfrid: deals 25% more damage, can craft battle helmets and battle spears which are good and cheap, has high dodge chance, can only eat non-vegan foods
* Webber: can harvest silk from spider nests without combat, can feed spiders to help in combat, cannot befriend pigs, gets attacked by pigs on sight
* Wes: Hunger drains 50% faster, only 75 health, hunger, and sanity, slightly lower dodge chance
| move speed will reduce the time cost of moving. each tile moved, by default, takes 2 ticks (so 8 to travel from 1 corner to another), and you can get a speed boost (walking cane/wx78) to make this only take 1 tick.
| combat is turn-based. because of this, kiting has to be a text-based mechanic. i will probably make it into a "dodge chance" (depending on the enemy) that goes down significantly at low sanity, except when fighting shadow creatures, where it is always 50%.
| inventory is infinite because adding limited inventory space might be too complicated
| there are 2 types of cooking: open-fire, and crockpot cooking. open-fire requires a lit fire pit, campfire, or willow's lighter. it turns food directly into its cooked variant (ex: meat into cooked meat.) crock pot cooking is different, and requires 4 ingredients, but makes more complicated dishes. for example, 3 meat and 1 carrot will make meaty stew.
| if hunger is negative, the player's health will be affected by the value of the hunger. for example, if the hunger is -20, the health will be decreased by -20 that tick. this adds up fast.
| since inventory space is infinite, backpacks and piggybacks should increase foraging speed. backpacks could increase them by 33% and piggybacks by 50%. if i ever add the lazy forager, that can be a 100% boost
"""

print("Currently unfinished! Feel free to give advice for new features.")
import random

def get_item_id(item_string : str): # gets the id of an item
    global ITEMS
    
    item_names_list = []
    
    for item in ITEMS: # for every item (THIS IS THE KEY, NOT THE VALUE)
        item_names_list.append(ITEMS[item]["NAME"].lower()) # get the lowercase name and add it to the item name list
    
    if item_string.lower() in item_names_list: # if the item the player types is a match
        return(item_names_list.index(item_string.lower())) # return the id!
    
    else:
        return None # need to make a catch for this, that's future me's problem


def get_index(x, y): # gets the index of a tile using the x and y
    return(y + x * 3) # x and y are inversed, i know, stupid


def print_terrain(): # lists the world that has been explored
    
    global terrain
    global discovered_terrain
    global position
    
    print("        y = 1       y = 2       y = 3") # y indices
    for x in range(3):
        text = "x = " + str(x+1) # minimum x in code is 0
        for y in range(3):
            if discovered_terrain[y][x]: # if terrain has been found
        
                text += ", " + terrain[y][x] # biome name gets added to the string of this line
                
                if position == [x, y]: # if the player is in this spot
                    text += "*" # it will show the position with ***
                    
            else: # if the player has not found this terrain
                text += ", unexplored" # the game will say "unexplored"
                
        print(text) # prints this line
        

def restore_resources(days=1, regenerate_all=False): # i made this function without testing and it somehow worked first try
    global TERRAIN_RESOURCES
    global current_terrain_resources
    global terrain
    
    new_terrain_resources = []
    
    for tile in range(len(current_terrain_resources)): # i could also just do range(9)
        tile_biome = terrain[tile // 3][tile % 3] # converts the linear (0-8) tile into a coordinate (0-2), (0-2)
        new_tile = []
        
        for resource in range(len(current_terrain_resources[tile])): # this should be the current number of item ids
            new_tile.append(0) # every resource in this list starts at 0
            if resource in TERRAIN_RESOURCES[tile_biome]: # only if this biome contains this resource!
                
                if regenerate_all: # only runs after generating a new world. this regenerates all resources, even non-renewable ones
                    new_tile[resource] = TERRAIN_RESOURCES[tile_biome][resource][0]

                else: # this is the part that runs every day
                    new_tile[resource] = current_terrain_resources[tile][resource] + TERRAIN_RESOURCES[tile_biome][resource][1] * days # long line but basically just increments it by its 1 index, which says how much to increase it by every day
                    if new_tile[resource] > TERRAIN_RESOURCES[tile_biome][resource][0]: # sets a bound
                        new_tile[resource] = TERRAIN_RESOURCES[tile_biome][resource][0]
        
        new_terrain_resources.append(new_tile) # adds this list to the outer list
    
    current_terrain_resources = new_terrain_resources.copy() # finally, writes over the original
    # being able to put lists inside other lists is a feature that is massively underappreciated in object-oriented languages
    

def generate_world(): # randomly creates the world using the 8 biomes. 2,2 (1,1 in code) will always be grassland
    remaining_terrain = ["grassland", "savannah", "forest", "desert", "marsh", "deciduous", "rocky", "mosaic"] # list of what has yet to be added
    random.shuffle(remaining_terrain) # randomizes all existing terrain
    terrain = [] # resets terrain
    for y in range(3):
        terrain_row = [] # new row of terrain
        for x in range(3):
            if x == 1 and y == 1: # if it is at the center
                terrain_row.append("grassland") # it will always be grassland
            else: # if it is NOT at the ecnter
                terrain_row.append(remaining_terrain.pop(0)) # it cuts from the list onto the row
        terrain.append(terrain_row) # adds the row to terrain
    return(terrain) # returns the sweet fruits of my labor
    

def pass_time(amount): # passes time

    # globalization and its consequences
    global hunger 
    global SEASON_NAMES
    global SEASON_TIMES
    global TIME_NAMES
    global time_of_day
    global day
    global season
    
    hunger -= CHARACTER_HUNGER_RATE[character] * amount # reduces player's hunger every day tick
    time_of_day += amount # changes the time of day
    
    if time_of_day >= 8: # if the day has passed
        day += (time_of_day // 8) # pass the day
        restore_resources(time_of_day // 8)
        time_of_day -= 8 # new time, will set to 0 if the time amount is only 1

    
    print("Hunger:", str(hunger) + "/" + str(CHARACTER_HUNGER[character])) # prints the player hunger so they are always aware of this changing stat
    print(str(time_of_day + 1) + ":00 (" + TIME_NAMES[SEASON_TIMES[season][time_of_day]] + "), Day", str(day) + ", " + SEASON_NAMES[season]) # spaghetti code that says the time
    

def move_to(x, y): # moves the player
    global position
    
    distance = abs(position[0] - x) + abs(position[0] - y) # this is a terrible way of doing this
    position = [x, y]
    

def create_lines(amount): # do i really need a function for this
    for _ in range(amount): # do i really have to explain this
        print() # The print function in Python 3 is very versatile and useful. It allows a developer to write text without needing any external libraries or knowledge. It is seemless and effortlessly simple, using Python's build-in string class. The string class in Python is


def forage(resource : int): # loots the current tile of all the succulent natural resources
    global current_terrain_resources
    global position
    global ITEMS
    global CHARACTER_FORAGING_SPEED
    global character
    global inventory
    
    x = position[1]
    y = position[0]
    pos = get_index(x, y) # need this for later
    
    amount = current_terrain_resources[pos][resource] # gets the TOTAL CURRENT AMOUNT of that resource
    amount_to_harvest = round(ITEMS[resource]["FORAGE AMOUNT"] * CHARACTER_FORAGING_SPEED[character]) # gets the amount the player wants to harvest
    
    if amount // 1 < amount_to_harvest: # floor division is probably unneccessary here but felt useful
        amount_to_harvest = int(amount // 1) # floor division here makes sure it stays a whole number
    
    current_terrain_resources[pos][resource] -= amount_to_harvest # gets rid of that resource
    inventory[resource] += amount_to_harvest # but adds it to the player inventory
    
    print("Harvested", str(amount_to_harvest), ITEMS[resource]["NAME"] + ".") # lets the player know EXACTLY what went down


def get_input(text): # continuously gets input while allowing commands
    
    global running    

    last_input = input(text + " ") # added a space at the beginning to make it obvious when the player has to type
    
    if last_input in ("help", "status", "map", "stop"): # if the player has typed a command (that doesn't affect gameplay)
        
        if last_input == "help": # prints list of commands
            print("help: prints list of commands")
            print("stop: ends the program")
            print("status: prints your three stats and inventory")
            print("map: shows you what you have explored")
            create_lines(1)
            print("move: allows you to move up, down, left or right")
            print("forage: allows you to forage the current tile for resources")
    
        elif last_input == "status": # prints the health, hunger, sanity, and inventory
            print("Health:", str(health) + "/" + str(CHARACTER_HEALTH[character]), "Hunger:", str(hunger) + "/" + str(CHARACTER_HUNGER[character]), "Sanity:", str(sanity) + "/" + str(CHARACTER_SANITY[character])) # prints everything
            
            string = "Inventory:" # prints the inventory afterwards
            for i in range(len(inventory)): # this is shockingly simple code
                if inventory[i] > 0:
                    string += " (" + str(ITEMS[i]["NAME"]) + ", " + str(inventory[i]) + ")" # its hard to read though
        
            print(string) # prints this second line for inventory. it will wrap if the inventory is very big
            
        elif last_input == "map": # prints the terrain
            print_terrain() # i have a dedicated function for this. i won't use it in very many places
            
        elif last_input == "stop": # terminates the game
            print("Goodbye!") # later, make the character say their death quote
            running = False # this makes the while loop end
        
    return(last_input) # returns the input





CHARACTER_MAX = 1 # increase this as you add more characters

print("Characters:")
print("(1) Wilson (2) Willow") # hopefully this remains readable as i add more characters
try:
    character = int(input("What character do you want to play? ")) - 1
except ValueError:
    raise Exception("Character needs to be an integer.")

if not 0 <= character <= CHARACTER_MAX:
    exception_string = "Character needs to be between 1 and " + str(CHARACTER_MAX + 1)
    raise Exception(exception_string)
    
    
# i am using dictionaries for this to make it easier to understand once i have like 8 characters
CHARACTER_HEALTH = {0:150, 1:175}
CHARACTER_HUNGER = {0:120, 1:110}
CHARACTER_SANITY = {0:120, 1:100}
CHARACTER_HUNGER_RATE = {0:10, 1:10} # hunger drains every tick by this amount
CHARACTER_DAMAGE = {0:1.0, 1:1.0} # most characters will deal 1.0 damage
CHARACTER_FORAGING_SPEED = {0:1.25, 1:1.25} # i thought this would be fun to add. this will a multiplier for resource gathering speed; do not use negative numbers


ITEMS = { # arrays like this are an easy way to *technically* add more lines of code
    # comments indicate non-default behavior when foraging
    0: {"NAME": "Unobtanium", "FORAGE AMOUNT": 0, "PROPERTIES": ()}, # don't think this will ever have a use
    1: {"NAME": "Berries", "FORAGE AMOUNT": 3, "HUNGER": 9, "PROPERTIES": ("consumable")}, 
    2: {"NAME": "Cut Grass", "FORAGE AMOUNT": 4, "COMBUSTIBLE": 0.25, "PROPERTIES": ()}, 
    3: {"NAME": "Twigs", "FORAGE AMOUNT": 3, "COMBUSTIBLE": 0.34, "PROPERTIES": ()}, 
    4: {"NAME": "Carrots", "FORAGE AMOUNT": 2, "HUNGER": 12, "HEALTH": 1, "PROPERTIES": ()}, 
    5: {"NAME": "Flint", "FORAGE AMOUNT": 2,}, 
    6: {"NAME": "Rocks", "FORAGE AMOUNT": 1,}, # boulders, drops 2-4 rocks, 1-2 flint, and 1-2 nitre
    7: {"NAME": "Gold Nuggets", "FORAGE AMOUNT": 1,}, # gold boulders, drops 1-3 rocks, 1 flint, and 1-2 gold
    8: {"NAME": "Nitre", "FORAGE AMOUNT": 0,}, 
    9: {"NAME": "Logs", "FORAGE AMOUNT": 0,},
    10: {"NAME": "Pine Cones", "FORAGE AMOUNT": 1,}, # pine trees, drops 1-3 wood, 1-2 pinecones (drops 2 pinecones only if it drops 3 wood)
    11: {"NAME": "Silk", "FORAGE AMOUNT": 1,}, # spider nests, initiates combat with 3 spiders, each spider has a 1/3 chance to drop monster meat, 1/3 chance to drop silk, and 1/3 chance to drop spider glands. after killing 3-9 spiders (depending on the day), the den will break and have to be respawned.
    12: {"NAME": "Monster Meat", "FORAGE AMOUNT": 0,},
    13: {"NAME": "Spider Glands", "FORAGE AMOUNT": 0,},
    14: {"NAME": "Cactus Flesh", "FORAGE AMOUNT": 2,},
    15: {"NAME": "Reeds", "FORAGE AMOUNT": 3,},
    16: {"NAME": "Tentacle Spike", "FORAGE AMOUNT": 1,}, # tentacles, initiates combat with tentacles, high damage and hard to kite, drops 2 monster meat and a tentacle spike (decent melee weapon)
    17: {"NAME": "Pigskin", "FORAGE AMOUNT": 1,}, # pig houses, spawns pigs if not destroyed, when destroyed gives 2 planks, 2 cut stone, and 4 pig skin
    18: {"NAME": "Birchnuts", "FORAGE AMOUNT": 1,}, # deciduous trees, drops 1-3 wood, 1-2 birchnuts (drops 2 birchnuts only if it drops 3 wood. only drops birchnuts and regrows in autumn. birchnuts also spoil so they are harder to store and later replant than pine cones, but can be cooked with)
    19: {"NAME": "Morsels", "FORAGE AMOUNT": 0, "HUNGER": 9, "SANITY": -10, "PROPERTIES": ("consumable")},
}
"""
RECIPES = {
    # crafting recipes
    "Torch", {"cost": {"Cut Grass": 2, "Twigs": 2}, "item": ("Torch")}
    
    
}
""" 
    
SEASON_NAMES = {
# represents the name of the seasons
1: "Autumn", 
2: "Winter", 
3: "Spring", 
4: "Summer",
}


SEASON_TIMES = {
# represents the 8 ticks. 0 is day, 1 is dusk, 2 is night
1: "00001112",
2: "00011122",
3: "00001112",
4: "00000112",
}


TIME_NAMES = {
# names of different times of day
"0": "Day",
"1": "Dusk",
"2": "Night"
}


health = CHARACTER_HEALTH[character]
hunger = int(round(CHARACTER_HUNGER[character] * 0.75)) # doesn't start full
sanity = CHARACTER_SANITY[character]

# the inventory is basically a dictionary, but the key is just the index. the index is the item id, which should start at 1 (0 is not a normal item)
inventory = []
for i in range(len(ITEMS)):
    inventory.append(0)
    
time_of_day = 0 # increments by 1 whenever the player does something that takes time
day = 1 # increments by 1 every 8 ticks
season = 1 # increments by 1 every 15-20 days (depends on the season; spring and autumn are longer than the rest)
terrain = generate_world() # creates a new list of lists. its 3x3, and the outer list represents y while the inner list represents x
discovered_terrain = [[False, False, False],[False, True, False],[False, False, False]] # i could do this in a better way but i only have to do it once so oh well

running = True


TERRAIN_RESOURCES = {
    # index in dictionary is the item id that can be foraged; tuple[0] is the max amount that can be contained, and tuple[1] is the amount that will regenerate every day. there needs to be at least 1 to be foraged.
    # this will be a nightmare to edit. i couldn't think of a better way to do this other than creating a class for biomes, which might be more confusing in the long-run than a giant dictionary
    "grassland": {1:(8, 1), 2:(12, 2), 3:(8, 1), 4:(5, 0.5), 5:(5, 0), 6:(3, 0), 10:(6, 1), 18:(4, 1)}, # biome the player spawns in. balanced blend of resources; need to leave the biome for gold
    "savannah": {2:(32, 3), 5:(3, 0), 6:(2, 0), 11:(1, 0.05)}, # very grassy biome with beefalo. not much else, but good for grass and hunting
    "forest": {3:(10, 2), 5:(4, 0), 6:(2, 0), 10:(32, 3), 11:(4, 0.2)}, # biome with lots of trees. this biome will spawn spider nests, and can have mactusk.
    "desert": {6:(8, 0), 7:(4, 0), 14:(12, 1)}, # biome with dragonfly, cactus flesh, and infinite tumbleweeds. tumbleweeds are a good, infinite source of grass and twigs, but take a lot of time to get
    "marsh": {3:(15, 2), 6:(4, 0), 11:(6, 0.3), 15:(24, 2), 16:(8, 0.2)}, # biome with reeds and tentacles. tentacles are high-damage and require good sanity to kite. they have a 1/3 chance of attacking the player when harvesting reeds if the player hasn't gotten every tentacle spike.
    "deciduous": {1:(5, 1), 3:(6, 1), 4:(3, 0.5), 6:(3, 0), 7:(3, 0), 17:(8, 0.04), 18:(24, 3)}, # biome with deciduous trees and pigs. also a decent source of food.
    "rocky": {6:(18, 0), 7:(12, 0), 11:(4, 0.1)}, # biome with rocks and gold and spiders. rocks and gold do not regenerate here, but it is a good starting pool of resources
    "mosaic": {3:(8, 1), 5:(10, 1), 6:(9, 0.3), 7:(6, 0.2), 9:(10, 1), 11:(2, 0.05)}, # small forest with a meteor field. these meteors will periodically refill it with rocks. good starting biome to find gold
}


current_terrain_resources = [] # this is the amount of a resource that a biome CURRENTLY holds. 

for i in range(9): # this is level_width * level_height. i don't want to add functionality for increasing the world size, since it would ruin balance
    new_terrain_row = [] # basically the same as the blank inventory code but it runs 9 times, 1 for every tile
    for i in range(len(ITEMS)):
        new_terrain_row.append(0)
    current_terrain_resources.append(new_terrain_row) # appends this list
    
restore_resources(days=0, regenerate_all=True)



position = [1, 1] # keep in mind that in game this will be 2, 2. i regret doing it this way, but changing it now would take 5 whole minutes
# ALSO Y GOES FIRST FOR SOME REASON. I CANNOT FIGURE OUT WHY BUT THIS IS HOW THE GAME WORKS NOW

create_lines(2)

# intro "cutscene"
print("You appear in a grassland in the middle of nowhere.")
input("A tall figure looks over you. ")
input("\'Say pal, you don\'t look too good...\' ")
input("\'You better get something to eat before night comes!\' ")
create_lines(1)
input("The figure vanished. ")
create_lines(1)
print("Type \"help\" for a list of commands.")


create_lines(1)

while running: # the loop will break with the command "stop" (and verification from the player)
    
    last_input = ""
    last_input = get_input("")
    x = position[1]
    y = position[0]
    
    
    
    # MOVE COMMAND
    if "move" in last_input: # checks if the player entered "move" in their answer
        if last_input == "move": # if the player enters "move" and nothing else
            direction = input("up, down, left, or right?: ") # asks for direction
            if not direction in ("up", "down", "left", "right"): # if its not contained
                print("Invalid direction. Cancelling move.")
                continue

        else:
            direction = last_input.split()[1] # gets the second word
            if not direction in ("up", "down", "left", "right"):
                print("Invalid direction. Cancelling move.")
                continue
            
         # sets a move vector that will be used in a bit
        if direction == "up":
            move_vector = (-1, 0)
        elif direction == "down":
            move_vector = (1, 0)
        elif direction == "left":
            move_vector = (0, -1)
        elif direction == "right":
            move_vector = (0, 1)
 
        if 0 <= position[0] + move_vector[0] <= 2 and 0 <= position[1] + move_vector[1] <= 2: # checks if the player is staying in bounds
            move_to(position[0] + move_vector[0], position[1] + move_vector[1]) # moves
            
            discovered_terrain[position[1]][position[0]] = True # explores that terrain. it takes just 1 day to explore the world fully in this game.

            
            print_terrain() 
            pass_time(1) # passes by 1 tick
            continue
            
        else:
            print("Out of bounds. Cancelling move.")
            continue
        
        
    # FORAGE COMMAND
    elif "forage" in last_input: # checks if the player wants to forage their current tile
        
        pos = get_index(x, y) # gets their current position
        last_input_split = last_input.split() # i use this multiple times. why not make a variable?
        
        if len(last_input_split) == 1: # if they only typed "forage"
            create_lines(1)  
            
            for item_id in range(len(current_terrain_resources[pos])): # for every item on the current tile
                item_amount = current_terrain_resources[pos][item_id]  # get the amount of that item
                if item_amount >= 1: # if the amount is noteworthy enough...
                    print(ITEMS[item_id]["NAME"] + ":", str(round(item_amount // 1)), "(ID: " + str(item_id) + ")") # print it!
            create_lines(1)  
            
            item_to_forage = input("What item do you want to forage?: ")
            
        else: # if they are in a hurry and typed it in just one line
            item_to_forage = ""
            
            for i in range(len(last_input_split)): # for the number of words that they typed
                if i > 0: # if it isnt the first word, aka "forage"
                    item_to_forage += last_input_split[i] # get the # of that item
                    if i != len(last_input_split) - 1: # if this isn't the very last word
                        item_to_forage += " " # add a space to the end

        try:
            item_to_forage = int(item_to_forage) # try to see if they just typed the id by itself
            
        except ValueError: 
            item_to_forage = get_item_id(item_to_forage) # get the id from the name
            
            if item_to_forage == None: # if it doesn't return anything
                print("Invalid item ID. Cancelling forage.") # print an error, no hard feelings
                continue
            
        if not current_terrain_resources[pos][item_to_forage] >= 1: # if there isn't at least 1 item to harvest
            print("Invalid item ID. Cancelling forage.") # don't let them get away with it
            continue        
        
        create_lines(1)
        forage(item_to_forage) # this is the main code, i made it into a function just in case i need to re-use it
        create_lines(1)
        pass_time(1) # passes by 1 tick
        continue