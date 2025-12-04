import pandas as pd
import datetime
from supabase import create_client
from sklearn.ensemble import RandomForestRegressor

# Supabase setup (USE SERVICE ROLE KEY)
url = "https://nldiqwhwcbrrimfditvs.supabase.co"
key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sZGlxd2h3Y2JycmltZmRpdHZzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjQ4NDg2MzMsImV4cCI6MjA4MDQyNDYzM30.937RgFMNKhvJJowh7AqW4ydL2A4xwtKLtjzc5KWlAVA"
supabase = create_client(url, key)

# 1. Fetch historical hourly occupancy
raw = supabase.table("hourly_occupancy").select("*").execute().data
df = pd.DataFrame(raw)

# convert columns
df["hour"] = df["hour"].astype(int)
df["occupancy"] = df["occupancy"].astype(int)
df["date"] = pd.to_datetime(df["date"])

# feature engineering
df["day_of_week"] = df["date"].dt.weekday
df["prev_hour"] = df.groupby("location_id")["occupancy"].shift(1).fillna(0)

# training data
X = df[["hour", "day_of_week", "prev_hour"]]
y = df["occupancy"]

# random forest model
model = RandomForestRegressor(n_estimators=200)
model.fit(X, y)

# predict for tomorrow
tomorrow = datetime.date.today()

predictions = []

for loc_id in df["location_id"].unique():
    last_occ = df[df["location_id"] == loc_id]["occupancy"].iloc[-1]

    for hr in range(24):
        sample = pd.DataFrame([{
            "hour": hr,
            "day_of_week": tomorrow.weekday(),
            "prev_hour": last_occ
        }])

        pred_value = int(model.predict(sample)[0])
        pred_value = max(0, min(pred_value, 300))  # clamp value 0–300

        predictions.append({
            "location_id": loc_id,
            "date": tomorrow.isoformat(),
            "hour": hr,
            "predicted_value": pred_value
        })

# clear old predictions
# delete all rows safely
supabase.table("predicted_occupancy").delete().gte("id", "00000000-0000-0000-0000-000000000000").execute()

# insert new predictions
supabase.table("predicted_occupancy").insert(predictions).execute()

print("Prediction table updated successfully!")
