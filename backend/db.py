from werkzeug.security import generate_password_hash

password = "admin123"
hash_gen = generate_password_hash(password)
print("Hash generado:")
print(hash_gen)