

n=input()


def f(n):
    sm = 0
    s = str(n)
    if len(str(n)) == 2:

        return int(s[0]) + int(s[1])

    for i in s:
        sm+=int(i)
    return f(sm)


print(f(n))