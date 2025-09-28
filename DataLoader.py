import requests
import json
import os
import time
import re


class DataLoader:

    def __init__(self):
        self.url = "https://db.ygoprodeck.com/api/v7/cardinfo.php"
        self.dir = "Data"
        self.image_dir = self.dir + "/images"
        self.json_full_database = self.dir + "/Card_Database.json"
        self.filtered_database = self.dir + "/Filtered_Database.json"

    def process_data(self):
        if not os.path.isdir(self.dir):
            print("Downloading Data")
            os.makedirs(self.dir, exist_ok=True)
            self.download_data()
        print("Processing Data")
        self.filter_json()

    def write_to_json(self, data, file_name):
        with open(file_name, "w") as f:
            json.dump(data, f)

    def load_json(self, name):
        data = None

        with open(name) as f:
            data = json.load(f)
        if (data is None) or (len(data) == 0):
            print("Load Failed")

        return data

    def download_data(self):

        response = requests.get(self.url)
        self.write_to_json(response.json(), self.json_full_database)

    def filter_json(self):
        data = self.load_json(self.json_full_database)
        all_cards = data["data"]
        relevant_card_data = []
        for card_id in range(0, len(all_cards)):
            card_data = {}
            card_json = all_cards[card_id]
            card_data["name"] = card_json["name"]
            card_data["image"] = card_json["card_images"][0]["image_url_small"]
            relevant_card_data.append(card_data)

        self.write_to_json(relevant_card_data, self.filtered_database)

    def download_image(self, url, name):
        response = requests.get(url)

        if response.status_code == 200:
            with open(f"{self.image_dir}/{name}.jpg", "wb") as f:
                f.write(response.content)
            print("Image downloaded successfully.")
        else:
            print(f"Failed to download image {name}")

    def name_filtering(self, name):
        return re.sub(r'[^a-zA-Z]', ' ', name)

    def download_images(self):

        data = self.load_json(self.filtered_database)
        os.makedirs(self.image_dir, exist_ok=True)
        index = 0
        max_downloads = 15
        for card_id in range(0, len(data)):
            index += 1
            url = data[card_id]["image"]
            name = data[card_id]["name"]
            name = self.name_filtering
            self.download_image(url, name)
            if index % max_downloads == 0:
                time.sleep(1)
