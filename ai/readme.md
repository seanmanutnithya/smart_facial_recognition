- running ai command 

cd ai
./.venv/bin/uvicorn server:api --host 127.0.0.1 --port 8001

- test dataset for ai face detection 

curl -X POST http://127.0.0.1:8000/api/v1/recognize
-F "image=@dataset/image.png" 


- running backend server 
python3 -m uvicorn main:app --reload --port 8000