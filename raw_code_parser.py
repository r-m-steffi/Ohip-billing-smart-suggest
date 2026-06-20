import sqlite3
import datetime

RAW_MOH_FILE = r"raw_data/JUNSOB2026.001"
DB_FILE = "ohip_fees.db"

def parse_moh_file():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Drop table if exists to start fresh with correct columns
    cursor.execute('DROP TABLE IF EXISTS fee_schedule')
    
    cursor.execute('''
        CREATE TABLE fee_schedule (
            fee_code TEXT,
            effective_date TEXT,
            termination_date TEXT,
            provider_fee REAL,
            specialist_fee REAL,
            PRIMARY KEY (fee_code, effective_date)
        )
    ''')

    count = 0
    with open(RAW_MOH_FILE, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if len(line) < 65:  # Line is too short to contain the data
                continue
            
            # --- Parsing exactly based on your Record Layout sheet ---
            # (Adjusting 1-indexed positions to Python's 0-indexed system)
            
            fee_code = line[0:4].strip()          # Pos 1, Length 4 (e.g., "A007")
            eff_date = line[4:12].strip()         # Pos 5, Length 8 (YYYYMMDD)
            term_date = line[12:20].strip()       # Pos 13, Length 8 (YYYYMMDD)
            
            raw_provider_fee = line[20:31].strip()  # Pos 21, Length 11
            raw_specialist_fee = line[42:53].strip() # Pos 43, Length 11

            try:
                # Format N with 4 decimal places means we divide by 10000.0
                provider_fee = float(raw_provider_fee) / 10000.0 if raw_provider_fee.isdigit() else 0.0
                specialist_fee = float(raw_specialist_fee) / 10000.0 if raw_specialist_fee.isdigit() else 0.0
                
                # Filter for active or indefinitely valid codes (termination = 99999999)
                # For family physicians, we primarily care about the 'provider_fee'
                if fee_code:
                    cursor.execute('''
                        INSERT OR REPLACE INTO fee_schedule 
                        (fee_code, effective_date, termination_date, provider_fee, specialist_fee)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (fee_code, eff_date, term_date, provider_fee, specialist_fee))
                    count += 1
            except ValueError:
                continue

    conn.commit()
    conn.close()
    print(f"Success! Successfully imported {count} records into {DB_FILE}")

def inspect_real_file_lines():
    print("\n--- SCANNING REAL FILE TO DETECT SHIFT ---")
    with open(RAW_MOH_FILE, 'r', encoding='utf-8', errors='ignore') as f:
        lines_printed = 0
        for line in f:
            if lines_printed >= 5:
                break
                
            clean_line = line.strip()
            if len(clean_line) < 10:
                continue
                
            print(f"\nReal Row {lines_printed + 1}:")
            print(f"Full text: {clean_line}")
            
            # Let's find where '20260401' or '99999999' actually sits in this row
            if '99999999' in clean_line:
                idx = clean_line.find('99999999')
                print(f"💡 Detected '99999999' at string index {idx}!")
                print(f"   The 4 characters before the date are: '{clean_line[idx-16:idx-12]}'")
                print(f"   The provider fee section starting right after the date is: '{clean_line[idx+8:idx+19]}'")
                
            lines_printed += 1

if __name__ == "__main__":
    # 1. Run this to check the true positioning inside your file
    inspect_real_file_lines()