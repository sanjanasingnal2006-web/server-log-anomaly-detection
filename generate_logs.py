# Makes a fake web server log for one day so I have data to test on.
# I also add some problems at fixed times so I can check if my model finds them.
#
# Log line format:
# 192.168.1.10 [18/Dec/2026:10:00:01] "GET /api/products" 200 0.045

import random
import math

random.seed(1)

endpoints = ["/", "/login", "/api/products", "/api/cart", "/api/payment"]

# (start minute, how many minutes, type of problem)
problems = [
    (200, 8, "traffic_spike"),
    (500, 6, "errors"),
    (700, 7, "slow"),
    (950, 8, "traffic_spike"),
    (1150, 6, "errors"),
    (1300, 7, "slow"),
]

ips = []
for i in range(2000):
    ips.append(f"{random.randint(1, 223)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}")


def get_problem(minute):
    for start, length, kind in problems:
        if start <= minute < start + length:
            return kind
    return "none"


log = open("data/access.log", "w")
labels = open("data/labels.csv", "w")
labels.write("minute,problem\n")

total = 0
for minute in range(1440):
    hour = minute // 60
    mins = minute % 60
    problem = get_problem(minute)
    if problem != "none":
        labels.write(f"{hour:02d}:{mins:02d},{problem}\n")

    # more traffic during the day, less at night
    rate = 10 + 6 * math.sin((minute / 1440) * 2 * math.pi - math.pi / 2)

    for sec in range(60):
        n = int(random.gauss(rate, 2))
        if problem == "traffic_spike":
            n = n * 6

        for i in range(max(n, 0)):
            ip = random.choice(ips)
            path = random.choice(endpoints)
            method = "POST" if path in ["/login", "/api/cart", "/api/payment"] else "GET"

            status = 200
            if random.random() < 0.01:
                status = 500
            if problem == "errors" and random.random() < 0.15:
                status = 500

            latency = random.uniform(0.02, 0.08)
            if problem == "slow":
                latency = latency * 6

            line = f'{ip} [18/Dec/2026:{hour:02d}:{mins:02d}:{sec:02d}] "{method} {path}" {status} {latency:.3f}\n'

            # some broken lines, real logs always have a few
            if random.random() < 0.001:
                line = line[:20] + "\n"

            log.write(line)
            total += 1

log.close()
labels.close()
print("Wrote", total, "lines to data/access.log")
