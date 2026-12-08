from transformers import AutoImageProcessor, YolosForObjectDetection
from PIL import Image
import torch

processor = AutoImageProcessor.from_pretrained("valentinafevu/yolos-fashionpedia")
model = YolosForObjectDetection.from_pretrained("valentinafevu/yolos-fashionpedia")

def detect_clothing(image: Image.Image, threshold: float = 0.4):
    inputs = processor(images=image, return_tensors="pt")
    with torch.no_grad():
        outputs = model(**inputs)

    target_sizes = torch.tensor([image.size[::-1]])
    results = processor.post_process_object_detection(
        outputs, threshold=threshold, target_sizes=target_sizes
    )[0]

    detections = []
    for score, label, box in zip(results["scores"], results["labels"], results["boxes"]):
        detections.append({
            "label": model.config.id2label[label.item()],
            "score": round(float(score), 3),
            "box": [round(x, 1) for x in box.tolist()]
        })
    return detections