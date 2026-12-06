import requests

data = {"event": "order_placed", "order_id": 101}
response = requests.post("https://httpbin.org/post", json=data)

print(response.status_code)
print(response.json())