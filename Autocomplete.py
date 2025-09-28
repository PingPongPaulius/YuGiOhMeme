import json
from rapidfuzz import process


class Autocomplete:

    def __init__(self):
        pass

    def autocomplete(self, database, text):

        card_names = set()
        text_file = []
        card_name_cache = []

        with open(database, 'r') as file:
            data = json.load(file)

        for inp in data:
            card_names.add(inp['name'])

        with open(text, 'r') as file:
            for line in file:
                card_name = line[:-3]
                count = line[-3:]
                if card_name not in card_names:
                    fixed = process.extractOne(card_name, card_names)
                    card_name_cache.append(f"Before: {card_name}, After: {fixed}\n")
                    card_name = fixed[0]
                text_file.append(card_name + " " + count)
        text_file.sort()
        card_name_cache.sort()
        text_file = set(text_file)

        with open(text, 'w') as file:
            for line in text_file:
                file.write(line + '\n')

        with open('Data/changed_names.txt', 'w') as file:
            for line in card_name_cache:
                file.write(line + '\n')
