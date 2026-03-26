import pandas as pd
import numpy as np
import random
import os

def generate_dataset(num_records=1000):
    np.random.seed(42)
    random.seed(42)

    companies = ["SkillupInc", "EdTechPro", "LearnFast", "BrainBoost", "NextGenEd"]
    years = [2020, 2021, 2022, 2023, 2024]
    genders = ["Male", "Female", "Non-binary", "Prefer not to say"]
    completion_status = ["Completed", "In Progress", "Dropped"]

    data = {
        "id": range(1, num_records + 1),
        "company": [random.choice(companies) for _ in range(num_records)],
        "year": [random.choice(years) for _ in range(num_records)],
        "price": np.random.uniform(50, 500, num_records).round(2),
        "brand_popularity": np.random.randint(50, 100, num_records), # Score out of 100
        "churn_rate": np.random.uniform(2.0, 15.0, num_records).round(2), # Percentage
        "learning_hours": np.random.uniform(5, 100, num_records).round(1),
        "course_completion_status": [random.choice(completion_status) for _ in range(num_records)],
        "generated_income": np.random.uniform(1000, 10000, num_records).round(2),
        "customer_acquisition_cost": np.random.uniform(10, 150, num_records).round(2),
        "rating": np.random.uniform(2.5, 5.0, num_records).round(1),
        "age": np.random.randint(18, 65, num_records),
        "gender": [random.choice(genders) for _ in range(num_records)],
    }

    df = pd.DataFrame(data)
    
    # Save to CSV
    output_path = os.path.join(os.path.dirname(__file__), "dataset.csv")
    df.to_csv(output_path, index=False)
    print(f"Dataset generated at {output_path}")

if __name__ == "__main__":
    generate_dataset()
