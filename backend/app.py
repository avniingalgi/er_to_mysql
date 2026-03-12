from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
import io, os, json

from schema_extractor import extract_er_json
from ddl_generator import json_to_mysql

app = FastAPI(title="ER → MySQL Converter")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExtractResponse(BaseModel):
    entities: list
    relationships: list

@app.post("/api/extract", response_model=ExtractResponse)
async def extract(file: UploadFile = File(...)):
    try:
        content = await file.read()
        er_json = extract_er_json(content)
        return JSONResponse(content=er_json)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/sql")
async def generate_sql(er_json: dict):
    try:
        sql = json_to_mysql(er_json)
        return {"sql": sql}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/download.sql")
async def download_sql(er_json: dict):
    sql = json_to_mysql(er_json)
    buf = io.BytesIO(sql.encode("utf-8"))
    return StreamingResponse(buf, media_type="application/sql", headers={
        "Content-Disposition": "attachment; filename=er_schema.sql"
    })
