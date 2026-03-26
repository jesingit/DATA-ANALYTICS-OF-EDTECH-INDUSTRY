from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
import pandas as pd
import os
import math
import certifi

app = FastAPI(title="Ed-Tech Industry Analysis API")

# MongoDB Connection String Configuration
uri = "mongodb+srv://jesincj7_db_user:DJxUIv2cVzaZBgpp@cluster0.awytxc0.mongodb.net/?appName=Cluster0"
mongo_client = None
db_connected = False
try:
    # Create a new client and connect to the server
    mongo_client = MongoClient(uri, server_api=ServerApi('1'), tlsCAFile=certifi.where())
    # Send a ping to confirm a successful connection
    mongo_client.admin.command('ping')
    db_connected = True
except Exception as e:
    print("Error connecting to MongoDB:", e)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Since it's a local app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    if db_connected:
        print("\n✅ your database is connected\n", flush=True)

DATASET_PATH = os.path.join(os.path.dirname(__file__), "dataset.csv")

def get_data():
    if not os.path.exists(DATASET_PATH):
        raise HTTPException(status_code=500, detail="Dataset not found. Please run data_generator.py first.")
    df = pd.read_csv(DATASET_PATH)
    return df

@app.get("/api/db-status")
def check_db_connection():
    if mongo_client:
        try:
            mongo_client.admin.command('ping')
            return {"status": "success", "message": "You successfully connected to MongoDB!"}
        except Exception as e:
            return {"status": "error", "message": f"Connection failed: {str(e)}"}
    return {"status": "error", "message": "MongoDB client is not initialized. Please check your connection string."}

@app.get("/api/filters")
def get_filters():
    df = get_data()
    return {
        "companies": df["company"].unique().tolist(),
        "years": sorted(df["year"].unique().tolist()),
        "completion_statuses": df["course_completion_status"].unique().tolist(),
        "genders": df["gender"].unique().tolist()
    }

@app.get("/api/stats")
def get_stats(company: str = None, year: int = None):
    df = get_data()
    if company:
        df = df[df["company"] == company]
    if year:
        df = df[df["year"] == year]

    if df.empty:
        return {"error": "No data found for the given filters"}

    total_revenue = df["price"].sum()
    avg_price = df["price"].mean()
    avg_churn = df["churn_rate"].mean()
    avg_learning_hours = df["learning_hours"].mean()
    total_students = len(df)
    avg_acquisition_cost = df["customer_acquisition_cost"].mean()

    return {
        "total_revenue": round(total_revenue, 2),
        "avg_price": round(avg_price, 2),
        "avg_churn": round(avg_churn, 2),
        "avg_learning_hours": round(avg_learning_hours, 2),
        "total_students": total_students,
        "avg_acquisition_cost": round(avg_acquisition_cost, 2)
    }

@app.get("/api/charts")
def get_charts(company: str = None, year: int = None):
    df = get_data()
    if company:
        df = df[df["company"] == company]
    if year:
        df = df[df["year"] == year]

    # Bar chart: Total Revenue by Company (if not filtered by company)
    revenue_by_company = df.groupby("company")["price"].sum().reset_index()
    
    # Line chart: Price vs Year
    price_by_year = df.groupby("year")["price"].mean().reset_index()
    
    # Pie chart: Course completion status
    completion_counts = df["course_completion_status"].value_counts().reset_index()
    completion_counts.columns = ["status", "count"]
    
    # Scatter: Learning Hours vs Rating
    scatter_data = df[["learning_hours", "rating"]].dropna().to_dict(orient="records")

    return {
        "revenue_by_company": {
            "labels": revenue_by_company["company"].tolist(),
            "values": revenue_by_company["price"].tolist()
        },
        "price_by_year": {
            "labels": price_by_year["year"].tolist(),
            "values": price_by_year["price"].tolist()
        },
        "completion_status": {
            "labels": completion_counts["status"].tolist(),
            "values": completion_counts["count"].tolist()
        },
        "scatter_learning_rating": scatter_data
    }

@app.get("/api/dataset")
def get_dataset(page: int = 1, limit: int = 50, company: str = None, year: int = None):
    df = get_data()
    if company:
        df = df[df["company"] == company]
    if year:
        df = df[df["year"] == year]
        
    total_records = len(df)
    total_pages = math.ceil(total_records / limit)
    
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    
    data = df.iloc[start_idx:end_idx].to_dict(orient="records")
    
    return {
        "data": data,
        "total_records": total_records,
        "total_pages": total_pages,
        "current_page": page
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
