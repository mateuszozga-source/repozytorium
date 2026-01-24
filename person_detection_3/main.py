from fastapi import FastAPI, HTTPException
from worker import count_people_task, celery_app
from celery.result import AsyncResult
import requests
import shutil
import uuid
import os

app = FastAPI()

UPLOAD_DIR = "uploads"
RESULTS_DIR = "results"


# 1. Endpoint na 3: ZDJĘCIE Z DYSKU
@app.get("/detect/local")
def detect_local(filename: str):
    input_path = os.path.join(UPLOAD_DIR, filename)

    if not os.path.exists(input_path):
        raise HTTPException(status_code=404, detail="Plik nie istnieje w folderze uploads")

    # Generujemy unikalną nazwę dla wyniku
    task_id = str(uuid.uuid4())
    output_filename = f"result_{task_id}.jpg"
    output_path = os.path.join(RESULTS_DIR, output_filename)

    # Wrzucamy do kolejki
    task = count_people_task.apply_async(args=[input_path, output_path], task_id=task_id)

    return {"task_id": task.id, "message": "Zadanie przyjete"}


# 2. Endpoint na 4: ZDJĘCIE Z INTERNETU (URL)
@app.get("/detect/url")
def detect_url(url: str):
    try:
        # Pobieramy plik
        response = requests.get(url, stream=True)
        if response.status_code != 200:
            raise HTTPException(status_code=400, detail="Nie mozna pobrac pliku z URL")

        # Zapisujemy go lokalnie
        local_filename = f"downloaded_{uuid.uuid4()}.jpg"
        input_path = os.path.join(UPLOAD_DIR, local_filename)

        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(response.raw, buffer)

        # Przygotowujemy ścieżkę wyniku
        task_id = str(uuid.uuid4())
        output_path = os.path.join(RESULTS_DIR, f"result_{task_id}.jpg")

        # Wrzucamy do kolejki
        task = count_people_task.apply_async(args=[input_path, output_path], task_id=task_id)

        return {"task_id": task.id, "source": "url", "message": "Zadanie przyjete"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 3. Endpoint weryfikacji STATUSU
@app.get("/status/{task_id}")
def get_status(task_id: str):
    task_result = AsyncResult(task_id, app=celery_app)

    if task_result.state == 'PENDING':
        return {"state": "Oczekiwanie", "result": None}
    elif task_result.state == 'SUCCESS':
        return {"state": "Gotowe", "result": task_result.result}
    elif task_result.state == 'FAILURE':
        return {"state": "Blad", "error": str(task_result.result)}

    return {"state": task_result.state}