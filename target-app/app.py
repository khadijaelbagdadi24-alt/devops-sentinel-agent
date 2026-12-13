from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging, traceback

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def home():
    return {"status": "running", "service": "Payment-Microservice"}

@app.get("/process-order")
def process_order(items: int = 0):
    logging.info(f"Processing order with {items} items...")
    try:
        # BUG B L-3ANI: Division par zero
        unit_price = 100 / items
        return {"unit_price": unit_price}
    except Exception as e:
        error_trace = traceback.format_exc()
        logging.error(f"CRITICAL CRASH in process_order:\n{error_trace}")
        return {"status": "crashed", "error": str(e)}