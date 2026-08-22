from memory import get_context


user_id = "user123"


memory = get_context(user_id)


print("\n==============================")
print("MEMORY FROM DATABASE")
print("==============================")

print(memory)