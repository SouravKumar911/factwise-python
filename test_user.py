
import json
import uuid

from user import User


user_api = User()
unique_name = f"testuser_{uuid.uuid4().hex[:8]}"


print("\n--- TEST 1: Create User ---")

response = user_api.create_user(json.dumps({
    "name": unique_name,
    "display_name": "Test User"
}))

print("User created:", response)
user_id = json.loads(response)["id"]


print("\n--- TEST 2: List Users ---")

response = user_api.list_users()
print("All users:", response)


print("\n--- TEST 3: Describe User ---")

response = user_api.describe_user(json.dumps({
    "id": user_id
}))

print("User details:", response)


print("\n--- TEST 4: Update User ---")

response = user_api.update_user(json.dumps({
    "id": user_id,
    "user": {
        "display_name": "Updated Test User"
    }
}))

print("Update response:", response)


print("\n--- TEST 5: Describe Updated User ---")

response = user_api.describe_user(json.dumps({
    "id": user_id
}))

print("Updated user details:", response)


print("\n--- TEST 6: Get User Teams ---")

response = user_api.get_user_teams(json.dumps({
    "id": user_id
}))

print("User teams:", response)


print("\nAll user API tests completed!")
