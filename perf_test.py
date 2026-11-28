import time
import requests

url = "http://127.0.0.1:5000/api/products"
times = []

for i in range(10):
    start = time.perf_counter()
    response = requests.get(url)
    end = time.perf_counter()
    elapsed = end - start
    times.append(elapsed)
    print(f"Тест {i + 1}: Статус {response.status_code}, Уақыт: {elapsed:.4f} сек")

avg_time = sum(times) / len(times)
print("Орташа жауап беру уақыты:", round(avg_time, 4), "сек")
