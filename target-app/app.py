from fastapi import FastAPI
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TargetApp")

app = FastAPI()

@app.get("/")
def home():
    logger.info("Health check OK")
    return {"status": "running", "service": "Payment-Microservice"}

@app.get("/process-order")
def process_order(items: int = 0):
    logger.info(f"Processing order with {items} items...")
    # BUG B L-3ANI: Ila items = 0, ghadi y-wqa3 ZeroDivisionError!
    unit_price = 100 / items
    return {"unit_price": unit_price}