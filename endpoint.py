from verify_sorted_vacancies import old_trees,sorted_parents

def minimum(v,e):
    b=v.bit_length()-1
    z=[x for x in range(b+1) if not v>>x&1]
    result=b
    for d in range(1,b+1):
        q=(v>>d).bit_count()-(e>>d).bit_count()
        if q>0:
            result=max(result,min(2*d-1,d+z[q-1]) if q<=len(z) else 2*d-1)
    return result

if __name__=="__main__":
    count=0
    for v,_,e in old_trees(9):
        b=v.bit_length()-1
        a=minimum(v,e)
        for m in range(b,2*b+2):
            X=[x for x in range(m+1) if not v>>x&1]
            D=[d for d in range(m,0,-1) if not e>>d&1]
            assert (sorted_parents(m,X,D) is not None)==(m>=a)
            count+=1
    print(count,"upper endpoints checked")
