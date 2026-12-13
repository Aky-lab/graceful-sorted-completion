def rank_trees(n):
    groups=list(range(n))
    adj=[[] for _ in groups]
    def find(x):
        while groups[x]!=x:
            x=groups[x]
        return x
    def generate(d):
        if d==0:
            yield adj
            return
        for x in range(n-d):
            y=x+d
            a,b=find(x),find(y)
            if a==b:
                continue
            groups[a]=b
            adj[x].append(y)
            adj[y].append(x)
            yield from generate(d-1)
            adj[y].pop()
            adj[x].pop()
            groups[a]=a
    yield from generate(n-1)
