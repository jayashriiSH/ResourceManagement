import datetime
import random
import time
from supabase import create_client

# --- Supabase setup ---
url = "https://nldiqwhwcbrrimfditvs.supabase.co"
key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sZGlxd2h3Y2JycmltZmRpdHZzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjQ4NDg2MzMsImV4cCI6MjA4MDQyNDYzM30.937RgFMNKhvJJowh7AqW4ydL2A4xwtKLtjzc5KWlAVA"   # Use service_role key — not anon!
supabase = create_client(url, key)

def update_or_insert_location(location_id: str, occupancy: int):
    today = datetime.date.today().isoformat()
    current_hour = datetime.datetime.now().hour

    # Try to update existing hourly row
    response = (
        supabase.table("hourly_occupancy")
        .update({"occupancy": occupancy})
        .eq("location_id", location_id)
        .eq("date", today)
        .eq("hour", current_hour)
        .execute()
    )

    # If no row exists → insert new hourly row
    if not response.data:
        supabase.table("hourly_occupancy").insert(
            {
                "location_id": location_id,
                "date": today,
                "hour": current_hour,
                "occupancy": occupancy
            }
        ).execute()

    # Update LIVE occupancy inside campus_locations
    supabase.table("campus_locations").update(
        {"current_occupancy": occupancy}
    ).eq("id", location_id).execute()

    print(f"[OK] {location_id}: {occupancy} people at {current_hour}:00")


if __name__ == "__main__":
    # YOUR CAMPUS LOCATIONS WITH UUIDs
    LOCATIONS = {
        "Library": "15d417c2-d8fa-4e3f-951a-5d37be310112",
        "Lab": "65fd6868-46e5-48a6-831d-0ace22dffa59",
        "Cafeteria": "c2f7f352-d6de-4311-973b-650011f9e99f"
    }

    # Start with initial random values
    last_counts = {loc: random.randint(10, 100) for loc in LOCATIONS}

    while True:
        for name, loc_id in LOCATIONS.items():
            # Smooth random variation
            delta = random.randint(-5, 5)
            new_count = last_counts[name] + delta
            new_count = max(0, min(100, new_count))

            last_counts[name] = new_count

            update_or_insert_location(loc_id, new_count)

        print("Waiting 60 seconds for next update...\n")
        time.sleep(60)