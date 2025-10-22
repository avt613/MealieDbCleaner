# This script takes the mealie backup zip file as the input and creates a new 'clean' version  with
# all the unused foods removed. You can then upload and restore the new file on your Mealie server

# I made this because when setting up Mealie I decided to use the seed data but then while adding
# new recipes I found it very annoying having the extra foods on the list.

# When using this script make sure to keep the original backup just in case. I do not know if this will
# cause any issues with the Mealie server so do it AT YOUR OWN RISK.
# I take no responsibility if you damage your Mealie server by using this script

from json import load, dump
from shutil import make_archive, unpack_archive, rmtree
from os.path import join, split, splitext, exists
from sys import argv

if len(argv) == 2:
    mealie_bak = argv[1]
else:
    mealie_bak = input("Enter location of mealie backup zip file (with the '.zip' extension):")

if not mealie_bak.endswith('.zip'):
    raise Exception("The file you entered does not have the '.zip' file extension.")
if not exists(mealie_bak):
    raise Exception(f"Unable to find the zip file: {mealie_bak}")

wd = splitext(split(mealie_bak)[1])[0] + ".clean"
json_db = join(wd, "database.json")

if exists(wd):
    raise Exception(f"Working directory ('{wd}') already exists. Delete it and rerun. ")

# unzip backup
unpack_archive(mealie_bak, wd)

# Read db
with open(json_db, 'r') as file:
    data = load(file)

# load used ingredients into memory
used_ingredients = []
for i in data["ingredient_foods_aliases"] + data["recipes_ingredients"]:
    if i["food_id"] not in used_ingredients:
        used_ingredients.append(i["food_id"])
        print(f'Added food id:', i["food_id"])

# remove ingredients which are not used
all_ingredients = data["ingredient_foods"]
data["ingredient_foods"] = []
for i in all_ingredients:
    if i["id"] in used_ingredients:
        data["ingredient_foods"].append(i)
        print(f'Keeping ingredient {i["name"]}')

# remove aliases on unused foods
all_ingredients_alias = data["ingredient_foods_aliases"]
data["ingredient_foods_aliases"] = []
for i in all_ingredients_alias:
    if i["food_id"] in used_ingredients:
        data["ingredient_foods_aliases"].append(i)
        print(f'Keeping ingredient alias {i["name"]}')

print()
print(f'Kept {len(data["ingredient_foods"])}/{len(all_ingredients)} ingredients')
print(f'Kept {len(data["ingredient_foods_aliases"])}/{len(all_ingredients_alias)} ingredient aliases')

# save db
with open(json_db, 'w') as f:
    dump(data, f)

# create new zip file
make_archive(wd, 'zip', wd)

# delete wd
rmtree(wd)