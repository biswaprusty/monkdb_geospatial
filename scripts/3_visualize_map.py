import folium

# Coordinates
user_loc = [12.9755, 77.6050]  # user
service_loc = [12.9800, 77.5980]  # nearest service

m = folium.Map(location=user_loc, zoom_start=13)
folium.Marker(user_loc, tooltip="User Location", icon=folium.Icon(color="blue")).add_to(m)
folium.Marker(service_loc, tooltip="Central Police Station", icon=folium.Icon(color="red")).add_to(m)

m.save("emergency_map.html")
print("🗺️ Map saved as emergency_map.html — open it in your browser.")