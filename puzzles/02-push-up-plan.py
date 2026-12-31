# Puzzle 2: the push-up plan
# 1 push-up on day 1, 2 on day 2, and so on up to day 60.
# How many push-ups is that in total?

def total(days):
    slow = sum(range(1, days + 1))
    fast = days * (days + 1) / 2
    print(days, slow, fast)

total(10)
total(60)

# Change it yourself: count only day 31 to day 60.
