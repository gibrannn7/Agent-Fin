import pandas as pd
import asyncio
from supabase import create_client, Client
import os
from dotenv import load_dotenv
from pathlib import Path

# Load env
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("Missing Supabase credentials in .env")
    exit(1)

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

async def seed_data():
    csv_path = Path(__file__).resolve().parent.parent / 'data' / 'Data_ret.csv'
    if not csv_path.exists():
        print(f"CSV not found at {csv_path}")
        return

    print("Loading CSV...")
    df = pd.read_csv(csv_path)
    
    batch_size = 500
    records = []
    
    total_rows = len(df)
    print(f"Total rows to insert: {total_rows}")
    
    for index, row in df.iterrows():
        records.append({
            "question": str(row['Question']) if pd.notnull(row['Question']) else "",
            "context": str(row['Context']) if pd.notnull(row['Context']) else "",
            "expected_value": str(row['Value']) if pd.notnull(row['Value']) else "",
            "prompt_used": str(row['prompt']) if pd.notnull(row['prompt']) else "",
        })
        
        if len(records) >= batch_size:
            supabase.table("evaluation_metrics").insert(records).execute()
            print(f"Inserted {index + 1} / {total_rows}")
            records = []
            
    if records:
        supabase.table("evaluation_metrics").insert(records).execute()
        print(f"Inserted {total_rows} / {total_rows}")

    print("Seeding completed successfully.")

if __name__ == "__main__":
    asyncio.run(seed_data())
