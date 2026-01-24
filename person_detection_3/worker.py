import cv2
import os
from celery import Celery
from ultralytics import YOLO

# Konfiguracja Celery
celery_app = Celery('tasks', broker='amqp://guest:guest@localhost:5672//', backend='rpc://')

# ZMIANA 1: Używamy modelu MEDIUM (yolov8m.pt) zamiast NANO.
# Worker sam go pobierze przy pierwszym uruchomieniu (ok. 50 MB).
model = YOLO('yolov8m.pt')


@celery_app.task
def count_people_task(input_path, output_path):
    if not os.path.exists(input_path):
        return {"error": "Plik nie istnieje"}

    image = cv2.imread(input_path)
    if image is None:
        return {"error": "Nie udalo sie otworzyc zdjecia"}

    # ZMIANA 2: Zaostrzone parametry
    # classes=[0] -> Tylko ludzie
    # conf=0.5    -> Musi byc pewien na min. 50% (eliminuje śmieci)
    # iou=0.5     -> Usuwa podwójne ramki na tej samej osobie
    results = model.predict(image, classes=[0], conf=0.5, iou=0.5)

    result = results[0]
    person_count = len(result.boxes)

    for box in result.boxes:
        x1, y1, x2, y2 = box.xyxy[0]
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)

        # Pobieramy pewność detekcji, żeby wypisać ją na obrazku
        confidence = float(box.conf[0])
        label = f"Person: {confidence:.2f}"

        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
        # Pisujemy wynik w tle, żeby był czytelny
        cv2.putText(image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    cv2.imwrite(output_path, image)

    return {
        "status": "success",
        "people_count": person_count,
        "result_image": output_path,
        "model": "YOLOv8m (Medium)"
    }