from DataLoader import DataLoader
from Agent import Agent
from NavigationHandler import Navigator
from Autocomplete import Autocomplete


def main():
    loader: DataLoader = DataLoader()
    #loader.process_data()
    #loader.download_images()
    agent = Agent(loader)
    #agent.train()
    nav = Navigator(agent)
    nav.run(200)
    Autocomplete().autocomplete("Data/Filtered_Database.json", "Data/cards.txt")


if __name__ == "__main__":
    main()
