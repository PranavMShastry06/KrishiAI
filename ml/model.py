import torch
from torchvision import models, transforms as T
from PIL import Image, ImageOps

MODELS = {"efficientnet_b0": models.efficientnet_b0,
          "mobilenet_v3_small": models.mobilenet_v3_small}


def network(name, size, pretrained=False):
    model = MODELS[name](weights="DEFAULT" if pretrained else None)
    model.features.requires_grad_(False)
    model.classifier[-1] = torch.nn.Linear(model.classifier[-1].in_features, size)
    return model


def tensor(path, train=False):
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
    return image_tensor(image, train)


def image_tensor(image, train=False):
    ops = [T.Resize((224,224))]
    if train:
        ops += [T.RandomHorizontalFlip(), T.ColorJitter(.15,.15)]
    return T.Compose(ops + [T.ToTensor(), T.Normalize([.485,.456,.406],[.229,.224,.225])])(image)


def explain(model, x, pooled=False, *, diagnostics=False):
    features = model.features(x).detach().requires_grad_()
    embedding = model.avgpool(features).flatten(1)
    logits = model.classifier(embedding)
    probabilities = logits.softmax(1)[0]
    score, index = probabilities.max(0)
    grad, = torch.autograd.grad(logits[0,index], features)
    heat = (features * grad.mean((2,3), keepdim=True)).sum(1).relu()[0]
    result = index.item(), score.item(), (heat / heat.max().clamp_min(1e-8)).detach()
    if diagnostics:
        return (*result, embedding.detach(), probabilities.detach().tolist())
    if pooled:
        return (*result, embedding.detach())
    return result
