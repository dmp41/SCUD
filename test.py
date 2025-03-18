

import redis

try:
    r = redis.Redis(host="127.0.0.1", port=6379, db=0)
    r.ping()
    print("Connected to Redis!")
except Exception as e:
    print(f"Redis connection error: {e}")