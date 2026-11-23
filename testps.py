from app.utils import hash, verify

password = "mypassword123"

hashed_password = hash(password)

print("Original:", password)
print("Hashed:", hashed_password)

print(verify("mypassword123", hashed_password))
print(verify("wrongpassword", hashed_password))