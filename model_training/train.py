import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import torchvision
import torchvision.transforms.v2 as v2
from torchvision.datasets import ImageFolder
import timm

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import math

if torch.cuda.is_available():
    device = torch.device('cuda')
    torch.set_float32_matmul_precision('high')
else :
    device = torch.device('cpu')
    


## types of layers to use:
#linear 
# softmax: condenses features into probabilities, sum of all nodes add to 1
# Cross Entropy Loss: used w/ softmax and multiclass problems, scales loss with the probability from softmax

# for binary classification, use nn.BCELoss. must implement sigmoid layer

# hyperparams
BASE_DATASET_DIR = "dataset"

input_size = 16384
num_classes = 3
num_epochs = 2
batch_size = 64
learning_rate = le-3

class NeuralNet(nn.Module):
    def __init__(self, input_size, hidden_size, num_classes):

        super(NeuralNet, self).__init__()
        
        # helper function to create blocks of convolution, batch norm, activation, and pooling in one
            def layer_block(in_channel, out_channel):
                return nn.Sequential(

                    nn.Conv2d(in_channel, out_channel, 3, stride=2, padding=1, bias=False), # doubles features, strided conv to replace maxpool
                    nn.BatchNorm2d(out_channel), # batch normalization to smooth 
                    nn.ReLU(inplace=True), # activation function

                )
        
            # feature learning
            self.features = nn.Sequential(
                layer_block(1, 16),
                layer_block(16, 32),
                layer_block(32,64),
                layer_block(64, 128),
            )
        
            # classification
            self.poolf = nn.AdaptiveAvgPool2d((1, 1)) # takes the remaining spatial size (itc 8 x 8) and averages channels into  1 x 1 val
            self.dropout = nn.Dropout(p=0.2)
            self.fc = nn.Linear(128, num_classes)  # last classification layer outputs a simple 128d vector, and num_classes = 3
        
    def forward(self, x):

        x = self.features(x)
        x = self.poolf(x)
        x = torch.flatten(x, 1)
        x = self.dropout(x)
        x= self.fc(x)
            
        return x

model = ConvNet().to(device)

class GestureDataset(Dataset):
    
    def __init__(self, transform=None):
        self.root_dir = Path(root_dir)

        self.classes = ["background", "hand_no_bird", "bird"]
        self.class_to_idx = {cls_name:i for i, cls_name in enumerate(self.classes)}
        self.image_paths = []
        self.labels = []
        self.transform = transform
        
        for cls_name in self.classes:
            class_folder = self.rootdir / cls_name

            for img_path in class_folder.glob("*jp*g"):
                self.image_paths.append(img_path)
                self.labels.append(self.class_to_idx[cls_name])

               
        print(f"Loaded index: {len(self.image_paths)} images found across {len(self.classes)} classes.")

 
    def __getitem__(self,idx):
        # gets individual images from dataset
        img_path = self.image_paths[idx]
        label = self.labels[idx]
        
        image = Image.open(img_path.convert("RGB"))
        if self.transform:
            sample = self.transform(sample)



        return image,label

    def __len(self):
        return len(self.image_paths)


class ToTensor:
    def __call__(self,sample):
        inputs, targets = sample
        return torch.

# currently the dataset is in color VGA (640 x 480), which leads to an input_size of almost 1 mil
# so we are transforming to 128 x 128 in grayscale for an input size of 16384, much more manageable for an esp32s3

transforms  = v2.Compose([
    v2.ToImage(),
    v2.Grayscale(num_output_channels=1),
    v2.CenterCrop(480), #crop 640x480 into 480x480 for downscaling
    v2.RandomResizedCrop(size=(128,128), scale=(0.85,1.0), antialias=True)
    v2.RandomRotation(degrees=15),
    v2.ToDType(torch.float32, scale=True),
    ])


dataset = GestureDataset(root_dir=root_dir, transform=transforms)
dataloader = DataLoader(dataset=dataset, batch_size=batch_size, shuffle=True, num_workers=6, pin_memory=True)

examples = iter(dataloader)
samples, labels = examples.next()
print(samples.shape(), labels.shape())

model = NeuralNet(input_size,hidden_size, num_classes)


# train
criterion = nn.CrossEntropyLoss(label_smoothing=0.1)
optimizer = optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=le-2)
scheduler = optim.CosineAnnealingLR(optimizer, T_max=NUM_EPOCHS, eta_min=le-6)

#if torch.cuda.is_available():
#    scaler = torch.amp.GradScaler('cuda')

n_total_steps = len(dataloader)

for epoch in range(num_epochs):
    for i, (images, labels) in enumerate (dataloader):
        images, labels = images.to(device), labels.to(device)


        #forward
        outputs = model(images)
        loss = criterion(outputs, labels)

        #backward
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        if (i+1) % 64 == 0:
            print(f'epoch {epoch+1} / {num_epochs}, step {i+1}/{n_total_steps}, loss = {loss.item():.4f}')


#test

with torch.no_grad():
    n_correct = 0
    n_samples = 0

    for images, labels in test_loader:
        images = images.reshape(-1, 128*128).to(device)
        labels = labels.to(device)

        outputs = model(images)

        #returns value, and index   <- check what torch.max returns
        _, predictions = torch.max(outputs, 1)

        n_samples += labels.shape[0]

        n_correct += (predictions == labels).sum().item()

    acc = 100.0 *n_correct / n_samples
    print(f'accuracy = {acc}')



