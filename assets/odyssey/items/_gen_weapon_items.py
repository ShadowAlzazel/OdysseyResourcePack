import os 
import json

abspath = os.path.abspath(__file__)
dir_name = os.path.dirname(abspath)
os.chdir(dir_name)

# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# --------------------------------------------------------------------------

MATERIALS = [
    # Minecraft
    'wooden', 'golden', 'copper','stone', 'iron', 'diamond', 'netherite',
    # Odyssey
    'silver', 'soul_steel', 'titanium', 'anodized_titanium', 'iridium', 'mithril', 'crystal_alloy'
]

# All patterns
WEAPON_TRIMS = [
    "jewel",
    "spine",
    "wings",
    "cross",
    "trace"
]

#Name to namespace
TRIM_MATERIAL_MAP = {
    'alexandrite': "odyssey",
    'anodized_titanium': "odyssey", 
    'iridium': "odyssey",
    'jade': "odyssey", 
    'jovianite': "odyssey",
    'kunzite': "odyssey", 
    'mithril': "odyssey", 
    'neptunian': "odyssey",
    'obsidian': "odyssey", 
    'ruby': "odyssey",
    'silver': "odyssey", 
    'soul_quartz': "odyssey",
    'soul_steel': "odyssey", 
    'titanium': "odyssey",
    'crystal_alloy': "odyssey",
    
    "quartz": "minecraft",
    "iron": "minecraft",
    "netherite": "minecraft",
    "redstone": "minecraft",
    "copper": "minecraft",
    "gold": "minecraft",
    "emerald": "minecraft",
    "diamond": "minecraft",
    "lapis": "minecraft",
    "amethyst": "minecraft",
    "resin": "minecraft"
}

# Starter set for the 9 basic parts
WEAPON_PART_SETS = [
    "crusader",
    "danger",
    "fancy",
    "humble",
    "imperial",
    "marauder",
    "seraph",
    "vandal",
    "voyager"
]

ALL_BLADES = ["blade"] + [f'{x}_blade' for x in WEAPON_PART_SETS]
ALL_HILTS = ["hilt"] + [f'{x}_hilt' for x in WEAPON_PART_SETS]
ALL_POMMELS = ["pommel"] + [f'{x}_pommel' for x in WEAPON_PART_SETS]

# --------------------------------------------------------------------------

TOOLS = [
    "pickaxe",
    "axe",
    "sword",
    "hoe",
    "shovel",
    "spear"
]

COMPOSITE_WEAPONS = [
    # Composite 
    "chakram",
    "claymore",
    "cutlass",
    "dagger",
    "glaive",
    "halberd",
    "katana",
    "kriegsmesser",
    "longsword",
    "kunai",
    "longaxe",
    "longsword",
    "poleaxe",
    "rapier",
    "saber",
    "scythe",
    "sickle",
    "warhammer",
    "zweihander",
    # New
    "pike",
    "double_axe"
]

MODELED_WEAPONS = [
    # 3D modeled
    "arm_blade",
    "battlesaw",
    # Flat, one recolored texture
    "shuriken"
]

WEAPON_PARTS = {
    "chakram": [ ["blade"], ["handle"], ["hilt"], ["pommel"]],
    "claymore": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "cutlass": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "dagger": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "glaive": [ ALL_BLADES, ["handle"], ALL_HILTS, ["pommel"]],
    "halberd": [ ["blade"], ["handle"], ["hilt"], ["pommel"]],
    "katana": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "kriegsmesser": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "longsword": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "kunai": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "longaxe": [ ["blade"], ["handle"], ["hilt"], ["pommel"]],
    "longsword": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "poleaxe": [ ["blade"], ["handle"], ["hilt"], ["pommel"]],
    "rapier": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "saber": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "scythe": [ ["blade"], ["handle"], ["hilt"], ["pommel"]],
    "sickle": [ ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS],
    "warhammer": [ ["blade"], ["handle"], ["hilt"], ["pommel"]],
    "zweihander": [ ["blade"], ["handle"], ["hilt"], ["pommel"]],
    # New
    "pike": [ ["blade"], ["handle"], ["hilt"], ["pommel"]],
    "double_axe": [ ["blade"], ["handle"], ["hilt"], ["pommel"]],
}


# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# --------------------------------------------------------------------------

# Create case obj
def create_parent_obg(): 
    parent_obj = {
        "model": {
            "type": "minecraft:composite",
            "models": []
        }
    } 
    return parent_obj


# Create select model obj that chooses model
def create_part_selecter_obj(weapon: str, material: str, part_name: str, index: int): 
    part_selecter_obj = {
        "type": "minecraft:select",
        "cases": [],
        "fallback": {
            "type":"minecraft:model",
            "model": f'odyssey:item/weapons/{weapon}/composite/{part_name}_{material}'
        },
        "property": "minecraft:custom_model_data",
        "index": index
    } 
    return part_selecter_obj


# Create part case obj
def create_case_obj(weapon: str, material: str, part_name: str):
    case_obj = {
        "model": {
            "type": "minecraft:model",
            "model": f'odyssey:item/weapons/{weapon}/composite/{part_name}_{material}'
        },
        "when": f'{part_name}'
    }
    return case_obj


# Trim Selecter 
def create_trim_selecter(weapon: str):
    # Main obj
    master_trim_obj = {
        "type": "minecraft:select",
        "cases": [],
        "fallback": {
            "type":"minecraft:model",
            "model": f'odyssey:item/weapons/{weapon}/no_trim'
        },
        "property": "minecraft:custom_model_data",
        "index": 5
    } 
    # loop through patterns
    for pattern in WEAPON_TRIMS:
        # Create trim cases
        trim_cases: list = []
        for material, namespace in TRIM_MATERIAL_MAP.items():
            case_obj = create_trim_case_obj(namespace, weapon, pattern, material)
            trim_cases.append(case_obj)
        # Create pattern selecter
        pattern_obj = {
            "model": {
                "type": "minecraft:select",
                "cases": trim_cases,
                "fallback": {
                    "type":"minecraft:model",
                    "model": f'odyssey:item/weapons/{weapon}/no_trim'
                },
                "property": "minecraft:trim_material"
            },
            "when": f'{pattern}_trim'
        } 
        # Add to main
        master_trim_obj["cases"].append(pattern_obj)
    # return
    return master_trim_obj


# Create trim sub model
def create_trim_case_obj(namespace: str, weapon: str, trim_name: str, material: str):
    case_obj = {
        "model": {
            "type": "minecraft:model",
            "model": f'odyssey:item/weapons/{weapon}/trims/{trim_name}_{material}_trim'
        },
        "when": f'{namespace}:{material}'
    } 
    return case_obj


# Create parts for the sub_models from the weapon parts list
def create_model_parts(weapon: str, material: str):
    # The first entry in WEAPON_PARTS is the fallback part
    global WEAPON_PARTS
    list_count = 1
    # Loop through all parts and append to select obj
    model_list = []
    for part_list in WEAPON_PARTS[weapon]:
        part_selecter_obj = create_part_selecter_obj(weapon, material, part_list[0], list_count)
        # Populate cases
        for part in part_list:
            case_obj = create_case_obj(weapon, material, part)
            part_selecter_obj["cases"].append(case_obj)
        list_count += 1
        model_list.append(part_selecter_obj)
        
    # ------ TEST -----
    if weapon == "longsword" or weapon == "kriegsmesser":
        trim_selecter_obg = create_trim_selecter(weapon)
        model_list.append(trim_selecter_obg)
        
    return model_list


# Generate files for composite weapons
def create_composite_weapon_file(weapon: str, material: str):
    item_name = f'{material}_{weapon}'
    filename = f'{item_name}.json'
    # create objs
    json_obj = create_parent_obg()
    model_list = create_model_parts(weapon, material)
    json_obj["model"]["models"] = model_list
    # Write the text to opened file
    text = json.dumps(json_obj, indent=2)
    with open(filename, 'w') as file:
        file.write(text)   


# Generate files for modeled weapons
def create_modeled_weapon_file(weapon: str, material: str):
    item_name = f'{material}_{weapon}'
    filename = f'{item_name}.json'
    # create objs
    json_obj = {
        "model": {
            "type": "minecraft:model",
            "model": f'odyssey:item/weapons/{weapon}/variants/{material}'
        }     
    }
    # Write the text to opened file
    text = json.dumps(json_obj, indent=2)
    with open(filename, 'w') as file:
        file.write(text)   


# Generate files for vanilla tool variants
def create_tool_file(tool: str, material: str):
    item_name = f'{material}_{tool}'
    filename = f'{item_name}.json'
    # create objs
    json_obj = {
        "model": {
            "type": "minecraft:model",
            "model": f'odyssey:item/tools/{tool}/{item_name}'
        }     
    }
    # Write the text to opened file
    text = json.dumps(json_obj, indent=2)
    with open(filename, 'w') as file:
        file.write(text)   

# --------------------------------------------------------------------------

# poulate files
def populate_files():
    # Generate files for weapon material combinations
    for material in MATERIALS:
        # Do composite weapons 
        for weapon in COMPOSITE_WEAPONS:
            create_composite_weapon_file(weapon, material)
        # 3d modeled weapons
        for weapon in MODELED_WEAPONS:
            create_modeled_weapon_file(weapon, material)            
            
    # Generate tool files
    tool_materials = ['silver', 'soul_steel', 'titanium', 'anodized_titanium', 'iridium', 'mithril', 'crystal_alloy']
    for tool in TOOLS:
        for material in tool_materials:
            create_tool_file(tool, material)
            

# Main
def main():
    # Prompt 
    print("Confirm Creation of New files? This will overwrite old files.")
    print("Proceed (y/n) . . .")
    answer = input()
    # Input
    if answer == "y":
        print("Ok")
        populate_files() 
        
# Main
if __name__ == "__main__":
    main()