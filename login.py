# login.py

import json

# Load users from users.json (if available)
try:
    with open("users.json", "r") as f:
        users = json.load(f)
except (json.JSONDecodeError, FileNotFoundError):
    users = {}

def register():
    username = input("Enter a username: ")
    if username in users:
        print("Username already exists! ❌")
        return
    
    password = input("Enter a password: ")
    users[username] = password
    
    with open("users.json", "w") as f:
        json.dump(users, f)
    
    print("Registration successful! ✅")

def login():
    username = input("Enter username: ")
    password = input("Enter password: ")
    
    if username in users and users[username] == password:
        print("Login successful! ✅")
    else:
        print("Invalid username or password ❌")

def menu():
    while True:
        print("\n--- Maktaba System ---")
        print("1. Register")
        print("2. Login")
        print("3. Exit")
        
        choice = input("Select an option: ")
        
        if choice == "1":
            register()
        elif choice == "2":
            login()
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice, try again.")

if __name__ == "__main__":
    menu()
