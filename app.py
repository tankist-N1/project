from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uuid
import os

from counter.counter_processor import process_counter_video
from accupancy.occupancy_processor import process_occupancy_video

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # URL твоего фронтенда
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
        <head>
            <title>MTUCI Monitoring System</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                h1 { color: #333; }
                .endpoint { background: #f5f5f5; padding: 15px; margin: 10px 0; border-radius: 5px; }
            </style>
        </head>
        <body>
            <h1>🚀 Система мониторинга МТУСИ</h1>
            <p>API сервер работает. Доступные endpoints:</p>
            
            <div class="endpoint">
                <strong>POST /process/counter</strong> - подсчёт людей (вход/выход)
            </div>
            
            <div class="endpoint">
                <strong>POST /process/occupancy</strong> - подсчёт заполненности помещений
            </div>
            
            <p>📚 <a href="/docs">API Documentation (Swagger)</a></p>
        </body>
    </html>
    """

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


@app.post("/process/counter")
async def process_counter_endpoint(file: UploadFile = File(...)):
    input_filename = f"{uuid.uuid4()}_{file.filename}"
    input_path = os.path.join(UPLOAD_DIR, input_filename)

    with open(input_path, "wb") as f:
        f.write(await file.read())

    output_filename = f"processed_{input_filename}.mp4"
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    process_counter_video(
        input_path=input_path,
        output_path=output_path,
        model_path="models/yolo11l.pt"
    )

    return FileResponse(output_path, media_type="video/mp4")


@app.post("/process/occupancy")
async def process_occupancy_endpoint(file: UploadFile = File(...)):
    input_filename = f"{uuid.uuid4()}_{file.filename}"
    input_path = os.path.join(UPLOAD_DIR, input_filename)

    with open(input_path, "wb") as f:
        f.write(await file.read())

    output_filename = f"processed_{input_filename}.mp4"
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    process_occupancy_video(
        input_path=input_path,
        output_path=output_path,
        model_path="models/yolo11l.pt",
        roi_path="roi.txt"
    )

    return FileResponse(output_path, media_type="video/mp4")
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=5000)
