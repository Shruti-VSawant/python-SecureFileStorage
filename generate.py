from Crypto.Random import get_random_bytes

with open("secret.key","wb") as f:
    f.write(get_random_bytes(32))

print("AES-256 key generated")