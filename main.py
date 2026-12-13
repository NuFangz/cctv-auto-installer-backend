
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, IPvAnyAddress
import socket

app = FastAPI(
    title="CCTV AUTO INSTALLER API",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CheckRequest(BaseModel):
    ip: IPvAnyAddress
    ports: list[int] = [80, 443, 554, 8000, 37777, 8899]


@app.get("/")
def home():
    return {
        "project": "CCTV AUTO INSTALLER",
        "status": "online"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/check-ports")
def check_ports(request: CheckRequest):
    results = []

    for port in request.ports:
        if not 1 <= port <= 65535:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid port: {port}"
            )

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1.5)

        try:
            result = sock.connect_ex((str(request.ip), port))
            results.append({
                "port": port,
                "open": result == 0
            })
        except OSError:
            results.append({
                "port": port,
                "open": False
            })
        finally:
            sock.close()

    return {
        "ip": str(request.ip),
        "results": results
    }
