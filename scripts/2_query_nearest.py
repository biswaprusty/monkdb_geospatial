import psycopg2, json

# Connect
conn = psycopg2.connect("host=localhost port=4200 user=root dbname=monkdb")
cur = conn.cursor()

# User current location
user_lon, user_lat = 77.6050, 12.9755

query = f"""
SELECT name, type,
ST_Distance(location, ST_MakePoint({user_lon}, {user_lat})) AS distance,
details
FROM emergency_services
WHERE (details->>'available')::bool = true
ORDER BY distance ASC
LIMIT 1;
"""

cur.execute(query)
result = cur.fetchone()

print("\n🚨 Nearest Available Emergency Service:")
print(f"Name: {result[0]}")
print(f"Type: {result[1]}")
print(f"Distance: {round(result[2],2)} meters")
print(f"Details: {result[3]}")

cur.close()
conn.close()