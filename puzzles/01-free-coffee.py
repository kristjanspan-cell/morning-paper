# Puzzle 1: the free coffee
# Every 3rd visit: a coffee. Every 5th visit: a shake.
# On how many of 100 visits do you get something?

count = 0
for visit in range(1, 101):
    coffee = visit % 3 == 0
    shake = visit % 5 == 0
    if coffee or shake:
        count = count + 1
print(count)

# Change it yourself: add a towel on every 7th visit.
