from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import uvicorn
from fastapi.responses import HTMLResponse

app = FastAPI(title="OHIP Billing API Backend")

# Allow your Chrome Extension side panel to securely request data
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_FILE = "ohip_fees.db"

@app.get("/get_fee")
def get_fee(code: str):
    """
    Looks up a fee code in the SQLite database.
    Strips trailing suffixes (like 'A007A' -> 'A007') to match the master layout.
    """
    clean_code = code.strip().upper()
    
    if len(clean_code) == 5:
        clean_code = clean_code[0:4]

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Query matching our exact fee_schedule schema
    cursor.execute('''
        SELECT fee_code, provider_fee, effective_date 
        FROM fee_schedule 
        WHERE fee_code = ? AND termination_date = '99999999'
    ''', (clean_code,))
    
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail=f"Fee code '{clean_code}' not found or inactive.")

    return {
        "fee_code": row[0],
        "provider_fee": row[1],
        "effective_date": row[2]
    }
@app.get("/", response_class=HTMLResponse)
def read_root():
    """
    Serves a simple sandbox webpage with a textarea so you can 
    test your Chrome Extension typing logic locally!
    """
    return """
    <html>
        <head>
            <title>OHIP Billing Prototype Sandbox</title>
            <style>
                body { font-family: system-ui, sans-serif; margin: 40px; background: #f4f6f8; color: #333; }
                .container { max-width: 600px; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
                textarea { width: 100%; height: 200px; padding: 12px; border: 1px solid #ccc; border-radius: 6px; font-size: 16px; margin-top: 10px; resize: vertical; }
                h2 { margin-top: 0; color: #0d6efd; }
            </style>
        </head>
        <body>
            <div class="container">
                <h2>EMR Simulation Sandbox</h2>
                <p>Type your clinical notes in the box below to test the Chrome Extension's real-time billing scanner:</p>
                
                <textarea placeholder="e.g., Patient here for routine checkup. Checked vitals and updated bp script..."></textarea>
            </div>
        </body>
    </html>
    """
if __name__ == "__main__":
    print("🚀 Launching OHIP Backend Server on http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)