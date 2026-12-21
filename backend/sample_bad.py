import subprocess
import hashlib


def get_user(name):
    query = "SELECT * FROM users WHERE name = '" + name + "'"
    return db.execute(query)


def run(cmd):
    return subprocess.call(cmd, shell=True)


password = "admin123"
print(hashlib.md5(password.encode()).hexdigest())