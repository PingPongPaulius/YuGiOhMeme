import torch
import torch.nn as nn
import torchvision.models as models
from torch.utils.data import DataLoader as DL
from torchvision import transforms
from PIL import Image
from DataLoader import DataLoader
import pytesseract as ocr
import easyocr


class CustomDataset(torch.utils.data.Dataset):

    def __init__(self, data):
        self.data = data
        self.transform = None
        self.lables = torch.eye(len(data))

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):

        x = self.data[idx]
        return x, self.lables[idx]


class Agent:

    def __init__(self, data_loader: DataLoader):
        self.data_loader = data_loader
        #self.data = self.data_loader.load_json(self.data_loader.filtered_database)
        #self.model = self.create_model(len(self.data))
        #self.criterion = nn.CrossEntropyLoss()
        #self.optimiser = torch.optim.Adam(self.model.parameters(), lr=1e-4)
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

    def create_model(self, size=1400):
        model = models.resnet50(pretrained=True)
        model.fc = nn.Linear(model.fc.in_features, size)
        return model

    def load_image(self, name):
        name = self.data_loader.name_filtering(name)
        return Image.open(f"{self.data_loader.image_dir}/{name}.jpg")

    def process_image(self, image):
        image = self.transform(image)
        return image

    def get_data(self):
        dataset = []
        for i in range(0, len(self.data)):
            card_name = self.data[i]["name"]
            card_image = self.load_image(card_name)
            card_image = self.process_image(card_image)
            dataset.append(card_image)

        return CustomDataset(dataset)

    def train(self, epochs=1):

        self.model.train()
        dataset = self.get_data()
        dataloader = DL(dataset, batch_size=32, shuffle=True, num_workers=2)
        print("Initialised")
        for epoch in range(epochs):
            for inputs, targets in dataloader:
                outputs = self.model(inputs)
                loss = self.criterion(outputs, targets)
                self.model.zero_grad()
                loss.backward()
                self.optimiser.step()

            print(f"Epochs {epoch+1}, Loss: {loss.item():.4f}")

    def classify(self, img) -> str:
        reader = easyocr.Reader(['en'])
        results = reader.readtext(img)
        if len(results) > 0 and len(results[0]) > 1:
            return results[0][1]
        return None
